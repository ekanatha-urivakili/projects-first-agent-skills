# Architecture

## High-level design (HLD)
```mermaid
flowchart LR
    user([User])
    subgraph trusted[Our system]
        web[Web app - changed]
        api[API - changed]
        worker[Worker - new]
        db[(Database)]
    end
    supplier[Outside service]
    user -->|HTTPS| web
    web --> api
    api --> db
    api --> worker
    worker -->|minimum data| supplier
```
<fill: what is new, what changed, and where personal data and secrets flow>

## Components
- [DC-1] Changed: <fill: component and its job> (trace: US-1, LR-1)
- [DC-2] New: <fill: component and its job> (trace: RR-1, SR-1)

## Low-level design (LLD)
### DC-1 <fill: name>
| Topic | Design |
|---|---|
| Module path | <fill: path> |
| Inputs and validation | <fill: fields, types, limits> |
| Outputs | <fill: fields; nothing the caller may not see> |
| Who may call it | <fill: role, optional RBAC/ABAC permission, and object-level check on the server> |
| Business rules | <fill: LR ids and the one module that holds them> |
| Caching | <fill: key format, TTL, invalidation, staleness bound, or none> |
| Timeouts, retries, idempotency | <fill: numbers, idempotency key, circuit breaker/bulkhead, how an unknown result is checked> |
| Limits | <fill: rate, size, page, cost> |
| Logs, metrics and traces | <fill: structured events, correlation ID, RED/USE metrics, without secrets or personal data> |

| Interface | Request | Success | Errors | Compatible with old clients? |
|---|---|---|---|---|
| <fill: method and path, event or function> | <fill: shape> | <fill: shape> | <fill: code and meaning> | <fill: yes, or the version plan> |

```mermaid
stateDiagram-v2
    [*] --> Draft
    Draft --> Approved: person approves
    Draft --> Rejected: person rejects
    Approved --> Completed: action confirmed
    Approved --> Unknown: no answer in time
    Unknown --> Completed: check finds it done
    Unknown --> Approved: check finds it not done
```

## Sequence diagrams
### Main path (US-1)
```mermaid
sequenceDiagram
    actor User
    participant Web
    participant API
    participant DB as Database
    User->>Web: Submit
    Web->>API: Request with idempotency key
    API->>API: Check identity, permission and input
    API->>DB: Save in one transaction
    DB-->>API: Saved
    API-->>Web: Result
    Web-->>User: Clear confirmation
```

### Failure path (RR-1)
```mermaid
sequenceDiagram
    participant API
    participant Supplier
    participant DB as Database
    API->>Supplier: Action with idempotency key
    Supplier--xAPI: No answer in time
    API->>DB: Mark as unknown
    API->>Supplier: Ask for status by key
    alt Already done
        Supplier-->>API: Done
        API->>DB: Mark as completed
    else Not done
        Supplier-->>API: Not found
        API->>DB: Mark as safe to retry
    end
```

## How quality and security targets are met
| Requirement | Part of the design | Proven by |
|---|---|---|
| NF-1 | <fill: mechanism> | TC-5 |
| SR-1 | <fill: control> | TC-6 |

## Decisions
| Decision | Options considered | Choice and reason | Cost or risk accepted | Revisit when |
|---|---|---|---|---|
| <fill: question> | <fill: options> | <fill: choice> | <fill: cost> | <fill: signal> |
