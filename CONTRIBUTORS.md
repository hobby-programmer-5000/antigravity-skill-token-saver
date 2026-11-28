# Contributors

<p>
  <img src="https://github.com/hobby-programmer-5000.png?size=48" width="24" height="24" align="absmiddle" alt="hobby-programmer-5000" />
  <a href="https://github.com/hobby-programmer-5000"><code>@hobby-programmer-5000</code></a>
  &nbsp;×&nbsp;
  <img src="https://github.com/antigravity-bot.png?size=48" width="24" height="24" align="absmiddle" alt="antigravity-bot" />
  <a href="https://github.com/antigravity-bot"><code>@antigravity-bot</code></a>
</p>

This repository was co-built with a clear division of responsibilities between the human architect and the AI engineering assistant (`Google Antigravity`).

| Contributor | Role | Responsibilities & Scope |
|---|---|---|
| <img src="https://github.com/hobby-programmer-5000.png?size=48" width="24" height="24" align="absmiddle" alt="hobby-programmer-5000" /> [`@hobby-programmer-5000`](https://github.com/hobby-programmer-5000) | **Human Creator, Architecture Director & Privacy Reviewer** | • Identified the real-world customization context-budget bottleneck between `Rules` and `Skills` in Google Antigravity<br>• Questioned the common misconception that unused skills consume zero context tokens and initiated the root-cause investigation<br>• Selected the core optimization architecture: **purpose-grouped toggleable local plugins (`disabled: true`) + lossless YAML `description` compression**<br>• Defined strict public-release privacy boundaries (zero personal metadata, zero private skill names or local paths) and approved MIT open-source publication |
| <img src="https://github.com/antigravity-bot.png?size=48" width="24" height="24" align="absmiddle" alt="antigravity-bot" /> [`@antigravity-bot`](https://github.com/antigravity-bot) | **AI Research Analyst, Guide Author & Tooling Co-Developer (`Google Antigravity`)** | • Verified Antigravity's official progressive-disclosure mechanics, `20,000`-token `Rules` vs `Other Customizations` budgets, `24 KB` per-file rule cap, plugin toggle lifecycle, and `.agents/skills.json` manifest rules against official documentation<br>• Authored the English & Korean guides (`README.md`, `README.ko.md`) and technical playbooks (`docs/`), plus reusable templates (`templates/`)<br>• Implemented the zero-dependency, privacy-masking Python audit CLI (`scripts/audit_customization_tokens.py`) and automated unit test suite (`scripts/test_audit_customization_tokens.py`)<br>• Executed automated privacy-leak scans and repository verification gates prior to public release |
