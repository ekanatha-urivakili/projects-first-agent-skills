# 02 Architecture — Alpaca US Trading Analysis Engine (`standard`)

## Editable Draw.io Sequence Diagram
> Open directly in [draw.io / diagrams.net](https://app.diagrams.net) or VS Code Draw.io extension to edit lifelines and messages — full `<mxfile>` XML is embedded inside the PNG.

![Standard Profile — Alpaca US Human-Confirmed Order Staging Sequence](../../diagrams/standard-alpaca-sequence.drawio.png)

## High-level architecture (Mermaid flowchart)

```mermaid
flowchart LR
    UI["DC-1: Trader Web UI<br/>(WCAG 2.1 AA confirmation dialog)"] -->|"JWT + Idempotency-Key"| GW["DC-2: Order Staging API<br/>(BOLA + Notional Cap + Idempotency)"]
    GW --> OAuth["DC-3: Alpaca OAuth Vault<br/>(PKCE + KMS-encrypted tokens)"]
    GW --> Audit["DC-4: Immutable Audit & Signal Store<br/>(PostgreSQL + correlation IDs)"]
    OAuth -->|"HTTPS OAuth2<br/>(Paper / Approved Live)"| Alpaca["Alpaca Connect & Trading API"]
```

## Confirmation sequence (Mermaid sequenceDiagram)

```mermaid
sequenceDiagram
    actor Trader
    participant UI as Trader Web UI (DC-1)
    participant API as Order Staging API (DC-2)
    participant Vault as Alpaca OAuth Vault (DC-3)
    participant Audit as Audit Store (DC-4)
    participant Alpaca as Alpaca Trading API

    Trader->>UI: Review general signal & disclaimer, click Confirm
    UI->>API: POST /api/v1/orders/{id}/confirm (JWT, Idempotency-Key)
    API->>API: Verify JWT tenant ownership (SR-1) & notional <= cap (RR-1)
    API->>Audit: Check Idempotency-Key; return cached order if replay
    API->>Vault: Fetch KMS-decrypted Alpaca token (check ALPACA_LIVE_APPROVED)
    API->>Alpaca: POST /v2/orders (limit order + client_order_id)
    Alpaca-->>API: 200 OK (broker_order_id)
    API->>Audit: Write immutable confirmed order audit row (RR-2)
    API-->>UI: 200 OK (confirmed order summary)
```

## Components
- [DC-1] New: Accessible React/TypeScript order-staging confirmation dialog displaying general-research disclaimer, limit price, and notional value (`web/src/components/OrderConfirmDialog.tsx`) (trace: US-2, CR-1, NF-2)
- [DC-2] Changed: Order staging & confirmation API enforcing JWT tenant BOLA checks, per-order notional cap, `Idempotency-Key` deduplication, and p95 latency metrics (`services/orders/confirm.ts`) (trace: US-2, RR-1, SR-1, NF-1, IM-2)
- [DC-3] Changed: Alpaca Connect OAuth 2.0 + PKCE callback handler, KMS token vault, and `ALPACA_LIVE_APPROVED` feature gate (`services/auth/alpaca_oauth.ts`) (trace: US-1, CR-2, SR-2, IM-1)
- [DC-4] New: Append-only PostgreSQL audit writer recording confirmed and rejected order attempts with correlation IDs (`services/audit/order_audit.ts`) (trace: RR-2, NF-1, CR-1)
