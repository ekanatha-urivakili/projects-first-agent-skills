# 02 Architecture — Trading 212 Portfolio & Risk Watchlist (`lite`)

## Editable Draw.io Architecture Diagram
> Open directly in [draw.io / diagrams.net](https://app.diagrams.net) or VS Code Draw.io extension to edit nodes and connectors — the full `<mxfile>` XML is embedded inside this PNG.

![Lite Profile — Trading 212 Read-Only Portfolio & Risk Watchlist Architecture](../../diagrams/lite-trading212-architecture.drawio.png)

## High-level flow (Mermaid)

```mermaid
flowchart LR
    Owner["Owner Browser (127.0.0.1)"] -->|"Bearer session token"| API["DC-1: Local FastAPI Server<br/>(127.0.0.1 only)"]
    API --> Guard["DC-2: Read-Only T212 Client<br/>(GET allowlist + secret redaction)"]
    Guard -->|"HTTPS GET only<br/>(Invest & Stocks ISA)"| T212["Trading 212 Beta API<br/>(Delayed data)"]
    API --> Risk["DC-3: Sector & Drawdown Analyser<br/>(manual_review_only alerts)"]
    Risk --> Cache["Local SQLite Cache<br/>(No secrets stored)"]
```

## Components
- [DC-1] New: Local FastAPI server bound strictly to `127.0.0.1` with bearer token auth middleware (`src/api/server.py`) (trace: US-1, US-2, SR-2)
- [DC-2] New: Trading 212 read-only HTTP adapter with strict `GET` endpoint allowlist, `Retry-After` handling on HTTP 429, and log/error secret redaction (`src/brokers/trading212_client.py`) (trace: US-1, RR-1, RR-2, SR-1)
- [DC-3] New: Sector concentration and unrealized drawdown evaluator writing local `manual_review_only` alerts with `data_delayed: true` and `captured_at` (`src/analytics/watchlist.py`) (trace: US-1, US-2, RR-1, RR-2)
