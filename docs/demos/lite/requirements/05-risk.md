# 05 Risk and security: Trading 212 watchlist

## Risk
- [RR-1] Must: Call only `GET /api/v0/equity/account/summary` and `GET /api/v0/equity/positions`; refuse every other method and path before anything leaves the computer (source: Trading 212 API terms cl. 4.2a via domains/trading/broker-apis.md, trace: BR-2)
- [RR-2] Must: Show when each snapshot was taken, say that prices are not real-time, and mark a reused snapshot as stale (source: Trading 212 API terms cl. 7.1b, https://trading212.com/legal-documentation/API-Terms_EN.pdf checked 2026-12-29, trace: BR-1)

## Security
- [SR-1] Must: Keep the Trading 212 API key and secret in the operating system keychain, and never write either to a file, log, cache or error message (source: OWASP API2 via policies/owasp.md, trace: BR-2, RR-1)
- [SR-2] Must: Listen on `127.0.0.1` only, need a session token on every endpoint, and refuse a request whose `Host` header is not the local address, so another website or device can't read the portfolio (source: OWASP API2 and API8 via policies/owasp.md, trace: BR-2)
