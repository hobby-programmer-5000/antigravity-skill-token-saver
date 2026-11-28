# Antigravity Skill Token Saver

<p>
  <a href="./LICENSE"><img src="https://img.shields.io/badge/License-MIT-0f4c75.svg" alt="License: MIT" /></a>
  <img src="https://img.shields.io/badge/Platform-Google%20Antigravity-1d6e59.svg" alt="Google Antigravity" />
  <img src="https://img.shields.io/badge/Python-3.10%2B%20Zero--Dep-394eff.svg" alt="Python 3.10+ Zero-Dep" />
  <a href="https://github.com/antigravity-bot"><img src="https://img.shields.io/badge/Co--built%20with-Google%20Antigravity-4285f4.svg" alt="Google Antigravity" /></a>
</p>

<p>
  <img src="https://github.com/hobby-programmer-5000.png?size=48" width="24" height="24" align="absmiddle" alt="hobby-programmer-5000" />
  <a href="https://github.com/hobby-programmer-5000"><code>@hobby-programmer-5000</code></a>
  &nbsp;×&nbsp;
  <img src="https://github.com/antigravity-bot.png?size=48" width="24" height="24" align="absmiddle" alt="antigravity-bot" />
  <a href="https://github.com/antigravity-bot"><code>@antigravity-bot</code></a>
</p>

<p>
  <strong>Languages:</strong>
  <strong>English</strong> ·
  <a href="./README.ko.md">한국어</a>
</p>

---

A practical guide, copy-paste template kit, and zero-dependency Python audit CLI for **dramatically cutting always-on context token overhead from Rules and Skills in Google Antigravity**—without losing skill capabilities or trigger accuracy.

---

## Why Do Unused Skills Still Consume Tokens?

Many developers assume that because Antigravity uses **progressive disclosure**, a skill costs `0` tokens until you invoke it. **That is only half true:**

* **Full `SKILL.md` bodies and `references/`** are indeed **not** loaded until activated.
* **Every enabled skill's YAML frontmatter (`name`, file path, and `description`)** *is* injected into the system prompt **on every single turn**, so the agent can decide whether to activate it.

| Customization Type | Always-On Overhead (Idle Turn) | Additional Cost When Triggered |
| :--- | :--- | :--- |
| **Rule** (`GEMINI.md`, `AGENTS.md`, `always_on`) | **Entire file body** injected every turn (up to `24,000` bytes/file) | None (already loaded) |
| **Rule** (`trigger: model_decision` / `glob`) | Path + short `description` only | Full rule body loaded on demand |
| **Rule** (`trigger: manual`) | **0 tokens** (omitted until `@`-mentioned) | Full rule body loaded when `@`-mentioned |
| **Skill** (`SKILL.md`, enabled) | **`name` + path + `description`** injected every turn | Full `SKILL.md` body + referenced files on activation |
| **Skill inside a Disabled Local Plugin** | **0 tokens** (entire bundle excluded while OFF) | Live ON toggle loads metadata on the next turn |

> [!NOTE]
> Antigravity enforces **two separate `20,000`-token budgets**: one for active global/`always_on` **Rules**, and a separate `20,000`-token budget for **Other Customizations** (Skills metadata, MCP tools, etc.). When you accumulate 20–40 global skills with verbose 800–1,300-character descriptions, Skills alone can quietly consume **several thousand tokens on every turn**—even when none of them are used.

---

## The 4 Official Strategies to Cut Skill & Rule Token Overhead

| Strategy | Idle Token Cost | Toggle Effort | `/skill-name` & Auto-Trigger | Best For |
| :--- | :---: | :---: | :---: | :--- |
| **1. Purpose-Grouped Toggleable Local Plugins** *(Recommended)* | **0** (when OFF) | 1 click (live, no restart) | Full support when ON | Personal/specialized skill suites used in focused sessions |
| **2. Lossless `description` Compression** | **~60–75% lower** | None (one-time edit) | Always active | Keeping global or enabled packs ultra-lightweight |
| **3. Project-Scoped `.agents/skills.json`** | **0** (outside project) | One-time per repo | Active in that repo only | Stack- or repo-specific skills stored in a shared vault |
| **4. Split Heavy Rules (`trigger: model_decision` / `manual`)** | Near-zero / **0** | Low | On-demand or `@`-mention | Trimming large `GEMINI.md` / `AGENTS.md` files |

