# Projects First Agent Skills

<img src="docs/logo.png" alt="Projects First logo, a checklist with a check mark" width="96" height="96">

Define what to build, what constraints apply, and who approved the requirements before your AI coding agent starts designing or writing product code.

[![Requirements checks](https://github.com/ekanatha-urivakili/projects-first-agent-skills/actions/workflows/requirements.yml/badge.svg)](https://github.com/ekanatha-urivakili/projects-first-agent-skills/actions/workflows/requirements.yml)
[![Latest release](https://img.shields.io/github/v/release/ekanatha-urivakili/projects-first-agent-skills)](https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/latest)
[![MIT license](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## Quick start

You need Python 3 and an AI coding tool that can read the project files. The included checks use the Python standard library.

1. Choose **Use this template** on GitHub to start a project, or download the source from the [latest release](https://github.com/ekanatha-urivakili/projects-first-agent-skills/releases/latest). For an existing project, merge the kit files, including the hidden directories and any instructions or workflows you already have.
2. Open the project in your AI tool and say **Use the req-start skill to help me define requirements.**
3. Answer the blocking questions in `requirements/open-questions.md`. Work through scope, business rules, compliance, integrations, risk, and testable user stories with the agent.
4. Once the review says `GATE: PASS`, review the requirements yourself. If they are ready, run these commands in your terminal:

   ```sh
   python3 scripts/confirm_requirements.py
   python3 scripts/check_requirements.py --gate
   ```

The starter deliberately fails the full gate until the requirements are complete, the review passes, and a person confirms the current files. If a confirmed file changes, review and confirm it again.

Claude Code's project settings deny writes to the confirmation file through its built-in file tools and deny matching shell commands. For enforced human-only approval, use filesystem permissions that keep the confirmation file outside the agent's write access while allowing the human reviewer to update it. See [Claude Code permission rules](https://code.claude.com/docs/en/permissions).

## Use it with your coding tool

| Tool | Instructions and skills | Example |
| --- | --- | --- |
| Claude Code | [CLAUDE.md](CLAUDE.md) and [`.claude/skills/`](.claude/skills/) | `/req-start` |
| Codex | [AGENTS.md](AGENTS.md) and [`.agents/skills/`](.agents/skills/) | `$req-start` |
| Cursor | [AGENTS.md](AGENTS.md), [`.cursor/rules/`](.cursor/rules/), and [`.agents/skills/`](.agents/skills/) | Ask for `req-start` |
| GitHub Copilot | [Copilot instructions](.github/copilot-instructions.md), [skills](.agents/skills/), and [reusable prompts](.github/prompts/) | Ask for `req-start` |

## Explore the kit

| Area | What it covers |
| --- | --- |
| [Skills](.agents/skills/) | 22 skills for requirements (discovery, compliance, standards, OWASP security, review, confirmation), agent guardrails & grounding (HITL, anti-hallucination), and engineering (code reuse, bug fixing, always-run-tests, PR review) |
| [Agent instructions](AGENTS.md) | The requirements gate, guardrails, grounding, testing discipline, and human approval workflow |
| [Policy references](policies/) | Starting points for country rules, company APIs, ISO/compliance standards, and OWASP security |
| [Domain packs](domains/README.md) | A worked trading example and starters for payments, health, children, and decisions about people |
| [Guides](docs/) | The Requirements First guide and Product Rules Handbook |

## Continuous integration

The [requirements workflow](.github/workflows/requirements.yml) checks skill synchronization and requirement formatting on pull requests and pushes to `main`. Pull requests that touch product paths must also pass the full gate. In repositories created from the kit, make the **check** status check required on your default branch to enforce it before merging.

## Contribute

Read [Contributing](CONTRIBUTING.md) and the [Code of Conduct](CODE_OF_CONDUCT.md) before opening a pull request. Use the [issue templates](https://github.com/ekanatha-urivakili/projects-first-agent-skills/issues/new/choose) for feedback, policy corrections, or domain pack proposals. See the [Security Policy](SECURITY.md) for private vulnerability reporting and the [Changelog](CHANGELOG.md) for release history.

The kit is available under the [MIT license](LICENSE). Read the [disclaimer](DISCLAIMER.md) before relying on its policy or domain references.
