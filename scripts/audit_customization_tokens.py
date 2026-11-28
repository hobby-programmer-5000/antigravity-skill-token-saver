#!/usr/bin/env python3
"""Read-only auditor for Google Antigravity Rules & Skills context token overhead.

Zero external dependencies (Python 3.10+ standard library only).
Never modifies config files and masks home directory paths as `~` by default.
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import sys
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

PER_FILE_RULE_BYTE_CAP = 24_000
RULES_TOKEN_BUDGET = 20_000
OTHER_CUSTOMIZATIONS_BUDGET = 20_000

FRONTMATTER_RE = re.compile(r"^---\r?\n(.*?)\r?\n---", re.S)
STALE_SKILL_PATH_RE = re.compile(r"\.gemini[/\\]config[/\\]skills[/\\]", re.I)


@dataclass
class RuleReport:
    path: str
    scope: str
    trigger: str
    bytes_size: int
    chars: int
    always_on_chars: int
    est_always_on_tokens: int
    exceeds_24kb_cap: bool


@dataclass
class SkillReport:
    name: str
    path: str
    source: str
    plugin: str | None
    enabled: bool
    frontmatter_chars: int
    body_chars: int
    est_idle_tokens: int
    bloated: bool
    stale_path_refs: int


def estimate_tokens(text: str) -> int:
    """Estimate token count for mixed Latin/CJK Markdown text.

    Approximation: ~4 ASCII chars per token, ~1.5 non-ASCII chars per token.
    Actual tokenizer counts vary slightly by model and script mix.
    """
    if not text:
        return 0
    ascii_chars = sum(1 for ch in text if ord(ch) < 128)
    non_ascii_chars = len(text) - ascii_chars
    return max(1, math.ceil(ascii_chars / 4.0 + non_ascii_chars / 1.5))


def strip_jsonc_comments(raw: str) -> str:
    """Strip // and /* */ comments and trailing commas from JSONC text."""
    out: list[str] = []
    i = 0
    n = len(raw)
    in_string = False
    escape = False
    while i < n:
        ch = raw[i]
        if in_string:
            out.append(ch)
            if escape:
                escape = False
            elif ch == "\\":
                escape = True
            elif ch == '"':
                in_string = False
            i += 1
            continue
        if ch == '"':
            in_string = True
            out.append(ch)
            i += 1
        elif ch == "/" and i + 1 < n and raw[i + 1] == "/":
            i += 2
            while i < n and raw[i] not in ("\n", "\r"):
                i += 1
        elif ch == "/" and i + 1 < n and raw[i + 1] == "*":
            i += 2
            while i + 1 < n and not (raw[i] == "*" and raw[i + 1] == "/"):
                i += 1
            i += 2
        else:
            out.append(ch)
            i += 1
    cleaned = "".join(out)
    cleaned = re.sub(r",(\s*[}\]])", r"\1", cleaned)
    return cleaned


def load_jsonc(path: Path) -> dict[str, Any]:
    try:
        raw = path.read_text(encoding="utf-8", errors="replace")
        data = json.loads(strip_jsonc_comments(raw))
        return data if isinstance(data, dict) else {}
    except Exception:
        return {}


def parse_frontmatter(text: str) -> tuple[str, str, dict[str, str]]:
    """Return (raw_frontmatter, body, parsed_fields) from a Markdown file."""
    match = FRONTMATTER_RE.match(text)
    if not match:
        return "", text, {}
    raw_fm = match.group(1)
    body = text[match.end() :]
    fields: dict[str, str] = {}
    current_key: str | None = None
    block_lines: list[str] = []

    def flush() -> None:
        nonlocal current_key, block_lines
        if current_key is not None:
            fields[current_key] = " ".join(
                line.strip() for line in block_lines if line.strip()
            ).strip()
        current_key = None
        block_lines = []

    for line in raw_fm.splitlines():
        key_match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if key_match and not line.startswith((" ", "\t")):
            flush()
            key = key_match.group(1).strip()
            val = key_match.group(2).strip()
            if val in (">", ">-", "|", "|-"):
                current_key = key
                block_lines = []
            else:
                fields[key] = val.strip('"').strip("'")
        elif current_key is not None:
            block_lines.append(line)
    flush()
    return raw_fm, body, fields


