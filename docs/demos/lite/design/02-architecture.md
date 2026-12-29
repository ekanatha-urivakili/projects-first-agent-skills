# 02 Architecture: Trading 212 watchlist

![Architecture of the Trading 212 watchlist](../docs/diagrams/architecture.drawio.png)

The picture opens in [draw.io](https://app.diagrams.net) for editing: its source is stored inside the PNG.

```mermaid
flowchart LR
    Owner["Owner's browser"] -->|"session token"| API["DC-1 Local API<br/>127.0.0.1 only"]
    API --> Calc["DC-3 Share and loss calculator"]
    API --> Client["DC-2 Read-only client<br/>two allowed GET paths"]
    Keychain[("OS keychain<br/>API key and secret")] --> Client
    Client -->|"HTTPS GET"| T212["Trading 212 API<br/>Invest and Stocks ISA"]
    Client --> Cache[("SQLite<br/>last snapshot, no credentials")]
```

## Components
- [DC-1] New: Local API that listens on `127.0.0.1`, checks the session token and `Host` header, and serves the two endpoints (`src/api/server.py`) (trace: US-1, US-2, SR-2)
- [DC-2] New: Trading 212 client with a fixed list of two GET paths, HTTP Basic authentication from the keychain, a wait until `x-ratelimit-reset` after a 429, and credentials removed from errors (`src/brokers/trading212_client.py`) (trace: US-1, RR-1, RR-2, SR-1)
- [DC-3] New: Calculator for each holding's share and unrealised loss, using decimal arithmetic (`src/analytics/watchlist.py`) (trace: US-1, US-2, RR-2)

## Rules
- Share: `walletImpact.currentValue` of the holding divided by the sum over all holdings. Cash is shown but not counted.
- Loss in percent: `-unrealizedProfitLoss / totalCost * 100`, both from `walletImpact`, so currency changes are included. A holding with no cost is listed without a loss.
- This is the loss against cost, not the fall from the highest price.
- Limits read on 2026-12-29: positions 1 request a second, account summary 1 every 5 seconds, counted for the account ([docs](https://docs.trading212.com/api)).
