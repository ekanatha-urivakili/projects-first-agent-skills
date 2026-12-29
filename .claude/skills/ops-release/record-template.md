# Release <fill: name>

Build: <fill: image digest or commit>

For a team without Jira. Every profile needs the sections above the line. `standard` and `strict` need all of them.

## Test evidence
One row for each phase in this release, from `scripts/check_evidence.py` on this build.

| Phase | Result | Evidence |
|---|---|---|
| <fill: PH-1> | <fill: passed or failed> | <fill: link to the test run> |

## Rollback
Trigger: <fill: the number or event that means roll back now>
Steps: <fill: exact steps, time needed, and what can't be undone>
Decided by: <fill: role>
Rehearsed on: <fill: YYYY-MM-DD, in staging>

## Sign-offs
Copy the decision only from the approval the person gave, and link to it.

| Role | Name | Decision | Date | Evidence |
|---|---|---|---|---|
| Release approver |  | pending |  |  |

---

## Changes
| Change | Requirement | Pull request |
|---|---|---|
| <fill: what changes for the user> | <fill: US-1> | <fill: link> |

## Rollout
| Stage | Who gets it | Continue when | Stop when |
|---|---|---|---|
| 1 | <fill: 5% of users> | <fill: error rate under 1% for 1 hour> | <fill: error rate over 2%> |

## Monitoring
<fill: dashboards and alerts, who watches, for how long>