def mask_path(path: Path, home: Path, show_full: bool) -> str:
    if show_full:
        return path.as_posix()
    try:
        rel = path.resolve().relative_to(home.resolve())
        return f"~/{rel.as_posix()}"
    except Exception:
        return path.as_posix()


def load_plugin_overrides(config_dir: Path) -> dict[str, bool]:
    """Read user plugin enabled/disabled overrides from config.json (read-only)."""
    cfg_path = config_dir / "config.json"
    if not cfg_path.is_file():
        return {}
    data = load_jsonc(cfg_path)
    plugins_map = data.get("plugins")
    if not isinstance(plugins_map, dict):
        return {}
    overrides: dict[str, bool] = {}
    for plugin_dir, entry in plugins_map.items():
        if isinstance(entry, dict) and isinstance(entry.get("enabled"), bool):
            overrides[plugin_dir] = entry["enabled"]
    return overrides


def is_plugin_enabled(plugin_dir: Path, overrides: dict[str, bool]) -> bool:
    dir_name = plugin_dir.name
    if dir_name in overrides:
        return overrides[dir_name]
    manifest_candidates = [
        plugin_dir / "plugin.json",
        plugin_dir / ".antigravity-plugin" / "plugin.json",
        plugin_dir / ".gemini-plugin" / "plugin.json",
    ]
    for candidate in manifest_candidates:
        if candidate.is_file():
            manifest = load_jsonc(candidate)
            if manifest.get("disabled") is True:
                return False
            return True
    return True


def count_stale_skill_refs(skill_dir: Path) -> int:
    hits = 0
    for root, _, files in os.walk(skill_dir):
        for fname in files:
            if not fname.endswith((".md", ".py", ".ps1", ".sh", ".json", ".yaml", ".yml")):
                continue
            fpath = Path(root) / fname
            try:
                content = fpath.read_text(encoding="utf-8", errors="replace")
            except OSError:
                continue
            hits += len(STALE_SKILL_PATH_RE.findall(content))
    return hits


def inspect_rule(
    path: Path,
    scope: str,
    modular: bool,
    home: Path,
    show_full: bool,
) -> RuleReport:
    raw_bytes = path.read_bytes()
    text = raw_bytes.decode("utf-8", errors="replace")
    trigger = "always_on"
    always_on_text = text

    if modular:
        raw_fm, _, fields = parse_frontmatter(text)
        trigger = fields.get("trigger", "invalid_or_missing")
        if trigger == "manual":
            always_on_text = ""
        elif trigger in ("model_decision", "glob"):
            desc = fields.get("description", "")
            always_on_text = f"{path.name}: {desc}" if desc else raw_fm
        elif trigger != "always_on":
            always_on_text = ""

    return RuleReport(
        path=mask_path(path, home, show_full),
        scope=scope,
        trigger=trigger,
        bytes_size=len(raw_bytes),
        chars=len(text),
        always_on_chars=len(always_on_text),
        est_always_on_tokens=estimate_tokens(always_on_text),
        exceeds_24kb_cap=len(raw_bytes) > PER_FILE_RULE_BYTE_CAP,
    )


def inspect_skill(
    skill_md: Path,
    source: str,
    plugin_name: str | None,
    enabled: bool,
    warn_chars: int,
    home: Path,
    show_full: bool,
    check_stale_paths: bool,
) -> SkillReport:
    text = skill_md.read_text(encoding="utf-8", errors="replace")
    raw_fm, body, fields = parse_frontmatter(text)
    skill_dir = skill_md.parent
    name = fields.get("name") or skill_dir.name
    # Include a small allowance for the injected path + list entry wrapper
    injected_stub = f"- {name} ({skill_md.name}): {fields.get('description', raw_fm)}"
    est_tokens = estimate_tokens(injected_stub) if enabled else 0
    stale_refs = count_stale_skill_refs(skill_dir) if check_stale_paths else 0

    return SkillReport(
        name=name,
        path=mask_path(skill_md, home, show_full),
        source=source,
        plugin=plugin_name,
        enabled=enabled,
        frontmatter_chars=len(raw_fm),
        body_chars=len(body),
        est_idle_tokens=est_tokens,
        bloated=len(raw_fm) > warn_chars,
        stale_path_refs=stale_refs,
    )


