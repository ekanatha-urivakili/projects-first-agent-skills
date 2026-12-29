# Changelog

## Unreleased

Nothing yet.

## [1.4.1](https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/tag/v1.4.1) — 2026-12-29

- Added **three worked trading examples** in `docs/demos/`, one for each profile, and `docs/demos/local-to-production.md`, which follows one Jira ticket through local, test, staging and production. Nothing was built, so results and sign-offs stay pending and the release gate refuses the examples. `scripts/tests/test_demos.py` checks them in CI; the installer doesn't copy it.
- Corrected the Trading 212, Interactive Brokers and Alpaca facts in `domains/trading/broker-apis.md` after reading the official pages again on 29 December 2026. **If you relied on the older version, read it again**, above all the approvals needed before other people use your app.

## [1.4.0](https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/tag/v1.4.0) — 2026-12-29

- Closed six gaps in the gates. **If your project already uses the kit, read this before upgrading:**
  - CI runs the gates from the base commit (`scripts/check_changes.py`), so a pull request can't change the scripts that check it. A `confirmation.json` can't be merged together with product code.
  - Only the kit's own files skip the gates. Deployment scripts, other workflows and web pages under `docs/` now need them.
  - Product code always needs a design, even with no `design/` folder. A person can exempt a fix with the `no-design-needed` label.
  - A person records their agreement to the design with `scripts/confirm_design.py` in `design/confirmation.json`. Each existing design needs this once.
  - A question in `open-questions.md` that isn't in the documented format fails the check, including an answered one with no `-> answer`.
  - `scripts/check_evidence.py` compares a JUnit report with the tests planned for a phase.
  - `scripts/install.py` stops when a kit file was edited locally (`--keep-local`, `--overwrite-local`). The first upgrade from v1.3.0 or older lists every kit file that changed.
  - An edit between the kit's markers in `AGENTS.md` or `.github/copilot-instructions.md` also stops the installer. Before, an upgrade removed it without saying so, even with `--keep-local`.
  - More badly formatted questions fail the check, such as `Q-1: ...`, `(Q-1) blocking`, `• [Q-1]` and `Blocking: ...`. A blocking question after a byte order mark or an unusual line break is no longer missed.
  - The repository variable `KIT_MIN_PROFILE` sets the lowest allowed profile without editing the workflow.
- Added **evidence and operations** (37 → 44 skills):
  - `dev-evidence` and `scripts/report_status.py` print a traceability matrix with real test results and a one-page status. `--check` fails if any Must has no passing test.
  - `scripts/check_release.py --gate --release <name>` is a third gate, for the release pipeline. It works without Jira (`ops/releases/<name>.md`) or uses the Jira plans.
  - What it needs grows with the profile: `lite` only the release record, `standard` also `ops-environments` and `ops-supply-chain`, `strict` also `ops-infrastructure`, `ops-slo`, `ops-incident` and `ops-resilience`. Projects that don't run it are not blocked by missing files.
  - New always-on rule: an agent never holds a credential that can change production, even with approval. CI fails if `ops/environments.md` says otherwise.
- Corrected statements in `README.md` and `SECURITY.md` that claimed more than the scripts do.
- Added an **optional Jira, Confluence and release track** (33 → 37 skills). Projects that don't use it are unaffected:
  - `req-jira-story` checks a ticket for callers, endpoints, headers, bodies, status codes, roles, success and failure criteria, quality targets, OWASP, notifications, MFA and tests, and turns the answers into requirement IDs.
  - `design-confluence` publishes the Git documents as pages. `dev-identity` covers sign-up, sign-in, reset, TOTP and passkeys, with integration tests against a real local Ory, Keycloak or OpenBao.
  - `ops-release` plans test, staging and production: configuration, deployment, support notice, escalation, regression and edge cases, known issues with Jira keys, and sign-offs.
  - `policies/atlassian.md` (access and approval rules) and `policies/identity-api.md` (contract, rules and tests for account APIs).
  - `scripts/check_delivery.py` with unit tests, run in CI. It fails a story marked READY with an open gap, and a production plan with a missing sign-off, a different build or a ticket that skipped staging.

## [1.3.0](https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/tag/v1.3.0) — 2026-12-29

- Added **tiered governance profiles** (`lite`, `standard`, `strict`) to `scripts/check_requirements.py`, `scripts/confirm_requirements.py`, and `scripts/check_design.py`:
  - The human locks the chosen profile in `requirements/confirmation.json` via `--profile`; CLI flags cannot override or downgrade a confirmed profile, and CI can enforce a minimum tier with `--min-profile`.
  - Added per-ID normalized SHA-256 hashes (`items`) to `confirmation.json`, ID-level drift reporting on `check_requirements.py --gate`, and `confirm_requirements.py --delta` for fast mid-sprint re-confirmation.
- Added zero-dependency safe installer `scripts/install.py` (`--target`, `--dry-run`) with unit tests (`scripts/tests/test_install.py`) that merges `AGENTS.md`, `CLAUDE.md`, and `.github/copilot-instructions.md` via sentinel markers and deep-merges `.claude/settings.json` deny rules without overwriting existing `requirements/` or `design/` files.
- Added explicit **context discipline** (progressive disclosure / lazy loading) rules to `req-start`, `design-start`, and `AGENTS.md`, synced `.claude/skills/`, and updated `README.md`, `docs/architecture.md`, and `SECURITY.md` with a 60-second before/after demo, cross-host compatibility matrix, hard-case enforcement table, prompt-injection threat model, and versioning/maintenance policy.

## [1.2.0](https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/tag/v1.2.0) — 2026-12-28

