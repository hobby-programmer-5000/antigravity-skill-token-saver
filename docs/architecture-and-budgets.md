# Architecture & Context Budgets in Google Antigravity

This reference summarizes how Google Antigravity loads **Rules**, **Skills**, **Plugins**, and **MCP Tools** into the system prompt and how its built-in context budgets behave.

## 1. Two Separate 20,000-Token Budgets

In Antigravity's **Customizations** panel (`Settings > Customizations`), always-on prompt overhead is split into two independent `20,000`-token budgets:

1. **Rules Budget (`20,000` tokens):**
   * Shared by active global and `always_on` rules (`GEMINI.md`, `AGENTS.md`, `~/.gemini/config/rules/*.md`, workspace `.agents/rules/*.md`, and enabled user/partner plugin rules).
   * **Per-file cap (`24,000` bytes / 24 KB):** Any single rule file exceeding 24,000 bytes (after expanding `@[label](path)` includes) is truncated on line boundaries.
   * **Automatic demotion:** If total active rules exceed 20,000 tokens, Antigravity demotes the largest rule files from full inline text to lightweight path pointers (`- <path>: <description>`) so the agent can read them on demand.
   * Built-in plugin rules are exempt from the user rules budget.

2. **Other Customizations Budget (`20,000` tokens):**
   * Shared by active **Skills metadata** (frontmatter index), **MCP Tools**, workflows, and custom subagents.
   * If this budget is exceeded, large customizations are excluded automatically.

## 2. Progressive Disclosure: What Loads Upfront vs On Demand

```text
Turn 0 (Every Conversation Turn — System Prompt)
├── Rules (always_on / GEMINI.md / AGENTS.md)   --> FULL BODY injected
├── Rules (trigger: model_decision / glob)       --> path + description only
├── Rules (trigger: manual)                      --> NOT injected (0 tokens)
├── Skills (enabled global/workspace/plugin)     --> name + path + description injected
├── Skills (inside a disabled plugin)            --> NOT injected (0 tokens)
└── MCP Tools (lazy-loaded by default)           --> compact tool list until called

On Activation (Only When Selected or Explicitly Invoked)
├── Skill activated (auto or /<skill-name>)      --> Full SKILL.md body + referenced files
└── Rule activated (model_decision / @mention)   --> Full rule body
```

## 3. Why Skills Can Rival or Exceed Rules in Idle Overhead

* **Per-item cost:** A single `always_on` rule file (e.g., an 18 KB `GEMINI.md`) is vastly heavier than a single skill entry.
* **Aggregate cost:** Because skills accumulate easily across global folders and installed plugins (often 20–40+ skills), verbose 700–1,300-character YAML `description` blocks multiply across every turn.
* **Key insight:** `SKILL.md` YAML frontmatter supports `name` and `description`—there is no per-skill `trigger: manual` flag analogous to modular rules. Therefore, to eliminate idle cost for skills you do not need every day, **control discovery scope** via:
  1. **Toggleable Local Plugins** (`~/.gemini/config/plugins/<pack>/` with `"disabled": true`),
  2. **Project-Scoped Manifests** (`.agents/skills.json` with `include_only`), or
  3. **Outside-Discovery Vault + `@` file mentions** when a skill is rarely needed.

## 4. Official Documentation Links

* Rules & Budgets: https://antigravity.google/docs/rules
* Agent Skills: https://antigravity.google/docs/skills
* Plugins & Enable/Disable Lifecycle: https://antigravity.google/docs/plugins
* Customization Discovery & Manifests: https://antigravity.google/docs/customization-discovery
* `@` Mentions: https://antigravity.google/docs/at-mentions
* Context Windows & Tokens: https://antigravity.google/docs/learn/context-and-tokens
