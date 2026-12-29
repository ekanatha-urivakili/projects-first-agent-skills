# Multi-broker analysis: architecture and release

> Example page, not published. **Edit the file in Git, not this page.**
>
> | | |
> |---|---|
> | Space and parent | `INVEST` / Architecture |
> | Jira | FIN-301 |
> | From Git | `design/02-architecture.md`, `design/03-data-model.md`, `delivery/releases/` at commit `<commit when published>` |
> | Date | 2026-12-29 |
> | Owner | Gateway team |

## What is on at launch
| Broker | See holdings | Orders | Waiting for |
|---|---|---|---|
| Alpaca, paper | yes | yes, each one confirmed | |
| Alpaca, live | no | no | Alpaca's approval, and counsel for each country |
| Interactive Brokers | no | no | its Compliance approval in each region and an agreement, and counsel |
| Trading 212 | no | never | a written agreement that allows a commercial product, and counsel |

## Components
![Architecture](../diagrams/architecture.drawio.png)

## Data
![Data model](../diagrams/data-model.drawio.png)

UK and EU customers' personal data stays in the EU region. That is our product rule.

## Release 2027.02
| Stage | State |
|---|---|
| Staging plan | Complete, waiting for a person to approve |
| Test and staging results | Pending |
| Drills | Pending |
| Approvals | Pending: 5 for staging, 5 for production |

Comments here are proposals. Approve in the ticket or the pull request, so the release file can link to it.
