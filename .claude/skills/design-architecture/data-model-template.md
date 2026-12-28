# Data model

## Entity relationship diagram (ERD)
```mermaid
erDiagram
    ACCOUNT ||--o{ INVOICE : owns
    INVOICE ||--|{ INVOICE_LINE : contains
    ACCOUNT {
        uuid id PK
        string email UK "personal data"
        timestamp created_at
    }
    INVOICE {
        uuid id PK
        uuid account_id FK
        string status
        timestamp created_at
    }
    INVOICE_LINE {
        uuid id PK
        uuid invoice_id FK
        decimal amount
        string currency
    }
```

## Entities
| Entity | New or changed | Owner | Personal data | Kept for, then | Expected rows | Indexes and the query they serve |
|---|---|---|---|---|---|---|
| <fill: entity> | <fill: new or changed> | <fill: component> | <fill: fields or none> | <fill: time, delete or anonymise> | <fill: number> | <fill: index and query> |

## Rules the database enforces
<fill: unique, not null, foreign key and check constraints, and the rule each protects>

## Migration
| Step | Change | Old version still works? | Check | Way back |
|---|---|---|---|---|
| Expand | <fill: add new structure> | <fill: yes and why> | <fill: query or test> | <fill: undo> |
| Migrate | <fill: backfill, batch size> | <fill: yes and why> | <fill: counts match> | <fill: undo> |
| Contract | <fill: remove old structure after approval> | <fill: no old readers left> | <fill: evidence> | <fill: restore from backup> |
