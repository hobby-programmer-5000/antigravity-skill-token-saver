# Safe Migration Checklist: Loose Global Skills → Toggleable Local Plugins

Moving skills out of `~/.gemini/config/skills/` into `~/.gemini/config/plugins/<pack-name>/skills/` is straightforward, **but skipping Step 2 (internal path audit) is the #1 cause of broken scripts after migration.** Follow these 5 steps in order.

---

## Step 1: Group Skills by Usage Pattern & Companion Dependencies

* Group skills you tend to use in the **same working session** into 2–4 coherent packs (e.g., `dev-audit-pack`, `writing-pack`, `media-pack`).
* **Keep tightly coupled sibling skills together.** If Skill A runs a helper script inside Skill B via relative parent resolution (e.g., `Path(__file__).parents[2] / "skill-b"`), placing both inside the same plugin keeps relative lookups working automatically.
* Choose globally unique lowercase `kebab-case` plugin names that do **not** collide with any already-installed Marketplace or local plugin.

## Step 2: Audit Hardcoded Paths Before Moving Anything

Before moving folders, search inside your skills for hardcoded references to `~/.gemini/config/skills/` or absolute OS paths:

```bash
# Built-in auditor checks stale paths automatically
python scripts/audit_customization_tokens.py
```

Look for:
* CLI commands in `SKILL.md` pointing directly to `.../.gemini/config/skills/<skill>/scripts/...`
* Markdown `file:///` links pointing to sibling `SKILL.md` files
* Python/shell fallback paths using `Path.home() / ".gemini" / "config" / "skills" / ...`

## Step 3: Create Each Local Plugin Bundle

Copy the skeleton from `templates/local-plugin-pack/` into `~/.gemini/config/plugins/<pack-name>/`:

```text
~/.gemini/config/plugins/<pack-name>/
├── plugin.json              # Required manifest ("disabled": true to start OFF)
├── README.md                # Human-facing overview (not injected into agent prompt)
└── skills/
    ├── <skill-a>/SKILL.md
    └── <skill-b>/SKILL.md
```

**Important `plugin.json` rules:**
* Keep `"disabled": true` if you want the pack to ship **OFF** by default (0 idle tokens). Once you toggle it ON in the Antigravity UI or CLI, your preference in `config.json` overrides `"disabled": true`.
* Only use documented top-level keys (`name`, `displayName`, `version`, `description`, `suggestedPrompts`, `disabled`, `logo`, `author`, `homepage`, `repository`). Unknown top-level keys are silently ignored.
* **Never hand-edit `~/.gemini/config/config.json`** to toggle plugins—always use the Antigravity App (**Customizations > Installed**) or CLI (`agy plugin enable <name>` / `agy plugin disable <name>`).

## Step 4: Move Folders, Update Paths, and Compress Descriptions

1. Move each skill directory from `~/.gemini/config/skills/<skill>` to `~/.gemini/config/plugins/<pack>/skills/<skill>`.
2. Replace every hardcoded `.gemini/config/skills/<skill>` reference with `.gemini/config/plugins/<pack>/skills/<skill>` (or a relative script path).
3. Compress each moved skill's YAML `description` following [docs/description-compression-guide.md](./description-compression-guide.md).

## Step 5: Verify Discovery, Stale Refs, and Bundled Tests

1. Run the token auditor to confirm zero leftover loose skills, zero stale paths, and reduced frontmatter sizes:
   ```bash
   python scripts/audit_customization_tokens.py
   ```
2. Run any bundled unit test scripts inside your moved skills to confirm zero broken imports or paths.
3. Open **Customizations > Installed** in Antigravity (or run `agy plugin list`) to verify every new pack appears cleanly and toggles ON/OFF live without a restart.
