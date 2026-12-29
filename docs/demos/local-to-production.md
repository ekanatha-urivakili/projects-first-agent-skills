# From a Jira ticket to production

One ticket, followed all the way: TAE-204 in the [`standard`](standard/) demo. The product is invented and nothing was built, so every test result, approval and sign-off in the demo files says "pending". The commands and gate messages are real.

| Step | Who | What you get |
|---|---|---|
| [1. Ticket](#1-turn-the-ticket-into-a-ready-story) | Agent asks, product answers | A READY story |
| [2. Requirements and design](#2-agree-the-requirements-and-the-design) | Agent writes, a person confirms | Two confirmations, merged before any code |
| [3. Confluence](#3-share-the-design-in-confluence) | Agent drafts, a person approves | A page the team can read |
| [4. Local](#4-build-one-phase-locally) | Agent and developer | Code, tests and a phase check |
| [5. Test](#5-merge-and-deploy-to-test) | A person merges, the pipeline deploys | One signed image |
| [6. Staging](#6-staging) | A person approves, the pipeline deploys | Measured results and five sign-offs |
| [7. Production](#7-production) | A person decides, the pipeline deploys | A staged rollout |
| [8. After release](#8-after-the-release) | The team on call | A watched release, and lessons turned into requirements |

## 1. Turn the ticket into a READY story
The ticket says: "Let traders connect Alpaca and buy straight from a signal. AC: order goes through."

That leaves the important parts open. `req-jira-story` reads it and asks what it can't answer, for example:

| Gap | Question | Answer |
|---|---|---|
| Who decides? | May the service send an order without the trader confirming it? | No |
| Failure | What happens when Alpaca doesn't answer after we send an order? | Never send it again. Look it up |
| Law | Does this need a registration in the US? | Counsel answers before live trading. This release is paper only |

The answers go to [open-questions.md](standard/requirements/open-questions.md), and the story file records each endpoint, error, role and test: [TAE-204.md](standard/delivery/stories/TAE-204.md).

```sh
python3 scripts/check_delivery.py --story TAE-204
```

**Needs a person's yes:** each comment, edit, subtask or status change in Jira. The story file lists them as "not approved" until someone says yes.

## 2. Agree the requirements and the design
The agent writes [requirements/](standard/requirements/) and, after the first confirmation, [design/](standard/design/). A person reads each set and confirms it in their own terminal:

```sh
python3 scripts/confirm_requirements.py --profile standard
python3 scripts/confirm_design.py
```

An agent can't do this step. Merge the confirmations in their own pull request, before the code: CI refuses both together.

## 3. Share the design in Confluence
`design-confluence` drafts a page from the Git files: [order-confirmation.md](standard/docs/confluence/order-confirmation.md). It shows the ticket, the owner and the commit it came from, and says to edit the file in Git.

**Needs a person's yes:** publishing or updating the page. Attach the `.drawio.png` to the page; it opens in draw.io for editing.

## 4. Build one phase locally
[06-delivery-plan.md](standard/design/06-delivery-plan.md) has two phases. Start with PH-1, connecting a paper account. PH-2, sending orders, waits until PH-1 is shown to a person.

1. Use your own Alpaca paper app and invented data. Keep the secret in your keychain, never in a file you commit.
2. Write the tests of the phase first, with their ids in the test names (TC-1 to TC-4). They run against a stub of Alpaca.
3. Run your test suite so that it writes a JUnit report, then check it against the plan:

```sh
python3 scripts/check_evidence.py --phase PH-1 --report test-results.xml
```

It fails if a planned test failed, was skipped or never ran.

## 5. Merge and deploy to test
1. `req-pr-review` reviews the pull request. A person approves and merges it.
2. The pipeline builds the image once, scans it, signs it and deploys it to test. Every later environment gets this same image.
3. Record its digest as `Build:` in both release plans.

After both phases, check every planned test:

```sh
python3 scripts/check_evidence.py --all --report test-results.xml
```

What each environment may hold, and who can change it: [environments.md](standard/ops/environments.md). Agents can read staging and have no access to production.

## 6. Staging
The plan lists the settings, steps, rollback and tests: [2027.01-staging.md](standard/delivery/releases/2027.01-staging.md).

```sh
python3 scripts/check_delivery.py --release 2027.01 --to staging
```

1. When it passes, tell support, then a person approves the deployment.
2. Run the regression and edge cases. The ones that matter most: Alpaca accepts an order but the answer is lost (TC-6), the stop switch during confirmations (TC-7), and another tenant's order (TC-8).
3. Rehearse the rollback and write down the date.
4. QA, performance, security, support and the delivery manager each record their own decision, with a link to the evidence.

## 7. Production
```sh
python3 scripts/check_release.py --gate --release 2027.01
```

For this demo the gate refuses, as it should. Among its messages:

```text
design not agreed by a person (scripts/confirm_design.py)
2027.01-staging.md 'Edge cases' TC-6 answer lost after Alpaca accepted must be passed, or failed with a Jira key listed under Known issues
2027.01-staging.md sign-off Security is 'pending', not accepted
2027.01-production.md sign-off Stakeholder is 'pending', not accepted
```

When it passes, the delivery manager opens the links behind the sign-offs, because a script can't tell whether an approval is genuine. Then they approve the pipeline. The rollout in [2027.01-production.md](standard/delivery/releases/2027.01-production.md):

| Stage | Who gets it | Stop when |
|---|---|---|
| 1 | Staff, 1 day | Any order sent twice, or any tenant sees another's order |
| 2 | 10% of customers, 2 days | Errors over 1% for 5 minutes, or a stage 1 reason |
| 3 | Everyone | Same as stage 2 |

**To roll back:** set `ORDER_CONFIRM_ENABLED=false`, then deploy the previous image. Keep the lookup job running until no order is UNKNOWN, because those orders may already be at Alpaca.

## 8. After the release
1. The orders team watches for 5 days. An order that stays UNKNOWN for 15 minutes pages them.
2. In an incident, a person leads and an agent may only read, suggest and record.
3. Each cause becomes a new requirement and goes back to step 1.
4. See what is proven at any time:

```sh
python3 scripts/report_status.py
```

## What changes with the other profiles
| | [`lite`](lite/) | [`strict`](strict/) |
|---|---|---|
| Release record | One file, [1.0.0.md](lite/ops/releases/1.0.0.md). No Jira plans needed | Staging and production plans, [2027.02](strict/delivery/releases/2027.02-production.md) |
| Environments | The owner's computer only | EU and US regions, one after the other |
| Extra gate files | None | Infrastructure, reliability targets, incident plan, and restore, failover and load drills in [ops/](strict/ops/) |
