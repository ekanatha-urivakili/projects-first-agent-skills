# 03 Data Model — Multi-Broker EU/UK/US Trading Analysis Engine (`strict`)

## Editable Draw.io Entity-Relationship Diagram
> Open directly in [draw.io / diagrams.net](https://app.diagrams.net) or VS Code Draw.io extension to edit entities, keys, and regional boundaries — full `<mxfile>` XML is embedded inside the PNG.

![Strict Profile — Multi-Broker EU/UK/US Data Model ERD](../../diagrams/strict-multibroker-erd.drawio.png)

## Entity-relationship diagram (Mermaid erDiagram)

```mermaid
erDiagram
    TENANT ||--o{ BROKER_CONNECTION : owns
    TENANT ||--o{ STAGED_ORDER : creates
    TENANT ||--o{ AUDIT_LOG : records
    TENANT ||--o{ AI_BRIEF_PROVENANCE : requests
    BROKER_CONNECTION ||--o{ PORTFOLIO_SNAPSHOT : syncs
    BROKER_CONNECTION ||--o{ STAGED_ORDER : targets

    TENANT {
        uuid tenant_id PK
        string data_region "EU_WEST or US_EAST"
        string jurisdiction "UK_FCA | EU_ESMA | US_SEC"
        decimal max_order_notional
        boolean pii_erased
    }
    BROKER_CONNECTION {
        uuid connection_id PK
        uuid tenant_id FK
        string broker_code "TRADING212 | IBKR | ALPACA"
        string capability_mode "READ_ONLY | HUMAN_CONFIRMED_ONLY"
        bytea kms_encrypted_token
        boolean live_approved
    }
    PORTFOLIO_SNAPSHOT {
        uuid snapshot_id PK
        uuid connection_id FK
        boolean data_delayed
        timestamp captured_at
        decimal total_var_95
    }
    STAGED_ORDER {
        uuid order_id PK
        uuid tenant_id FK
        uuid connection_id FK
        string idempotency_key UK
        string symbol
        decimal limit_price
        decimal quantity
        string status "STAGED | CONFIRMED | REJECTED"
        string broker_order_id
        timestamp confirmed_at
    }
    AUDIT_LOG {
        uuid event_id PK
        uuid tenant_id FK
        string event_type
        string prev_hash
        string entry_hash
        timestamp created_at
    }
    AI_BRIEF_PROVENANCE {
        uuid brief_id PK
        uuid tenant_id FK
        string ticker
        string public_filing_ids
        boolean policy_filter_passed
        decimal inference_cost_usd
        timestamp created_at
    }
```

## Privacy & retention notes
- EU/UK tenants live strictly in the `EU_WEST` PostgreSQL cluster (`CR-2`).
- Right-to-erasure scrubs direct PII fields on `TENANT` (`pii_erased = true`) while retaining pseudonymous `AUDIT_LOG` hash chains required for financial record-keeping (`CR-2`, `RR-2`).
- `BROKER_CONNECTION.kms_encrypted_token` is encrypted via regional KMS keys and never exported to logs or browser clients (`SR-2`).