### Recommended Combo: **Strategy 1 + Strategy 2**

1. **Bundle loose personal skills into 2–3 purpose-based local plugins** under `~/.gemini/config/plugins/<pack-name>/` with `"disabled": true` in `plugin.json`.
   * Keep companion skills that call each other inside the same pack.
   * Update any internal hardcoded `~/.gemini/config/skills/<skill>` script paths or links to the new plugin path (`~/.gemini/config/plugins/<pack>/skills/<skill>`).
   * Toggle any pack ON/OFF in **Customizations > Installed** (or `agy plugin enable/disable <pack>`)—changes apply **live on the next turn with zero restart**.
2. **Compress each skill's YAML `description` to ~250–380 characters** while preserving:
   * Core capability & operating modes (e.g., Coach vs Production, read-only vs edit)
   * Explicit domain/product/multilingual trigger keywords
   * Clear `"Use when..."` activation criteria
   * *(Move exhaustive catalogs, paper counts, and framework lists into the `SKILL.md` body where they cost 0 idle tokens.)*

### Illustrative Impact (Synthetic 10-Skill Example)

Suppose you maintain 10 custom global skills whose YAML frontmatters average ~900 characters each (~9,000 chars total, roughly ~2,500–3,200 tokens depending on language mix):

* **Before (10 loose global skills, verbose descriptions):** ~9,000 frontmatter chars loaded on **every** turn.
* **After bundling into 3 toggleable packs (`disabled: true`) + compressing descriptions to ~350 chars each:**
  * **All 3 packs OFF (general chat):** **0 chars / 0 tokens** (-100% idle cost).
  * **1 pack ON (focused session):** **~1,000–1,400 chars** (~85% reduction vs before).
  * **All 3 packs ON simultaneously:** **~3,500 chars** (~60% reduction vs before, with zero trigger loss).

---

## Repository Structure

```text
antigravity-skill-token-saver/
├── LICENSE                                  # MIT License
├── README.md                                # English guide (default)
├── README.ko.md                             # Korean guide (한국어)
├── CONTRIBUTORS.md                          # Human × AI role breakdown
├── docs/
│   ├── architecture-and-budgets.md          # Official 20K budgets, 24 KB cap & progressive disclosure
│   ├── description-compression-guide.md     # Before/After YAML description compression playbook
│   └── migration-checklist.md               # Safe step-by-step migration & internal path checklist
├── templates/
│   ├── local-plugin-pack/                   # Copy-paste toggleable local plugin skeleton
│   │   ├── plugin.json                      # Ships disabled ("disabled": true)
│   │   ├── README.md
│   │   └── skills/example-workflow/SKILL.md
│   ├── project-skills.json                  # Project-scoped .agents/skills.json template
│   └── model-decision-rule.md               # Progressive-disclosure rule template
└── scripts/
    ├── audit_customization_tokens.py        # Zero-dep Python 3.10+ local token & bloat auditor CLI
    └── test_audit_customization_tokens.py   # Automated unit test suite (synthetic fixtures)
```

---

## Quick Start: Audit Your Own Setup Safely

Run the zero-dependency Python CLI to inspect your own Antigravity Rules and Skills without modifying any files. Home directory paths are **automatically masked as `~`** so you can safely review or share summaries without exposing your OS username.

```bash
# 1. Run unit tests (synthetic temporary fixtures only — never touches your real config)
python scripts/test_audit_customization_tokens.py -v

# 2. Audit your global Antigravity config (~/.gemini and ~/.agents)
python scripts/audit_customization_tokens.py

# 3. Include a specific workspace and tighten the description warning threshold (default: 450 chars)
python scripts/audit_customization_tokens.py --workspace /path/to/project --warn-chars 380

# 4. Export machine-readable JSON or Markdown report
python scripts/audit_customization_tokens.py --format markdown
python scripts/audit_customization_tokens.py --format json
```

