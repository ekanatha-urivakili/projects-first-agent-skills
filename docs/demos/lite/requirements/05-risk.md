# 05 Risk & OWASP Security — Trading 212 Portfolio & Risk Watchlist

## Risk bounds
- [RR-1] Must: Never invoke any Trading 212 order-placement, order-modification, or order-cancellation endpoint; enforce a read-only HTTP allowlist of GET endpoints only (source: Trading 212 API Terms cl. 4.2a via domains/trading/broker-apis.md, trace: BR-2)
- [RR-2] Must: Label every portfolio figure with its snapshot timestamp and a non-real-time data notice so the owner never mistakes delayed beta API quotes for live execution prices (source: Trading 212 API docs via domains/trading/broker-apis.md, trace: BR-1)

## OWASP security controls
- [SR-1] Must: Store the Trading 212 API key only in runtime environment variables or OS keychain, never in source files, logs, or error responses (source: OWASP A02/API2 via policies/owasp.md, trace: RR-1)
- [SR-2] Must: Bind the local API server to `127.0.0.1` only and require an owner-scoped bearer session token on all read endpoints to prevent unauthorized LAN or cross-site access (source: OWASP API1/API2 via policies/owasp.md, trace: BR-2, RR-1)
