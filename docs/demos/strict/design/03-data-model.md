# 03 Data model: multi-broker analysis

![Data model of the multi-broker analysis product](../docs/diagrams/data-model.drawio.png)

```mermaid
erDiagram
    CUSTOMER ||--o{ BROKER_CONNECTION : owns
    CUSTOMER ||--o{ STAGED_ORDER : prepares
    BROKER_CONNECTION ||--o{ PORTFOLIO_SNAPSHOT : provides
    BROKER_CONNECTION ||--o{ STAGED_ORDER : receives
    CUSTOMER ||--o{ LOG_ENTRY : "random reference"

    CUSTOMER {
        uuid customer_id PK
        uuid random_ref UK "the only link from the log"
        string region "EU or US"
        string country
        string name "personal, deleted on request"
        string email "personal, deleted on request"
        timestamp deleted_at
    }
    BROKER_CONNECTION {
        uuid connection_id PK
        uuid customer_id FK
        string broker
        string mode "PAPER or LIVE"
        bytes encrypted_credential "deleted on request"
    }
    PORTFOLIO_SNAPSHOT {
        uuid snapshot_id PK
        uuid connection_id FK
        timestamp captured_at
        json holdings
    }
    STAGED_ORDER {
        uuid order_id PK "also client_order_id"
        uuid customer_id FK
        uuid connection_id FK
        string symbol
        string side
        decimal quantity
        decimal limit_price
        string currency
        string status
        string broker_order_id
        timestamp expires_at
    }
    LOG_ENTRY {
        bigint sequence PK
        string region PK
        uuid random_ref
        string event
        json details "no name, email or credential"
        string previous_hash
        string entry_hash
        timestamp created_at
    }
```

| Entity | Personal data | Kept for | Index for |
|---|---|---|---|
| CUSTOMER | name, email | until deletion, then the row stays without them | `email` |
| BROKER_CONNECTION | credential | until disconnected or deleted | `customer_id` |
| PORTFOLIO_SNAPSHOT | holdings | 90 days, or until deletion | `connection_id, captured_at` |
| STAGED_ORDER | order history | see Q-7 | `status, expires_at` for the lookup job |
| LOG_ENTRY | none directly | see Q-7 | `random_ref` |

- After deletion the random reference still points at one person's orders, so treat the log as personal data and keep access tight. Deleting name and email makes it pseudonymous, not anonymous.
- One hash chain for each region. The database adds entries one at a time, so two at once can't claim the same previous hash.
- Migration: add the new tables, copy each EU customer to the EU region, compare counts and hashes, switch the customer over, and delete the US copy after 30 days with the data protection lead's approval. Until that delete, switching back is one flag.