### What the Auditor Checks
* **Rules (`GEMINI.md`, `AGENTS.md`, `rules/*.md`, enabled plugin rules):** Byte size vs Antigravity's `24,000`-byte per-file limit, `trigger` mode (`always_on` vs `model_decision`/`glob`/`manual`), and estimated always-on tokens vs the `20,000`-token Rules budget.
* **Skills (`~/.gemini/config/skills/`, `~/.agents/skills/`, enabled/disabled plugin skills, workspace skills):** Compares **always-on YAML frontmatter chars** against full `SKILL.md` body chars, flags verbose descriptions exceeding `--warn-chars`, and shows how much overhead is currently saved by disabled plugins.
* **Stale Path Detector:** Flags hardcoded `.gemini/config/skills/...` paths inside moved plugin skills so scripts and companion references don't break after migration.

---

## Deep-Dive Guides & Templates

* **Architecture & Budgets:** [docs/architecture-and-budgets.md](./docs/architecture-and-budgets.md)
* **Description Compression Playbook:** [docs/description-compression-guide.md](./docs/description-compression-guide.md)
* **Safe Migration Checklist:** [docs/migration-checklist.md](./docs/migration-checklist.md)
* **Toggleable Local Plugin Template:** [templates/local-plugin-pack/plugin.json](./templates/local-plugin-pack/plugin.json)
* **Project-Scoped Manifest Template:** [templates/project-skills.json](./templates/project-skills.json)
* **Progressive Rule Template:** [templates/model-decision-rule.md](./templates/model-decision-rule.md)

### Official Antigravity References
* [Antigravity Rules Documentation](https://antigravity.google/docs/rules)
* [Antigravity Agent Skills Documentation](https://antigravity.google/docs/skills)
* [Antigravity Plugins Documentation](https://antigravity.google/docs/plugins)
* [Customization Discovery & Manifests](https://antigravity.google/docs/customization-discovery)
* [Context Windows & Tokens](https://antigravity.google/docs/learn/context-and-tokens)

---

## Contributors

Full breakdown in [CONTRIBUTORS.md](./CONTRIBUTORS.md).

| Contributor | Role | Scope |
|---|---|---|
| <img src="https://github.com/hobby-programmer-5000.png?size=48" width="24" height="24" align="absmiddle" alt="hobby-programmer-5000" /> [`@hobby-programmer-5000`](https://github.com/hobby-programmer-5000) | **Human Creator, Architecture Director & Privacy Reviewer** | Identified the Rules vs Skills context-budget bottleneck, directed the toggleable local plugin + lossless description compression architecture, defined strict privacy boundaries, and approved MIT public release |
| <img src="https://github.com/antigravity-bot.png?size=48" width="24" height="24" align="absmiddle" alt="antigravity-bot" /> [`@antigravity-bot`](https://github.com/antigravity-bot) | **AI Research Analyst, Guide Author & Tooling Co-Developer (`Google Antigravity`)** | Verified official Antigravity budget & progressive-disclosure mechanics, authored English/Korean documentation and templates, implemented & tested the zero-dependency Python audit CLI, and ran privacy leak verification |

---

## License

Released under the **[MIT License](./LICENSE)**. Copyright (c) 2026 `hobby-programmer-5000`.

---

<p align="center">
  <img src="https://github.com/hobby-programmer-5000.png?size=48" width="22" height="22" align="absmiddle" alt="hobby-programmer-5000" />
  <a href="https://github.com/hobby-programmer-5000"><code>@hobby-programmer-5000</code></a>
  &nbsp;×&nbsp;
  <img src="https://github.com/antigravity-bot.png?size=48" width="22" height="22" align="absmiddle" alt="antigravity-bot" />
  <a href="https://github.com/antigravity-bot"><code>@antigravity-bot</code></a>
  &nbsp;·&nbsp;
  <sub>Co-built with Google Antigravity · MIT License</sub>
</p>
