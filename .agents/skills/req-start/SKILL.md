---
name: req-start
description: Start here for any new product, app, service or feature that needs requirements. Picks the next step, loads the right domain pack, and holds the gate before architecture.
---
# Requirements workflow

Do not propose architecture, pick technology, design schemas or write product code until
`python3 scripts/check_requirements.py --gate` passes. If asked earlier, say what is missing and offer the next step.

First, ask what the product is, which field it is in, and which governance profile fits (`lite`, `standard`, or `strict`; default `strict`). If `domains/` has a pack for that field, read it before step 1.
If not, and the field is regulated or handles money, health, children or safety, use req-domain-pack to make one.

If the work comes from a Jira ticket, run the optional `req-jira-story` first: it lists what the ticket leaves out and feeds the steps below.

## Context discipline
Read only the `SKILL.md` and specific `policies/` or `domains/` file needed for the active step. Do not preload unused skills, policy references, or unrelated domain packs into context.

## Governance profiles
| Profile | Best for | Required requirement files (+ `open-questions.md`) | Required IDs |
|---|---|---|---|
| `lite` | MVP, prototype, internal tool | `01-discovery`, `05-risk`, `06-prd`, `07-readiness-review` (`BR` goals live in `01-discovery.md`) | `BR`, `RR`, `US` (+ `SR` when security applies) |
| `standard` | Production SaaS | `01-discovery`, `03-brd`, `04-compliance`, `05-risk`, `05-nfr`, `06-prd`, `07-readiness-review` | `BR`, `CR`, `RR`, `NF`, `US` |
| `strict` | Regulated / enterprise (default) | All 10 files (`01-discovery` through `07-readiness-review`) | `BR`, `CR`, `IR`, `LR`, `RR`, `NF`, `US` |

The human locks the chosen profile in `requirements/confirmation.json` via `confirm_requirements.py --profile <name>`. An agent cannot downgrade a confirmed profile.

| Step | Skill | Writes in requirements/ |
|---|---|---|
| 0 | req-clarify | open-questions.md |
| 1 | req-discovery | 01-discovery.md |
| 2 | req-market-research | 02-market.md |
| 3 | req-business | 03-brd.md |
| 4 | req-compliance, req-standards, req-integrations | 04-compliance.md, 04-integrations.md |
| 5 | req-logic-and-ai, req-risk, req-security, req-quality | 05-logic.md, 05-risk.md, 05-nfr.md |
| 6 | req-product | 06-prd.md |
| 7 | req-review | 07-readiness-review.md |
| 8 | req-confirm | a person writes confirmation.json with the script |

Always active across every step: `agent-grounding` (no hallucinations or assumptions), `agent-guardrails` (HITL checkpoints and prompt-injection defense), and `agent-self-review` (review your own work and fix every Major, High and Medium issue).
After `--gate` passes, use `design-start` for impact, architecture, deployment, tests and phases. Then build with `dev-code-reuse`, `dev-bugfix`, `dev-testing`, `dev-e2e-playwright`, and `req-pr-review`.

Read the files that exist, then run the first step required by the chosen profile that is missing or has a blocking question.
Step 4 can send you back: a law or API term can remove a feature. Update the earlier file when it does.
Match the depth to the product. For a small internal tool use the `lite` profile, or keep a file short and say why.

## Rules for every file
- Requirement line: `- [ID] Must|Should|Could|Wont: statement (source: ..., trace: ID)`. A long line may continue on indented lines.
- ID prefixes: BR business, CR compliance, IR integration, LR logic and AI, RR risk, SR security, NF quality, US user story.
- A user story has indented `AC:` lines (Given / When / Then).
- `trace:` names the requirement it serves. BR lines have no trace.
- One testable statement per line, with a number where one applies.
- `design/` uses its own IDs (IM, DC, TC, PH). Keep them out of these files.
- External facts carry a link and the date checked, or `UNVERIFIED`.

Run `python3 scripts/check_requirements.py` after each step.
