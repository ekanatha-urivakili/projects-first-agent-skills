# Copilot instructions
Follow AGENTS.md in the repository root. The skills are in `.agents/skills`.

- This repository is in its requirements phase. Do not suggest architecture or product code until `python3 scripts/check_requirements.py --gate` passes.
- Ask when something is unclear. Do not guess a business, legal, money or safety decision.
- In code review, use the req-pr-review skill. Flag first: secrets, an action that can happen twice or can't be undone, a missing limit, an API term or law being broken, a fact with no source or date.
- Never create or edit `requirements/confirmation.json`.