def audit(
    home: Path,
    workspace: Path | None,
    warn_chars: int,
    show_full_paths: bool,
) -> dict[str, Any]:
    gemini_dir = home / ".gemini"
    config_dir = gemini_dir / "config"
    agents_dir = home / ".agents"
    overrides = load_plugin_overrides(config_dir)

    rules: list[RuleReport] = []
    seen_rule_paths: set[Path] = set()

    def add_rule(path: Path, scope: str, modular: bool) -> None:
        if not path.is_file():
            return
        resolved = path.resolve()
        if resolved in seen_rule_paths:
            return
        seen_rule_paths.add(resolved)
        rules.append(inspect_rule(path, scope, modular, home, show_full_paths))

    # 1. Global standalone rules
    for candidate in (
        gemini_dir / "GEMINI.md",
        gemini_dir / "AGENTS.md",
        config_dir / "GEMINI.md",
        config_dir / "AGENTS.md",
    ):
        add_rule(candidate, "global", modular=False)

    # 2. Global modular rules (flat 1-level scan)
    global_rules_dir = config_dir / "rules"
    if global_rules_dir.is_dir():
        for md in sorted(global_rules_dir.glob("*.md")):
            add_rule(md, "global-modular", modular=True)

    # 3. Skills & plugin rules
    skills: list[SkillReport] = []

    def scan_skills_root(root: Path, source: str, plugin: str | None, enabled: bool, check_stale: bool) -> None:
        if not root.is_dir():
            return
        for entry in sorted(root.iterdir()):
            if not entry.is_dir():
                continue
            skill_md = entry / "SKILL.md"
            if skill_md.is_file():
                skills.append(
                    inspect_skill(
                        skill_md=skill_md,
                        source=source,
                        plugin_name=plugin,
                        enabled=enabled,
                        warn_chars=warn_chars,
                        home=home,
                        show_full=show_full_paths,
                        check_stale_paths=check_stale,
                    )
                )

    scan_skills_root(config_dir / "skills", "global-skills", None, True, check_stale=False)
    scan_skills_root(agents_dir / "skills", "agents-skills", None, True, check_stale=False)

    plugins_dir = config_dir / "plugins"
    if plugins_dir.is_dir():
        for pdir in sorted(plugins_dir.iterdir()):
            if not pdir.is_dir():
                continue
            enabled = is_plugin_enabled(pdir, overrides)
            scan_skills_root(
                pdir / "skills",
                "plugin-skills",
                pdir.name,
                enabled,
                check_stale=True,
            )
            if enabled and (pdir / "rules").is_dir():
                for md in sorted((pdir / "rules").glob("*.md")):
                    modular = md.name not in ("AGENTS.md", "GEMINI.md")
                    add_rule(md, f"plugin:{pdir.name}", modular=modular)

    # 4. Optional workspace customizations
    if workspace is not None and workspace.is_dir():
        for fname in ("GEMINI.md", "AGENTS.md"):
            add_rule(workspace / fname, "workspace", modular=False)
            add_rule(workspace / ".agents" / fname, "workspace", modular=False)
        ws_rules = workspace / ".agents" / "rules"
        if ws_rules.is_dir():
            for md in sorted(ws_rules.glob("*.md")):
                add_rule(md, "workspace-modular", modular=True)
        scan_skills_root(workspace / ".agents" / "skills", "workspace-skills", None, True, check_stale=False)
        ws_plugins = workspace / ".agents" / "plugins"
        if ws_plugins.is_dir():
            for pdir in sorted(ws_plugins.iterdir()):
                if not pdir.is_dir():
                    continue
                enabled = is_plugin_enabled(pdir, overrides)
                scan_skills_root(
                    pdir / "skills",
                    "workspace-plugin-skills",
                    pdir.name,
                    enabled,
                    check_stale=True,
                )

    active_skills = [s for s in skills if s.enabled]
    disabled_skills = [s for s in skills if not s.enabled]
    bloated_active = [s for s in active_skills if s.bloated]
    stale_skills = [s for s in skills if s.stale_path_refs > 0]

    total_rule_tokens = sum(r.est_always_on_tokens for r in rules)
    total_active_skill_tokens = sum(s.est_idle_tokens for s in active_skills)
    total_active_fm_chars = sum(s.frontmatter_chars for s in active_skills)
    total_disabled_fm_chars = sum(s.frontmatter_chars for s in disabled_skills)

    return {
        "summary": {
            "rules_count": len(rules),
            "rules_est_always_on_tokens": total_rule_tokens,
            "rules_budget_tokens": RULES_TOKEN_BUDGET,
            "rules_budget_pct": round((total_rule_tokens / RULES_TOKEN_BUDGET) * 100, 1),
            "rules_over_24kb_count": sum(1 for r in rules if r.exceeds_24kb_cap),
            "active_skills_count": len(active_skills),
            "disabled_skills_count": len(disabled_skills),
            "active_skills_frontmatter_chars": total_active_fm_chars,
            "active_skills_est_idle_tokens": total_active_skill_tokens,
            "other_customizations_budget_tokens": OTHER_CUSTOMIZATIONS_BUDGET,
            "active_skills_budget_pct": round(
                (total_active_skill_tokens / OTHER_CUSTOMIZATIONS_BUDGET) * 100, 1
            ),
            "disabled_skills_saved_frontmatter_chars": total_disabled_fm_chars,
            "bloated_active_skills_count": len(bloated_active),
            "warn_chars_threshold": warn_chars,
            "stale_plugin_path_refs_total": sum(s.stale_path_refs for s in stale_skills),
        },
        "rules": [asdict(r) for r in rules],
        "skills": [asdict(s) for s in skills],
    }


