# 02 Architecture: Alpaca order confirmation

## Components
```mermaid
flowchart LR
    UI["DC-1 Web app<br/>signals and confirmation"] -->|"session token"| API["DC-2 Order service"]
    UI --> Auth["DC-3 Alpaca connection"]
    API --> DB[("DC-4 PostgreSQL<br/>orders and audit")]
    API --> Auth
    Auth --> KMS["Key service<br/>encrypts tokens"]
    API -->|"HTTPS, once per order"| Alpaca["Alpaca Trading API<br/>paper"]
    Job["DC-5 Lookup job"] --> DB
    Job -->|"look up by client_order_id"| Alpaca
```

- [DC-1] New: Confirmation dialog with symbol, quantity, limit price, total, account and the general-information notice (`web/src/components/OrderConfirmDialog.tsx`) (trace: US-2, US-3, CR-1, NF-2)
- [DC-2] New: Order service: prepare, read and confirm, with owner check, cap, stop switch and the order states below (`services/orders/`) (trace: US-2, US-3, RR-1, RR-3, RR-4, SR-1, NF-1)
- [DC-3] Changed: Alpaca Connect start and callback, encrypted token store, live-trading check (`services/auth/alpaca.ts`) (trace: US-1, CR-2, SR-2)
- [DC-4] New: `orders` and `order_audit` tables; the service role may insert into the audit table but not update or delete (`services/orders/migrations/`) (trace: US-2, RR-2, RR-3)
- [DC-5] New: Job that looks up orders left in SUBMITTING or UNKNOWN (`services/jobs/order_lookup.ts`) (trace: US-3, RR-3)

## Confirming an order
![Confirming an order, with the path for no answer](../docs/diagrams/order-confirmation.drawio.png)

The picture opens in [draw.io](https://app.diagrams.net) for editing: its source is stored inside the PNG.

```mermaid
sequenceDiagram
    actor T as Trader
    participant API as Order service (DC-2)
    participant DB as PostgreSQL (DC-4)
    participant A as Alpaca
    participant J as Lookup job (DC-5)

    T->>API: POST /api/v1/orders/{id}/confirm
    API->>API: Owner, cap, live and stop-switch checks
    API->>DB: STAGED to SUBMITTING, and audit row, in one transaction
    alt Row was no longer STAGED
        DB-->>API: 0 rows changed
        API-->>T: Current status, nothing sent
    else This request changed it
        API->>A: POST /v2/orders, client_order_id = order id
        alt Alpaca answers
            A-->>API: Order accepted or refused
            API->>DB: ACCEPTED or REJECTED, and audit row
            API-->>T: 200 with status
        else No answer in 5 seconds
            API->>DB: UNKNOWN, and audit row
            API-->>T: 202, checking with Alpaca
            J->>A: Look up by client_order_id
            J->>DB: ACCEPTED or REJECTED, or alert support after 15 minutes
        end
    end
```

## Order states
| From | To | When |
|---|---|---|
| STAGED | SUBMITTING | The trader confirms. `UPDATE ... WHERE status = 'STAGED'` lets only one request win |
| STAGED | EXPIRED | 15 minutes after it was prepared, so an old price can't be confirmed |
| SUBMITTING | ACCEPTED, REJECTED | Alpaca answers |
| SUBMITTING | UNKNOWN | No answer in 5 seconds, or the job finds a row older than 1 minute, for example after a crash |
| UNKNOWN | ACCEPTED, REJECTED | The lookup finds the order, or a person settles it |

Nothing goes back to STAGED. That is what stops a second order.

## Decisions
| Decision | Why | What would change it |
|---|---|---|
| The database row decides who may send, not an `Idempotency-Key` header | It holds for two tabs, a retry and a crash. A key made by the browser would differ between tabs | None known |
| `client_order_id` is our order id | Lets us look up an order with no answer. Alpaca allows up to 128 characters ([reference](https://docs.alpaca.markets/us/reference/postorder), 2026-12-29) | |
| We don't rely on Alpaca refusing a repeated `client_order_id` | Its page calls the id unique but doesn't say what a repeat does | A documented guarantee |
| 404 for another tenant's order | 403 would confirm that the order exists | |