- Added 3 new canonical policy references and 2 new design skills (31 → 33), synced across `.agents/skills/` and `.claude/skills/`:
  - `policies/system-design.md`: All 15 core system design concepts (indexing, caching, horizontal scaling, load balancing, CDN, API gateway, rate limiting, message queues, event-driven design, replication, sharding, consistent hashing, CAP theorem, distributed transactions, fault tolerance) organized by growth tier with "when to adopt / price / when to skip / how to test", plus observability, optional RBAC/ABAC, and database design fundamentals.
  - `policies/backend-architecture.md` & `design-backend`: Backend layering, API contracts, optional RBAC, database design/indexing/migrations, caching contracts, idempotency/resilience, and observability rules.
  - `policies/frontend-ui.md` & `design-frontend`: UI design library selection matrix and architecture rules for React, Next.js, Angular, Vue, TypeScript, Vite, Tailwind CSS, CSS, HTML, and JavaScript, covering WCAG accessibility, design tokens, RSC/SSR boundaries, and browser security.
  - Added `.github/prompts/backend-design.prompt.md` and `.github/prompts/frontend-design.prompt.md`, and wired the new policies into `design-start`, `design-architecture` (+ `architecture-template.md`), `design-deployment`, `design-test-plan`, `design-review`, and `req-pr-review`.
  - Updated the README and architecture diagrams to show where the companion skills apply and how their decisions feed deployment, testing, and review.
- Added repository hero & Social Preview banner (`docs/banner.png`, 1280×640) to `README.md`, along with end-to-end Mermaid workflow/traceability diagrams, a Human Approval Checkpoints & Recording matrix, and a dedicated architecture & governance guide (`docs/architecture.md`) (#7).
- Updated `.github/ISSUE_TEMPLATE/new-skill.md` and `AGENTS.md` to reflect the design phase and `docs/` architecture guide.
- Merged design phase, self-review rule, and Chromium E2E testing (#6), adding 9 new skills (22 → 31):
  - `design-start`, `design-impact`, `design-architecture`, `design-deployment`, `design-test-plan`, `design-delivery-plan` and `design-review`, with templates for impact, HLD, LLD, sequence diagrams, ERD, environment variables, test cases and phases
  - `dev-e2e-playwright` for browser end-to-end tests in Chromium, with a configuration, a hardened screenshot/video fixture (`evidence.ts`), and a runnable example
  - `agent-self-review`, always on: review the whole change, fix every Major, High and Medium issue, and review again until clean
- Reviews now share one severity scale: Major, High, Medium and Low. `GATE: PASS` and `DESIGN: PASS` need no open finding above Low.
- Added `scripts/make_gifs.py` (with unit tests and safe path/subprocess handling), which turns Playwright videos into GIFs. Screenshots and GIFs stay in `e2e-evidence/`, which is ignored by Git.
- Added `scripts/check_design.py` with unit tests. Its `--gate` checks that every Must is designed, delivered and tested, that serious side effects have tests, that secrets have no default value, and that the review matches the current requirements fingerprint (`--fingerprint`).
- Hardened `.claude/settings.json` to deny `Read(./playwright/.auth/**)` so saved browser auth state is never read by Claude Code.
- Fixed `scripts/check_requirements.py` silently ignoring a requirement written with `*`, a number or an indent. It now reports the line.
- CI runs the design check. Pull requests that change `design/` need the requirements gate. Product changes also need the design gate when a `design/` folder exists or is being deleted.
- Updated `policies/owasp.md` to the OWASP Top 10:2025, added the item lists for Web, API, LLM and Agentic with test ideas, and added the Web Security Testing Guide.
- Added test and evidence ideas for each standard to `policies/standards.md`.
- Extended `dev-testing`, `dev-bugfix`, `dev-code-reuse`, `req-pr-review` and the requirement skills to use the design files.

## [1.1.0](https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/tag/v1.1.0) — 2026-12-28

- Added 6 new skills (16 → 22), synced across `.agents/skills/` and `.claude/skills/`:
  - `req-security` (OWASP Web, API, LLM/Agentic Top 10 & ASVS security requirements with `SR` ID support)
  - `agent-guardrails` (Human-in-the-Loop checkpoints, blast-radius limits, prompt-injection defense, anti-bypass rules)
  - `agent-grounding` (anti-hallucination, zero-assumption, evidence-first verification)
  - `dev-testing` (always-run-tests discipline and `AC:`/`RR`/`SR` test mapping)
  - `dev-code-reuse` (search-before-writing, single source of truth, modularity)
  - `dev-bugfix` (root-cause debugging with failing regression tests first)
- Added `policies/owasp.md` and linked it from `policies/standards.md`.
- Hardened `.claude/settings.json` to deny `Edit(/requirements/confirmation.json)`, all `confirm_requirements.py` invocations, and private key reads (`*.pem`, `*.key`).
- Fixed bugs and hardened validation in `scripts/check_requirements.py`, `scripts/confirm_requirements.py`, and `scripts/sync_skills.py` (schema validation, self-trace rejection, empty `source:`/`AC:` rejection, `UNVERIFIED` on `Must` check, YAML frontmatter validation, `.DS_Store` ignore).
- Added zero-dependency Python `unittest` suites in `scripts/tests/` and wired them into GitHub Actions CI.
- Updated `AGENTS.md`, Cursor rules, Copilot instructions/prompts, `README.md`, `CONTRIBUTING.md`, `CODEOWNERS`, and issue templates for public contributors.

## [1.0.0](https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/tag/v1.0.0)

- Initial public release of the requirements-first kit, with 16 skills and entry points for Claude Code, Codex, Cursor, and GitHub Copilot.
- Includes a human-confirmed requirements gate, Python validation scripts, and GitHub Actions checks.
- Includes policy references, starter domain packs, a worked trading example, and two PDF guides.
- Adds an original project logo, a contributor guide, a code of conduct, and private security reporting instructions.
