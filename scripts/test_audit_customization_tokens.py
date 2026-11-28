#!/usr/bin/env python3
"""Unit tests for audit_customization_tokens.py using isolated temporary fixtures."""

from __future__ import annotations

import io
import json
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path

import audit_customization_tokens as auditor


class TestAuditCustomizationTokens(unittest.TestCase):
    def _write(self, path: Path, content: str) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8", newline="\n")

    def test_rules_skills_plugins_and_stale_refs(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "fake_home"
            workspace = Path(tmp) / "sample_repo"

            # Global always-on rule (oversized > 24 KB)
            self._write(
                home / ".gemini" / "config" / "GEMINI.md",
                "# Global Rules\n" + ("Always verify outputs.\n" * 1200),
            )
            # Modular rules: model_decision & manual
            self._write(
                home / ".gemini" / "config" / "rules" / "db.md",
                "---\ntrigger: model_decision\ndescription: SQL migration rules.\n---\n# Body\n"
                + ("Detail line.\n" * 200),
            )
            self._write(
                home / ".gemini" / "config" / "rules" / "release.md",
                "---\ntrigger: manual\ndescription: Release checklist.\n---\n# Manual Body\n",
            )

            # Loose global skill with bloated description (> 450 chars)
            bloated_desc = " ".join(["verbose-catalog-keyword"] * 30)
            self._write(
                home / ".gemini" / "config" / "skills" / "example-bloated" / "SKILL.md",
                f"---\nname: example-bloated\ndescription: >-\n  {bloated_desc}\n---\n# Body\n",
            )

            # Disabled local plugin pack (0 idle tokens) with stale path reference
            self._write(
                home / ".gemini" / "config" / "plugins" / "media-pack" / "plugin.json",
                '{\n  // JSONC comment supported\n  "name": "media-pack",\n  "disabled": true,\n}\n',
            )
            self._write(
                home / ".gemini" / "config" / "plugins" / "media-pack" / "skills" / "example-media" / "SKILL.md",
                "---\nname: example-media\ndescription: Compact media skill.\n---\n"
                'Run python "~/.gemini/config/skills/example-media/scripts/run.py"\n',
            )

            # Plugin shipping disabled=true but explicitly re-enabled in config.json
            self._write(
                home / ".gemini" / "config" / "plugins" / "dev-pack" / "plugin.json",
                json.dumps({"name": "dev-pack", "disabled": True}),
            )
            self._write(
                home / ".gemini" / "config" / "plugins" / "dev-pack" / "skills" / "example-dev" / "SKILL.md",
                "---\nname: example-dev\ndescription: Compact dev skill.\n---\n# Clean body\n",
            )
            self._write(
                home / ".gemini" / "config" / "config.json",
                json.dumps({"plugins": {"dev-pack": {"enabled": True}}}),
            )

            # Workspace rule + skill
            self._write(workspace / "AGENTS.md", "# Project rules\nUse pytest.\n")
            self._write(
                workspace / ".agents" / "skills" / "repo-check" / "SKILL.md",
                "---\nname: repo-check\ndescription: Checks repo health.\n---\n# Steps\n",
            )

            report = auditor.audit(
                home=home,
                workspace=workspace,
                warn_chars=450,
                show_full_paths=False,
            )
            summary = report["summary"]

            # Rules assertions
            self.assertEqual(summary["rules_count"], 4)
            self.assertEqual(summary["rules_over_24kb_count"], 1)
            rules_by_trigger = {r["trigger"]: r for r in report["rules"] if r["scope"] != "workspace"}
            self.assertEqual(rules_by_trigger["manual"]["est_always_on_tokens"], 0)
            self.assertLess(
                rules_by_trigger["model_decision"]["est_always_on_tokens"],
                50,
            )

            # Privacy masking assertion (no fake_home leaked in masked paths)
            for r in report["rules"]:
                if r["scope"].startswith("global"):
                    self.assertTrue(r["path"].startswith("~/"))
                    self.assertNotIn("fake_home", r["path"])

            # Skills & plugin state assertions
            self.assertEqual(summary["active_skills_count"], 3)
            self.assertEqual(summary["disabled_skills_count"], 1)
            self.assertEqual(summary["bloated_active_skills_count"], 1)
            self.assertEqual(summary["stale_plugin_path_refs_total"], 1)

            skills_by_name = {s["name"]: s for s in report["skills"]}
            self.assertTrue(skills_by_name["example-bloated"]["bloated"])
            self.assertFalse(skills_by_name["example-media"]["enabled"])
            self.assertEqual(skills_by_name["example-media"]["est_idle_tokens"], 0)
            self.assertEqual(skills_by_name["example-media"]["stale_path_refs"], 1)
            self.assertTrue(skills_by_name["example-dev"]["enabled"])
            self.assertGreater(skills_by_name["example-dev"]["est_idle_tokens"], 0)

    def test_cli_formats(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            home = Path(tmp) / "home"
            self._write(
                home / ".gemini" / "config" / "skills" / "demo-skill" / "SKILL.md",
                "---\nname: demo-skill\ndescription: Short demo description.\n---\n# Demo\n",
            )
            for fmt in ("text", "markdown", "json"):
                buf = io.StringIO()
                with redirect_stdout(buf):
                    rc = auditor.main(["--home", str(home), "--format", fmt])
                self.assertEqual(rc, 0)
                output = buf.getvalue()
                self.assertIn("demo-skill", output)
                if fmt == "json":
                    parsed = json.loads(output)
                    self.assertEqual(parsed["summary"]["active_skills_count"], 1)


if __name__ == "__main__":
    unittest.main()
