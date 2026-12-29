# Alpaca order confirmation: design and API

> Example page, not published. **Edit the file in Git, not this page.**
>
> | | |
> |---|---|
> | Space and parent | `TRADE` / Order services |
> | Jira | TAE-204 |
> | From Git | `design/02-architecture.md`, `delivery/stories/TAE-204.md` at commit `<commit when published>` |
> | Date | 2026-12-29 |
> | Owner | Orders team |

## What it does
A trader connects an Alpaca paper account, prepares a limit order from a general signal, and confirms it. Each prepared order is sent at most once. Live trading is off.

## Confirming an order
![Confirming an order](../diagrams/order-confirmation.drawio.png)

## Order status
| Status | What it means | Can the trader confirm again? |
|---|---|---|
| STAGED | Prepared, not sent | Yes, for 15 minutes |
| SUBMITTING | Being sent | No |
| UNKNOWN | Sent, but Alpaca didn't answer. We are checking | No |
| ACCEPTED | Alpaca has it | No |
| REJECTED | Alpaca refused it | No, prepare a new order |
| EXPIRED | Not confirmed in time | No, prepare a new order |

## API
| Endpoint | Purpose |
|---|---|
| `GET /api/v1/alpaca/connect` and `/callback` | Connect an account |
| `GET /api/v1/signals` | Same signals for everyone |
| `POST /api/v1/orders` | Prepare an order |
| `GET /api/v1/orders/{id}` | Read its status |
| `POST /api/v1/orders/{id}/confirm` | Confirm it |

Bodies and errors are in the API table of the story file.
