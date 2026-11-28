---
name: example-workflow
description: >-
  Runs a structured pre-release checklist (lint, tests, changelog diff, and link verification)
  for repository releases. Use when preparing a release, verifying pull request readiness, or
  running pre-publish quality checks.
---

# Example Release Workflow

Keep detailed procedures, checklists, and long catalogs **here in the Markdown body** rather than in the YAML `description` above. This body is loaded only when the skill is activated.

## Steps

1. Inspect repository status and verify there are no unintended untracked artifacts.
2. Run the project's automated test suite and confirm exit code `0`.
3. Verify documentation links, license headers, and version tags match the release target.
4. Report exact commands run and verified results.
