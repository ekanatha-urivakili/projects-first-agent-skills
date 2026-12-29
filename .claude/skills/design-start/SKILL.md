---
name: design-start
description: Start here after the requirements gate passes and before product code. Plans how confirmed requirements fit the existing system - impact, architecture, data, deployment, tests and phases - and holds the design gate.
---
# Technical design workflow

Run `python3 scripts/check_requirements.py --gate` first. If it fails, stop and use `req-start`: there is no design before confirmed requirements.

## Context discipline
Read only the `SKILL.md`, template, and specific `policies/` guide needed for the active step. Do not preload unused skills or policy references into context.

## Governance profiles
`check_design.py --gate` automatically reads the locked profile from `requirements/confirmation.json`:
- `lite`: `02-architecture.md` (flowchart), `05-test-plan.md` (`unit`, `integration`, `security`), `06-delivery-plan.md`, `07-design-review.md`
- `standard`: adds `01-impact.md` (`IM`), `04-deployment.md` (env/secrets), `sequenceDiagram`, `e2e` and `regression` tests
- `strict` (default): all 7 files including `03-data-model.md` (`erDiagram`) and all 7 test kinds

Every profile still enforces full `Must` -> `DC`/`TC`/`PH` coverage, `SR` -> `security` test, secret `Default: none` (whenever `04-deployment.md` exists), and the requirements fingerprint match.

| Step | Skill | Writes in design/ | IDs |
|---|---|---|---|
| 1 | design-impact | 01-impact.md | IM |
| 2 | design-architecture | 02-architecture.md, 03-data-model.md | DC |
| 3 | design-deployment | 04-deployment.md | |
| 4 | design-test-plan | 05-test-plan.md | TC |
| 5 | design-delivery-plan | 06-delivery-plan.md | PH |
| 6 | design-review | 07-design-review.md | |

Companion guides used during steps 2–4: `design-backend` (15 core system design concepts, backend architecture rules, caching, observability, database design, optional RBAC) and `design-frontend` (UI design libraries, React/Next.js/Angular/Vue/TypeScript/Vite/Tailwind/CSS/HTML/JS architecture, accessibility and browser security).

Optional: `dev-identity` and `policies/identity-api.md` when the design touches accounts or sign-in, and `design-confluence` to publish the reviewed files as pages.

Each skill has templates beside it. Copy the template, then replace every `<fill: ...>`.
Read the files that exist, then run the first step that is missing. Run `python3 scripts/check_design.py` after each step.
Product code starts when a person has recorded their agreement with `scripts/confirm_design.py`, `python3 scripts/check_design.py --gate` passes, and that confirmation is merged.

## When a full design is not needed
- A bug fix that restores confirmed behaviour: use `dev-bugfix`, and ask a person to label the pull request `no-design-needed`. Come back here if it changes an interface, stored data, configuration or permissions.
- Match the depth to the change. A small feature may need a few lines per file. Say why a file is short; don't skip it.

## Rules for every file
- One line per item, long lines may continue on indented lines:
  - `- [IM-1] High|Medium|Low: effect (evidence: path/to/file:line, trace: US-1)`
  - `- [DC-1] New|Changed|Reused: component and its job (trace: US-1, RR-1)`
  - `- [TC-1] unit|integration|e2e|regression|performance|security|compliance: check (trace: US-1)` with an indented `Expect:` line
  - `- [PH-1] Phase: goal (trace: US-1, DC-1)` with indented `Exit:` and `Rollback:` lines
- `trace:` names the requirement or design IDs the item serves.
- Something that does not apply gets its own line with a reason: `N/A erd: stores no data`. Topics: impact, sequence, erd, env, and the seven test kinds.
- Diagrams are Mermaid in the Markdown file, so they are reviewed as text and change with the code.
- Claims about the existing system cite a file you have read (`agent-grounding`). Unknown is `UNVERIFIED`, which fails the gate.
- A design that needs a different requirement goes back to the requirement file, its review and a person's confirmation. Never bend the requirement here.
- Never write a secret, a real host name that is private, or personal data in a design file.