def format_markdown(report: dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        "# Antigravity Customization Token Audit",
        "",
        "## Summary (Estimated Always-On Overhead)",
        "",
        f"- **Rules:** `{s['rules_count']}` file(s) — ~`{s['rules_est_always_on_tokens']:,}` / `{s['rules_budget_tokens']:,}` est. tokens (`{s['rules_budget_pct']}%`)",
        f"- **Active Skills:** `{s['active_skills_count']}` skill(s) — `{s['active_skills_frontmatter_chars']:,}` frontmatter chars (~`{s['active_skills_est_idle_tokens']:,}` / `{s['other_customizations_budget_tokens']:,}` est. tokens, `{s['active_skills_budget_pct']}%`)",
        f"- **Disabled Plugin Skills:** `{s['disabled_skills_count']}` skill(s) — `{s['disabled_skills_saved_frontmatter_chars']:,}` frontmatter chars kept at **0 idle tokens**",
        f"- **Warnings:** `{s['bloated_active_skills_count']}` active skill(s) > `{s['warn_chars_threshold']}` frontmatter chars | `{s['rules_over_24kb_count']}` rule(s) > `24,000` bytes | `{s['stale_plugin_path_refs_total']}` stale `.gemini/config/skills/` ref(s) in plugins",
        "",
    ]

    if report["rules"]:
        lines += [
            "## Rules",
            "",
            "| Scope | Trigger | Bytes | Est. Idle Tokens | 24 KB Cap | Path |",
            "| :--- | :--- | ---: | ---: | :---: | :--- |",
        ]
        for r in sorted(report["rules"], key=lambda x: x["est_always_on_tokens"], reverse=True):
            cap = "OVER" if r["exceeds_24kb_cap"] else "OK"
            lines.append(
                f"| `{r['scope']}` | `{r['trigger']}` | {r['bytes_size']:,} | {r['est_always_on_tokens']:,} | {cap} | `{r['path']}` |"
            )
        lines.append("")

    if report["skills"]:
        lines += [
            "## Skills (Sorted by Always-On Frontmatter Chars)",
            "",
            "| Skill | Status | Source / Plugin | FM Chars | Body Chars | Est. Idle Tokens | Flags |",
            "| :--- | :---: | :--- | ---: | ---: | ---: | :--- |",
        ]
        for sk in sorted(
            report["skills"],
            key=lambda x: (x["enabled"], x["frontmatter_chars"]),
            reverse=True,
        ):
            status = "ON" if sk["enabled"] else "OFF"
            src = f"plugin:{sk['plugin']}" if sk["plugin"] else sk["source"]
            flags: list[str] = []
            if sk["enabled"] and sk["bloated"]:
                flags.append("VERBOSE_DESC")
            if sk["stale_path_refs"] > 0:
                flags.append(f"STALE_REFS({sk['stale_path_refs']})")
            flag_str = ", ".join(flags) if flags else "-"
            lines.append(
                f"| `{sk['name']}` | {status} | `{src}` | {sk['frontmatter_chars']:,} | {sk['body_chars']:,} | {sk['est_idle_tokens']:,} | {flag_str} |"
            )
        lines.append("")

    return "\n".join(lines)


