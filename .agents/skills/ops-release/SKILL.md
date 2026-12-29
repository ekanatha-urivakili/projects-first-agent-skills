---
name: ops-release
description: Optional. Plan a release after merge - test environment, staging plan and validation, then production plan with stakeholder, operations and customer success acceptance. Use for release planning, deployment instructions, known issues or go-live.
---
# Release planning: test, staging, production
Output: `delivery/releases/<name>-staging.md` and `<name>-production.md`, from [staging-template.md](staging-template.md) and [production-template.md](production-template.md). Publish them with `design-confluence` if the team uses it. This skill plans and records. A person merges, deploys and accepts.

## 1. After merge: test environment
1. Start only when `req-pr-review` has no open Major, High or Medium finding, CI passes, `scripts/check_evidence.py` passes for the phase, and a person has merged.
2. The pipeline builds once and deploys that build to test. Record the build id, smoke tests and result. Every later environment uses the same build.

## 2. Staging
1. Collect the tickets from the merged pull requests, not from memory. Ask about a ticket with no pull request, or the reverse.
2. Fill the plan from `design/04-deployment.md`, `05-test-plan.md` and `06-delivery-plan.md`. Secrets show `stored in <place>`, never the value. Contacts are roles with a link to the rota, never personal numbers or addresses.
3. Run `python3 scripts/check_delivery.py --release <name> --to staging`. Then a person approves the deployment, and support is told before it starts.
4. Validate in staging:

   | Who | Checks |
   |---|---|
   | QA | Acceptance criteria, regression tests, edge cases |
   | Performance | The NF targets under the planned load, compared with the baseline |
   | Security | SR tests, OWASP items that apply, scan results, secrets and access |
   | Support | Runbook, alerts and escalation path work; known issues are clear |

5. Record every result, including failures. A fix makes a new build: record it, deploy it, and repeat the affected checks and the regression tests. Earlier sign-offs don't carry over to the new build.

## 3. Known issues and technical debt
1. Each issue has a Jira key, severity (`agent-self-review`), workaround, owner, and who recorded it: normally the delivery manager or scrum master. No ticket yet? Draft it and ask them to create or approve it.
2. Fix every Major before release. High and Medium need the stakeholder's acceptance, written in their approval.
3. Technical debt gets its own ticket with the cost of leaving it and a review date. Show the list at planning.

## 4. Production
1. Same build and only tickets proven in staging.
2. Fill the plan: rollout stages with stop numbers, rollback, monitoring, customer message, support handover.
3. The stakeholder, operations, customer success, support and delivery manager each accept or refuse. Copy a decision only from their own approval in Jira, Confluence or the pull request, with the link. Never fill one in for them. `not needed` requires a reason from the delivery manager.
4. Run `python3 scripts/check_delivery.py --release <name> --to production`. It checks that approvals are recorded, not that they are genuine: a person opens the links and gives the final go.
5. Afterwards, record the result, watch the agreed time, and move unfinished work to Jira. If a stop number is reached, use the rollback and tell the escalation contacts.

Don't change ticket status, send messages or publish pages without approval (`policies/atlassian.md`).
