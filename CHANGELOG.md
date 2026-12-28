# Changelog

## [1.1.0](https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/tag/v1.1.0) — 2026-12-28

- Added 6 new skills (16 → 22), synced across `.agents/skills/` and `.claude/skills/`:
  - `req-security` (OWASP Web, API, LLM/Agentic Top 10 & ASVS security requirements with `SR` ID support)
  - `agent-guardrails` (Human-in-the-Loop checkpoints, blast-radius limits, prompt-injection defense, anti-bypass rules)
  - `agent-grounding` (anti-hallucination, zero-assumption, evidence-first verification)
  - `dev-testing` (always-run-tests discipline and `AC:`/`RR`/`SR` test mapping)
  - `dev-code-reuse` (search-before-writing, single source of truth, modularity)
  - `dev-bugfix` (root-cause debugging with failing regression tests first)
- Added `policies/owasp.md` and linked it from `policies/standards.md`.
- Hardened `.claude/settings.json` to deny `Write(./requirements/confirmation.json)`, all `confirm_requirements.py` invocations, and private key reads (`*.pem`, `*.key`).
- Fixed bugs and hardened validation in `scripts/check_requirements.py`, `scripts/confirm_requirements.py`, and `scripts/sync_skills.py` (schema validation, self-trace rejection, empty `source:`/`AC:` rejection, `UNVERIFIED` on `Must` check, YAML frontmatter validation, `.DS_Store` ignore).
- Added zero-dependency Python `unittest` suites in `scripts/tests/` and wired them into GitHub Actions CI.
- Updated `AGENTS.md`, Cursor rules, Copilot instructions/prompts, `README.md`, `CONTRIBUTING.md`, `CODEOWNERS`, and issue templates for public contributors.

## [1.0.0](https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/tag/v1.0.0)

- Initial public release of the requirements-first kit, with 16 skills and entry points for Claude Code, Codex, Cursor, and GitHub Copilot.
- Includes a human-confirmed requirements gate, Python validation scripts, and GitHub Actions checks.
- Includes policy references, starter domain packs, a worked trading example, and two PDF guides.
- Adds an original project logo, a contributor guide, a code of conduct, and private security reporting instructions.