def format_text(report: dict[str, Any]) -> str:
    s = report["summary"]
    lines = [
        "=== Antigravity Customization Token Audit (Read-Only) ===",
        f"Rules:           {s['rules_count']} file(s) | ~{s['rules_est_always_on_tokens']:,} / {s['rules_budget_tokens']:,} est. tokens ({s['rules_budget_pct']}%)",
        f"Active Skills:   {s['active_skills_count']} skill(s) | {s['active_skills_frontmatter_chars']:,} fm_chars | ~{s['active_skills_est_idle_tokens']:,} / {s['other_customizations_budget_tokens']:,} est. tokens ({s['active_skills_budget_pct']}%)",
        f"Disabled Skills: {s['disabled_skills_count']} skill(s) | {s['disabled_skills_saved_frontmatter_chars']:,} fm_chars kept OFF (0 idle tokens)",
        f"Flags:           bloated_active={s['bloated_active_skills_count']} (>{s['warn_chars_threshold']} chars), rules_over_24kb={s['rules_over_24kb_count']}, stale_plugin_refs={s['stale_plugin_path_refs_total']}",
        "",
    ]

    if report["rules"]:
        lines.append("[Rules]")
        for r in sorted(report["rules"], key=lambda x: x["est_always_on_tokens"], reverse=True):
            cap = " [OVER 24KB]" if r["exceeds_24kb_cap"] else ""
            lines.append(
                f"  {r['est_always_on_tokens']:5d} est_tok | {r['bytes_size']:6d} B | {r['trigger']:14s} | {r['path']}{cap}"
            )
        lines.append("")

    if report["skills"]:
        lines.append("[Skills]")
        for sk in sorted(
            report["skills"],
            key=lambda x: (x["enabled"], x["frontmatter_chars"]),
            reverse=True,
        ):
            state = "ON " if sk["enabled"] else "OFF"
            src = f"plugin:{sk['plugin']}" if sk["plugin"] else sk["source"]
            tags: list[str] = []
            if sk["enabled"] and sk["bloated"]:
                tags.append("VERBOSE_DESC")
            if sk["stale_path_refs"] > 0:
                tags.append(f"STALE_REFS={sk['stale_path_refs']}")
            tag_str = f"  <-- {', '.join(tags)}" if tags else ""
            lines.append(
                f"  [{state}] {sk['frontmatter_chars']:4d} fm_ch | {sk['body_chars']:6d} body_ch | {sk['est_idle_tokens']:4d} est_tok | {sk['name']:30s} | {src}{tag_str}"
            )
        lines.append("")

    return "\n".join(lines)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Read-only auditor for Google Antigravity Rules & Skills token overhead."
    )
    parser.add_argument(
        "--home",
        type=Path,
        default=Path.home(),
        help="User home directory containing .gemini/ and .agents/ (default: current user home).",
    )
    parser.add_argument(
        "--workspace",
        type=Path,
        default=None,
        help="Optional project workspace directory to include .agents/ rules and skills.",
    )
    parser.add_argument(
        "--warn-chars",
        type=int,
        default=450,
        help="Flag active skills whose YAML frontmatter exceeds this character count (default: 450).",
    )
    parser.add_argument(
        "--format",
        choices=("text", "markdown", "json"),
        default="text",
        help="Output format (default: text).",
    )
    parser.add_argument(
        "--show-full-paths",
        action="store_true",
        help="Print full filesystem paths instead of masking the home directory as `~`.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    report = audit(
        home=args.home,
        workspace=args.workspace,
        warn_chars=args.warn_chars,
        show_full_paths=args.show_full_paths,
    )
    if args.format == "json":
        print(json.dumps(report, indent=2, ensure_ascii=False))
    elif args.format == "markdown":
        print(format_markdown(report))
    else:
        print(format_text(report))
    return 0


if __name__ == "__main__":
    sys.exit(main())
