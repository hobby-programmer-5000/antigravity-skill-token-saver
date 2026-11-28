# Lossless YAML `description` Compression Guide

The `description` field inside a skill's `SKILL.md` frontmatter has **one job**: help the primary agent decide *whether* to activate the skill for the current user prompt. Once activated, the agent reads the full `SKILL.md` body.

Putting exhaustive reference lists, research counts, or implementation internals inside `description` wastes always-on tokens on every single turn without improving routing accuracy.

---

## 1. What to Keep vs What to Move into `SKILL.md` Body

| Keep in `description` (Routing Signal) | Move to `SKILL.md` Body (0 Idle Cost) |
| :--- | :--- |
| Core purpose in 1 crisp clause | Background history, paper/video counts, bibliography summaries |
| Distinct operating modes (e.g., Coach vs Production, read-only vs edit) | Step-by-step gate descriptions and sub-rubrics |
| Hard behavioral boundaries (e.g., "defensive-only", "never rewrites user prose") | Exhaustive lists of 20+ sub-standards, agencies, or file formats |
| High-frequency trigger terms (including multilingual synonyms users actually type) | Repeated marketing adjectives ("comprehensive", "battle-tested", "end-to-end") |
| Explicit `"Use when..."` activation triggers | Command-line flag lists and script filenames |

**Target length:** **250–380 characters** (~65–110 tokens in English, ~100–140 tokens with CJK keywords).

---

## 2. Generic Before / After Examples

### Example A: Security / Compliance Audit Skill (~1,150 chars → ~310 chars, -73%)

**Before (Bloated — enumerates every layer & jurisdiction upfront):**
```yaml
---
name: example-security-auditor
description: >-
  Comprehensive, battle-tested, strictly defensive full-stack security, malware detection,
  privacy compliance, and anti-shortcut auditing skill grounded in 15 peer-reviewed papers
  and multi-region guidelines. Covers Web/API, Application, OS, Kernel, Memory, Network,
  Cloud/Kubernetes/Container/IaC, Supply Chain/CI-CD, Cryptography, Hardware/IoT, AI/MCP,
  and Database layers across EU GDPR/ePrivacy/NIS2/DORA, US NIST/CISA/OWASP/MITRE, UK NCSC,
  DE BSI, FR ANSSI, KR KISA/PIPA, JP IPA/APPI, AU ASD, and ISO/IEC standards. Detects CVEs,
  patch bypasses, invisible Unicode tricks, build-time backdoors, unauthorized telemetry,
  and deceptive shortcuts while unconditionally refusing offensive requests. Use whenever
  the user asks to audit code for security, malware, privacy, compliance, or hardening.
---
```

**After (Compressed — same routing precision, ~73% fewer idle chars):**
```yaml
---
name: example-security-auditor
description: >-
  Strictly defensive full-stack code security, malware/obfuscation, and privacy compliance
  audit skill; refuses all offensive or evasion requests. Covers CVEs, supply-chain backdoors,
  unauthorized egress, and global standards (OWASP/NIST/GDPR). Use when auditing code for
  security, malware, privacy/compliance, or defensive hardening.
---
```

### Example B: Multilingual Writing / Style Editor Skill (~680 chars → ~270 chars, -60%)

**Before:**
```yaml
---
name: example-prose-editor
description: >-
  Comprehensive editorial skill that removes robotic phrasing, translationese, repetitive
  structures, and hidden Unicode artifacts across English, Korean, Japanese, and Chinese
  while strictly preserving factual data, numbers, citations, and author voice. Supports
  four distinct modes (write, review, refactor, recreate), six genre routing profiles
  (blog, technical docs, academic papers, fiction, social posts, business memos), and
  deterministic Python pre-scan plus post-edit fidelity verification scripts. Use whenever
  the user asks to humanize drafts, remove AI tone, audit writing patterns, or polish prose.
---
```

**After:**
```yaml
---
name: example-prose-editor
description: >-
  Removes robotic phrasing, translationese, and hidden Unicode artifacts across EN/KO/JA/ZH
  while preserving facts and voice via write/review/refactor/recreate modes and Python
  fidelity checks. Use when asked to humanize drafts, remove AI tone, audit writing patterns,
  or polish prose.
---
```

---

## 3. Quick Compression Checklist

1. Strip filler qualifiers (`comprehensive`, `battle-tested`, `end-to-end`, `state-of-the-art`).
2. Collapse long parenthetical catalogs (`(A, B, C, D, E, F, G, H, I, J)`) to 3–4 representative anchor terms.
3. Preserve **every** distinct user intent in the `"Use when..."` sentence.
4. Preserve **every** hard guardrail (e.g., read-only, defensive-only, default Coach Mode) so the agent never misroutes an incompatible request.
5. Re-run `python scripts/audit_customization_tokens.py` to confirm all active skills sit cleanly under your `--warn-chars` threshold.
