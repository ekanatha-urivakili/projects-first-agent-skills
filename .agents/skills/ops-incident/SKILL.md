---
name: ops-incident
description: Prepare for incidents and learn from them - severity levels, roles, communications, and a blameless review that turns causes into requirements. Use when setting up incident response, during an outage, or for a postmortem.
---
# Incidents
Output: `ops/incident-plan.md` from [plan-template.md](plan-template.md), and `ops/incidents/<YYYY-MM-DD>-<name>.md` from [review-template.md](review-template.md).

## Before
Agree severity levels, roles and who approves messages. Check notification duties for personal data and regulated services in the `CR` requirements (`req-compliance`). Practise once.

## During
1. A person leads. The agent reads, summarises and suggests; it doesn't change production, send messages or declare the incident over.
2. **Stop the harm first**: roll back or use the stop switch before looking for the cause.
3. Record times and facts as they happen. Mark a guess as a guess (`agent-grounding`).
4. Keep logs and evidence. If it may be an attack or a data leak, bring in security and legal before cleaning up.
5. Keep secrets and personal data out of the record.

## After
1. Write the review within a few days. Name roles and systems, not people: ask what made the mistake possible, not who made it.
2. Look for several causes, including why tests and alerts missed it.
3. Each action names the `RR`, `SR` or `NF` requirement it adds or changes, an owner and a date. A changed requirement goes back through review and a person's confirmation. Fix the code with `dev-bugfix`, starting with a failing test.
4. Update the runbook, alert or drill that should have helped.
5. Check with `python3 scripts/check_release.py`.
