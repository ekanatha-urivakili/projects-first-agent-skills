# Resilience

## Drills
No drill has been run, because nothing was built. The release gate refuses `strict` releases until each one has passed.

| Drill | Requirement | Target | Last run | Result | Repeat every (days) | Evidence |
|---|---|---|---|---|---|---|
| restore | NF-4 | at most 5 minutes of data lost, back within 1 hour | pending | pending | 90 | pending |
| failover | NF-1 | a lost zone is noticed and replaced within 5 minutes | pending | pending | 180 | pending |
| load | NF-1 | TC-11 numbers with 200 active customers in a region | pending | pending | 180 | pending |

## When a dependency fails
| Dependency | Customers see | What the service does |
|---|---|---|
| Alpaca doesn't answer an order | "Checking with the broker" | UNKNOWN, looked up, never sent again |
| Interactive Brokers answers 429 | last snapshot, marked stale | no call from our address for 10 minutes |
| AI provider | the filing list and "No summary available" | one retry, then stop for 5 minutes |
| Key service | portfolio from the last snapshot; no orders | no broker calls, because credentials can't be opened |
| One region | that region's status page | no move to the other region: CR-2 |
