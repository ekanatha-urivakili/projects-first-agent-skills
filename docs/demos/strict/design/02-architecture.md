# 02 Architecture: multi-broker analysis

## Components
![Architecture of the multi-broker analysis product](../docs/diagrams/architecture.drawio.png)

The picture opens in [draw.io](https://app.diagrams.net) for editing: its source is stored inside the PNG.

```mermaid
flowchart LR
    Web["DC-1 Web app"] --> GW["DC-2 Gateway and orders"]
    subgraph Region["One region: EU or US"]
        GW --> Risk["DC-3 Risk calculator"]
        GW --> AI["DC-4 Filing summaries"]
        GW --> Broker["DC-5 Broker rules and adapters"]
        GW --> Store[("DC-6 Customers, orders, log")]
        Broker --> Store
    end
    Broker -->|"paper"| Alpaca["Alpaca"]
    Broker -.->|"off"| IBKR["Interactive Brokers"]
    Broker -.->|"off"| T212["Trading 212"]
    AI -->|"filing text only"| LLM["AI provider"]
```

- [DC-1] New: Portfolio, order confirmation and summary screens (`web/src/features/portfolio/`) (trace: US-1, US-2, US-3, CR-1, NF-2)
- [DC-2] Changed: Gateway: session, region, ownership, second factor, caps, switches and order states (`services/gateway/`) (trace: US-1, US-2, RR-1, RR-3, RR-4, SR-1, NF-1)
- [DC-3] New: Value at risk calculator with decimal arithmetic, using only the customer's own price history (`services/quant/`) (trace: US-1, LR-1, NF-1)
- [DC-4] New: Filing summaries: fixed instructions, no tools, checks after the answer, spending limit (`services/research/summary.ts`) (trace: US-3, IR-2, LR-2, SR-3, NF-3)
- [DC-5] New: Broker rules as data, and one adapter for each broker; nothing else may call a broker (`services/brokers/`) (trace: US-1, US-2, IR-1, BR-3, RR-3)
- [DC-6] New: Regional store: encrypted credentials, customers, orders, and the log with its nightly check and account deletion (`services/store/`) (trace: US-1, US-2, US-4, CR-2, RR-2, SR-2, NF-4)

## Broker rules
| Broker | Read | Order | Rate | On when |
|---|---|---|---|---|
| Alpaca | yes | after confirmation | Alpaca's limit, back off on 429 | paper: always. Live: `ALPACA_LIVE_APPROVED` and country on |
| Interactive Brokers | yes | after confirmation | 8 a second for each session. After any 429, no call from this IP address for 10 minutes | `IBKR_APPROVED` and country on |
| Trading 212 | `GET /equity/account/summary` and `/equity/positions` | never | wait for `x-ratelimit-reset` | `T212_CONSENT_ON_FILE` and country on |

The 10 minute stop is shared by all servers behind the same IP address, through the regional store.

## Confirming an order
```mermaid
sequenceDiagram
    actor C as Customer
    participant GW as Gateway (DC-2)
    participant S as Store (DC-6)
    participant B as Broker adapter (DC-5)
    participant A as Alpaca paper

    C->>GW: Confirm order
    GW->>GW: Owner, second factor, cap, switch, broker rule
    alt Any check fails
        GW->>S: Log the refusal
        GW-->>C: 401, 403, 404, 422 or 503. Nothing sent
    else All pass
        GW->>S: STAGED to SUBMITTING and log entry, one transaction
        GW->>B: Send once
        B->>A: Order with client_order_id = order id
        alt Answer
            A-->>B: Accepted or refused
            B->>S: ACCEPTED or REJECTED, and log entry
            GW-->>C: 200 with status
        else No answer in 5 seconds
            B->>S: UNKNOWN, and log entry
            GW-->>C: 202, checking with the broker
            B->>A: Look up by client_order_id, never send again
        end
    end
```

Order states and the reasons for them are the same as in the `standard` example. An Interactive Brokers adapter needs its own proven lookup before `IBKR_APPROVED` may be set.

## Decisions
| Decision | Why | What would change it |
|---|---|---|
| A full copy of the services in each region | EU data never has to cross to serve a request | One region would be cheaper if CR-2 changed |
| Broker rules are data in one component | One place to read, test and change | |
| Checks on AI answers run outside the model | Instructions inside a model can be talked around by the text it reads | |
| Stale data is 200 with `stale: true` | 206 is for range requests ([RFC 9110, 15.3.7](https://www.rfc-editor.org/rfc/rfc9110#section-15.3.7)) | |
