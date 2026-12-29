# Copilot instructions
Follow `AGENTS.md` in the repository root. The canonical skills are in `.agents/skills/`.

- Requirements gate: do not suggest architecture or product code until `python3 scripts/check_requirements.py --gate` passes.
- Grounding & guardrails: follow `agent-grounding` and `agent-guardrails`. Do not hallucinate APIs, symbols, or test results, and do not guess a business, legal, money, privacy, or safety decision (`req-clarify`).
- Security & OWASP: use `req-security` and `policies/owasp.md` alongside `req-risk` and `req-standards`.
- Design (after `--gate` passes): follow `design-start` for impact, architecture, deployment, test plan and phases, using `design-backend` (`policies/system-design.md`, `policies/backend-architecture.md`) and `design-frontend` (`policies/frontend-ui.md`) alongside `design-architecture`. No product code until `python3 scripts/check_design.py --gate` passes, which needs a person's recorded agreement. Bug fixes that restore confirmed behaviour don't need a design.
- Engineering: follow `dev-code-reuse`, `dev-bugfix`, `dev-e2e-playwright`, and `dev-testing` (always run tests and report exact output).
- Code review: use `req-pr-review`. Flag first: secrets, OWASP/security flaws, harmful/duplicate actions, missing limits or HITL confirmation, broken API terms or laws, side effects missing from `design/01-impact.md`, untested `AC:` lines, and unverified facts.
- Optional Jira, Confluence and releases: follow `policies/atlassian.md`, `req-jira-story`, `design-confluence`, `dev-identity` and `ops-release`. Write to Jira or Confluence only after a person approves the exact text.
- Evidence and operations: follow `dev-evidence`, `ops-release`, `ops-environments`, `ops-supply-chain`, `ops-infrastructure`, `ops-slo`, `ops-incident` and `ops-resilience`. No release until `python3 scripts/check_release.py --gate --release <name>` passes. Never use a credential that can change production.
- Self-review: follow `agent-self-review` before calling work finished. Fix every Major, High and Medium issue, then review again.
- Never run `scripts/confirm_requirements.py` or `scripts/confirm_design.py`, create or edit either `confirmation.json`, or add the `no-design-needed` label.
