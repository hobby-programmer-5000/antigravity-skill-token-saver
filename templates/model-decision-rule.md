---
trigger: model_decision
description: "Apply when writing or reviewing SQL schema changes and database migrations."
---

# Database Migration Guidelines (Modular Rule Template)

Place bulky domain-specific rules in `~/.gemini/config/rules/<topic>.md` (or `.agents/rules/<topic>.md`) with `trigger: model_decision` instead of keeping everything inside `GEMINI.md` or `AGENTS.md`.

* Only the file path and short `description` are injected upfront.
* The full body below is read on demand when the task matches.

## Rules

1. Never drop or rename a live column in a single deployment; use expand-and-contract migrations.
2. Prefer non-blocking index creation (`CREATE INDEX CONCURRENTLY` where supported).
3. Always provide a verified rollback plan for destructive schema updates.
