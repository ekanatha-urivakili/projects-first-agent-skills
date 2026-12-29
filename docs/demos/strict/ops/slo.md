# Reliability targets

## Targets
| Target | Requirement | Objective | Window | Alert | Owner | Runbook |
|---|---|---|---|---|---|---|
| portfolio and order requests succeed | NF-1 | 99.9% | 30 days | 2% of the month's allowance used in 1 hour | gateway team | https://example.com/runbooks/availability |
| portfolio views within 350 ms | NF-1 | 95% | 30 days | under 95% for 30 minutes | gateway team | https://example.com/runbooks/latency |
| average cost of a summary at most 0.005 USD | NF-3 | 100% of days | 30 days | 80% of the daily limit before 18:00 | research team | https://example.com/runbooks/ai-cost |
| newest usable backup under 5 minutes old | NF-4 | 100% | 30 days | older than 5 minutes | platform team | https://example.com/runbooks/backup |

Two events page at once, whatever the numbers say: an order sent twice, or a broken log chain.

## Error budget
99.9% allows about 43 minutes of failure in 30 days. The gateway team lead checks it every Monday. When it is used up, only fixes are released until it recovers. The VP product may make an exception, in writing.

## On-call
Rota: https://example.com/rota/gateway. Answer within 15 minutes. The person leaving hands over open alerts and UNKNOWN orders in the on-call channel.
