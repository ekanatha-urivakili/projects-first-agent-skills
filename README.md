# Projects First Agent Skills

<img src="docs/logo.png" alt="Projects First logo, a checklist with a check mark" width="96" height="96">

Define what to build, what legal, security, and OWASP constraints apply, and who approved the requirements before your AI coding agent designs architecture or writes product code. Then plan how it fits the existing system—impact, HLD/LLD, ERD, deployment, tests, and phases—and enforce guardrails, anti-hallucination grounding, code reuse, root-cause bug fixing, and always-run-tests discipline during engineering.

[![Requirements checks](https://github.com/ekanatha-urivakili/projects-first-agent-skills/actions/workflows/requirements.yml/badge.svg)](https://github.com/ekanatha-urivakili/projects-first-agent-skills/actions/workflows/requirements.yml)
[![Latest release](https://img.shields.io/github/v/release/ekanatha-urivakili/projects-first-agent-skills)](https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/latest)
[![MIT license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)

## Why this kit exists

AI coding agents are fast at writing code, which makes it easy to ship the wrong product, violate an API policy or law, skip OWASP security controls, hallucinate facts, or bypass human approval. This repository gives you:

- **A hard requirements gate** enforced by zero-dependency Python checks and GitHub Actions CI before architecture or product code is allowed.
- **A design gate** that checks every Must requirement is designed, delivered in a phase, and tested, and that every serious side effect has a test.
- **31 modular agent skills** covering discovery, compliance, ISO/standards, OWASP security, impact analysis, architecture, deployment, test planning, Playwright e2e in Chromium, self-review, Human-in-the-Loop (HITL) guardrails, anti-hallucination grounding, code reuse, root-cause debugging, testing, and PR review.
- **Cross-tool compatibility** from one canonical source (`.agents/skills/`) with automated sync to `.claude/skills/`, plus rules and prompts for Claude Code, Codex, Cursor, GitHub Copilot, and any `AGENTS.md`-compatible agent.

## Quick start

**Prerequisites:** Python 3 (standard library only—no packages to install) and an AI coding tool that reads project files.

### Option 1: Start a new project from this template
1. Click **Use this template** on GitHub (or download the [latest release](https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/latest)).
2. Open the repository in your AI coding tool and say:
   > **Use the `req-start` skill to help me define requirements.**
3. Answer the blocking questions in `requirements/open-questions.md` and work through discovery, compliance, OWASP security, risk, integrations, and testable user stories.
4. When `requirements/07-readiness-review.md` records `GATE: PASS`, review the requirements yourself and confirm them in your terminal:
   ```sh
   python3 scripts/confirm_requirements.py
   python3 scripts/check_requirements.py --gate
   ```
5. Once `--gate` passes, say **Use the `design-start` skill**. It writes the impact, architecture, deployment, test and phase plans in `design/`. Agree to the design, then check it:
   ```sh
   python3 scripts/check_design.py --gate
   ```
6. Build one phase at a time with `dev-code-reuse`, `dev-bugfix`, `dev-testing`, `dev-e2e-playwright`, and `req-pr-review`.

> The starter deliberately fails `--gate` until requirements are complete, the review passes, and a human runs `scripts/confirm_requirements.py`. Any later edit to a confirmed file invalidates `requirements/confirmation.json` and requires re-confirmation.

### Option 2: Add the kit to an existing repository
Copy these paths into your repository root (merging with any existing instruction files or workflows):
- `AGENTS.md`, `CLAUDE.md`
- `.agents/skills/`, `.claude/`
- `.cursor/rules/`, `.github/` (instructions, prompts, and workflow)
- `policies/`, `domains/`, `requirements/`, `scripts/`

Requirements still come first. Once their gate passes, `design-impact` maps your existing code and what each requirement affects.

Verify everything locally:
```sh
python3 scripts/sync_skills.py --check
python3 -m unittest discover -s scripts/tests -v
python3 scripts/check_requirements.py
python3 scripts/check_design.py
```

## Use it with your AI coding tool

| Tool | Instructions & skills | Example invocation |
| --- | --- | --- |
| **Claude Code** | [CLAUDE.md](CLAUDE.md), [`.claude/skills/`](.claude/skills/), [`.claude/settings.json`](.claude/settings.json) | `/req-start` |
| **Codex** | [AGENTS.md](AGENTS.md) and [`.agents/skills/`](.agents/skills/) | `$req-start` |
| **Cursor** | [AGENTS.md](AGENTS.md), [`.cursor/rules/`](.cursor/rules/), and [`.agents/skills/`](.agents/skills/) | Ask for `req-start` |
| **GitHub Copilot** | [Copilot instructions](.github/copilot-instructions.md), [`.agents/skills/`](.agents/skills/), and [reusable prompts](.github/prompts/) | Ask for `req-start` |
| **Other `AGENTS.md` tools** | [AGENTS.md](AGENTS.md) and [`.agents/skills/`](.agents/skills/) | Ask for `req-start` |

## Skills catalog (31 skills)

All canonical skills live in [`.agents/skills/`](.agents/skills/) and are mirrored to [`.claude/skills/`](.claude/skills/) via `python3 scripts/sync_skills.py`.

### Always-on guardrails & grounding
| Skill | What it enforces |
| --- | --- |
| [`agent-grounding`](.agents/skills/agent-grounding/SKILL.md) | No hallucinations, no speculation, no unverified assumptions; cite `file:line` or URL + date, or mark `UNVERIFIED` |
| [`agent-guardrails`](.agents/skills/agent-guardrails/SKILL.md) | Human-in-the-Loop (HITL) approval checkpoints, blast-radius limits, prompt-injection defense, and anti-bypass rules |
| [`agent-self-review`](.agents/skills/agent-self-review/SKILL.md) | Review the whole change before calling it finished; fix every Major, High and Medium issue, then review again until clean |
| [`req-clarify`](.agents/skills/req-clarify/SKILL.md) | Ask structured questions (max 3 at a time with options and recommendations) instead of guessing |

### Requirements, compliance, ISO & OWASP security (pre-gate)
| Skill | Output / focus |
| --- | --- |
| [`req-start`](.agents/skills/req-start/SKILL.md) | Entry point: picks the next step, loads domain packs, holds the `--gate` |
| [`req-discovery`](.agents/skills/req-discovery/SKILL.md) | `01-discovery.md` — problem, users, scope, non-goals, measurable success & harm avoided |
| [`req-market-research`](.agents/skills/req-market-research/SKILL.md) | `02-market.md` — sourced comparison of existing alternatives and positioning |
| [`req-business`](.agents/skills/req-business/SKILL.md) | `03-brd.md` (`BR`) — objectives, stakeholders, costs, constraints, release 1 boundary |
| [`req-compliance`](.agents/skills/req-compliance/SKILL.md) | `04-compliance.md` (`CR`) — country rules, privacy, children, AI transparency, accessibility |
| [`req-standards`](.agents/skills/req-standards/SKILL.md) | Maps requirements and gaps against ISO 9001, ISO/IEC 27001, 27701, 42001, WCAG, PCI DSS |
| [`req-integrations`](.agents/skills/req-integrations/SKILL.md) | `04-integrations.md` (`IR`) — third-party API terms, data/AI usage rules, failure modes |
| [`req-domain-pack`](.agents/skills/req-domain-pack/SKILL.md) | Creates or updates field-specific packs in `domains/` |
| [`req-logic-and-ai`](.agents/skills/req-logic-and-ai/SKILL.md) | `05-logic.md` (`LR`) — business rules, evaluation metrics, AI citation & human-review rules |
| [`req-risk`](.agents/skills/req-risk/SKILL.md) | `05-risk.md` (`RR`) — worst-case bounds, safe defaults, idempotency, stop switches, audit trails |
| [`req-security`](.agents/skills/req-security/SKILL.md) | `05-risk.md` / `05-nfr.md` (`SR`) — OWASP Web, API, LLM/Agentic Top 10 & ASVS threat controls |
| [`req-quality`](.agents/skills/req-quality/SKILL.md) | `05-nfr.md` (`NF`) — measurable latency, uptime, recovery, privacy, WCAG, and cost ceilings |
| [`req-product`](.agents/skills/req-product/SKILL.md) | `06-prd.md` (`US`) — user journeys, Must/Should/Could/Wont stories, Given/When/Then `AC:` lines |
| [`req-review`](.agents/skills/req-review/SKILL.md) | `07-readiness-review.md` — traceability, conflict, and `UNVERIFIED` audit (`GATE: PASS` or `FAIL`) |
| [`req-confirm`](.agents/skills/req-confirm/SKILL.md) | Plain-language readback before a human runs `scripts/confirm_requirements.py` |

### Technical design (after the requirements gate)
| Skill | Output / focus |
| --- | --- |
| [`design-start`](.agents/skills/design-start/SKILL.md) | Entry point: picks the next design step, sets the line format, holds the design gate |
| [`design-impact`](.agents/skills/design-impact/SKILL.md) | `01-impact.md` (`IM`) — how each requirement fits the existing system, what it affects, side effects, what must stay the same |
| [`design-architecture`](.agents/skills/design-architecture/SKILL.md) | `02-architecture.md` (`DC`) and `03-data-model.md` — HLD, LLD, sequence diagrams, ERD, migration, decisions |
| [`design-deployment`](.agents/skills/design-deployment/SKILL.md) | `04-deployment.md` — environments, environment variables, secrets, pipeline, rollout, rollback, monitoring |
| [`design-test-plan`](.agents/skills/design-test-plan/SKILL.md) | `05-test-plan.md` (`TC`) — unit, integration, e2e, regression, performance, security (OWASP), ISO and compliance cases |
| [`design-delivery-plan`](.agents/skills/design-delivery-plan/SKILL.md) | `06-delivery-plan.md` (`PH`) — implementation details, exit criteria and rollback for each phase |
| [`design-review`](.agents/skills/design-review/SKILL.md) | `07-design-review.md` — review against the confirmed requirements (`DESIGN: PASS` or `FAIL`) |

### Engineering & review (after both gates)
| Skill | What it enforces |
| --- | --- |
| [`dev-code-reuse`](.agents/skills/dev-code-reuse/SKILL.md) | Search existing modules first, single source of truth, cohesive design, requirement traceability |
| [`dev-bugfix`](.agents/skills/dev-bugfix/SKILL.md) | Reproduce with a failing test first, isolate root cause, fix sibling call sites, close spec gaps |
| [`dev-testing`](.agents/skills/dev-testing/SKILL.md) | Map every `AC:`, `RR`, and `SR` to automated tests; use the right kind of test; always run tests after edits and report exact output |
| [`dev-e2e-playwright`](.agents/skills/dev-e2e-playwright/SKILL.md) | Chromium journeys tagged with `TC` and `US` ids, local screenshots and GIFs (gitignored), refusals, accessibility scans, safe sign-in state |
| [`req-pr-review`](.agents/skills/req-pr-review/SKILL.md) | Severity-ordered PR review for secrets, OWASP flaws, harmful actions, terms/law, design and impact, tests, and reuse |

## Policy references, domain packs & guides

| Area | What it covers |
| --- | --- |
| [Policy references](policies/) | Starting points for [country rules](policies/countries.md), [company APIs](policies/company-apis.md), [ISO/compliance standards](policies/standards.md), and [OWASP security](policies/owasp.md), with test ideas for each OWASP item and evidence ideas for each standard |
| [Domain packs](domains/README.md) | Worked [trading example](domains/trading/README.md) plus starters for [payments](domains/payments.md), [health](domains/health.md), [children](domains/children.md), and [decisions about people](domains/decisions-about-people.md) |
| [Guides](docs/) | The Requirements First guide and Product Rules Handbook (PDF) |
| [Scripts & tests](scripts/) | `check_requirements.py`, `confirm_requirements.py`, `check_design.py`, `make_gifs.py`, `sync_skills.py`, and stdlib unit tests in `scripts/tests/` |

## Continuous integration & branch protection

The [requirements workflow](.github/workflows/requirements.yml) runs on pull requests and pushes to `main`:
1. Validates skill frontmatter and `.agents/skills/` ↔ `.claude/skills/` synchronization (`scripts/sync_skills.py --check`).
2. Runs the script unit test suite (`python3 -m unittest discover -s scripts/tests -v`).
3. Checks requirement formatting and traceability (`scripts/check_requirements.py`), and design files if there are any (`scripts/check_design.py`).
4. On pull requests touching `design/` or product paths outside the kit, enforces the full human-confirmed gate (`scripts/check_requirements.py --gate`).
5. On pull requests touching product paths in a project that has a `design/` folder, or deletes it, also enforces the design gate (`scripts/check_design.py --gate`).

In repositories created from this template, enable branch protection on `main` and make the **`check`** status check required before merging.

## Contributing

Contributions are welcome! Whether you are adding a new skill, a domain pack, a policy correction, or improving the scripts:

1. Read [CONTRIBUTING.md](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md).
2. Open an issue or start a discussion using our [issue templates](https://github.com/ekanatha-urivakili/projects-first-agent-skills/issues/new/choose) (new skill, new domain pack, policy correction, or feedback).
3. Edit canonical skills in `.agents/skills/` only, then sync with `python3 scripts/sync_skills.py`.
4. Run all local verification checks before opening a pull request:
   ```sh
   python3 scripts/sync_skills.py --check
   python3 -m unittest discover -s scripts/tests -v
   python3 scripts/check_requirements.py
   python3 scripts/check_design.py
   git diff --check
   ```

## Security & disclaimer

- **Security vulnerabilities:** Report privately via [SECURITY.md](SECURITY.md). Never include credentials, tokens, or real personal data in issues, PRs, or commits.
- **Disclaimer:** Read [DISCLAIMER.md](DISCLAIMER.md). Policy and domain files are starting points for study and planning, not legal, financial, or audit advice.
- **Release history:** See [CHANGELOG.md](CHANGELOG.md).

## License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

```text
MIT License — Copyright (c) 2026 Ekanatha Reddy Urivakili
Free to use, copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software,
subject to including the copyright notice and permission notice in all copies.
```
