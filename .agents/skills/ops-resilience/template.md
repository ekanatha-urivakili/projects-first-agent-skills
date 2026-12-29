# Resilience

## Drills
A drill that doesn't apply has a line `N/A failover: reason` instead of a row.

| Drill | Requirement | Target | Last run | Result | Repeat every (days) | Evidence |
|---|---|---|---|---|---|---|
| restore | <fill: NF-1> | <fill: data loss under 1 hour, back within 4 hours> | <fill: YYYY-MM-DD> | <fill: passed or failed> | <fill: 90> | <fill: link> |
| failover | <fill: NF-1> | <fill: back within 5 minutes> | <fill: YYYY-MM-DD> | <fill: passed or failed> | <fill: 180> | <fill: link> |
| load | <fill: NF-1> | <fill: p95 under 300 ms at the expected peak> | <fill: YYYY-MM-DD> | <fill: passed or failed> | <fill: 180> | <fill: link> |

## When a dependency fails
<fill: each supplier or service, what users see, limit, retry and fallback>
