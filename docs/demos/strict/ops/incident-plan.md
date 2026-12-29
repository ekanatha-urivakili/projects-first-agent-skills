# Incident plan

## Severity levels
| Level | Meaning | Respond within | Who is told |
|---|---|---|---|
| 1 | an order sent twice, personal data seen by the wrong person, a broken log chain, or a region down | 15 minutes | head of engineering, chief compliance officer, data protection lead, support |
| 2 | orders or one broker unavailable, or a broker has blocked our address | 30 minutes | gateway team lead, support |
| 3 | summaries unavailable, or a problem with a workaround | 1 working day | owning team |

## Roles
| Role | Does | Filled by |
|---|---|---|
| Incident lead | Decides, and hands out work | https://example.com/rota/incident-lead |
| Communications | Tells customers, support and stakeholders | https://example.com/rota/communications |
| Scribe | Records times, facts and decisions | https://example.com/rota/scribe |

An agent may read logs, suggest and record. A person makes every change in production.

## First steps by cause
| Cause | First step |
|---|---|
| An order sent twice | `ORDERS_ENABLED=false`, then list the affected orders at the broker |
| Interactive Brokers blocked our address | nothing calls it for 10 minutes; tell support that its data is stale |
| Wrong text in a summary | `AI_SUMMARY_ENABLED=false` |

## Communications
Status page within 30 minutes for level 1, then every hour. The incident lead approves each message. If personal data is involved, call the data protection lead at once: they decide with counsel whom to notify and by when, for each country.
