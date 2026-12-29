# 06 PRD — Alpaca US Trading Analysis & Order Staging Engine

## Prioritised user stories
- [US-1] Must: Connect a subscriber's Alpaca Paper or Live account via Alpaca Connect OAuth 2.0 with PKCE and `state` validation, storing tokens server-side encrypted (source: Jira TAE-204, trace: BR-1, BR-3, CR-2, SR-2)
  AC: Given a signed-in trader completing Alpaca Connect OAuth with a valid `state` and PKCE verifier, when the callback completes, then encrypted tokens are stored server-side, never returned to the browser, and Live mode stays blocked unless `ALPACA_LIVE_APPROVED=true`.
  AC: Given a callback with a mismatched or missing `state`, when received, then the server returns HTTP 400 and stores zero credentials.
- [US-2] Must: Stage a limit order from a general technical signal and submit it to Alpaca only after explicit human confirmation with an `Idempotency-Key`, notional cap check, and tenant BOLA check (source: Jira TAE-204, trace: BR-1, BR-2, CR-1, RR-1, RR-2, SR-1, NF-1, NF-2)
  AC: Given a staged order owned by Tenant A within the $5,000 notional cap and a unique `Idempotency-Key`, when Tenant A calls `POST /api/v1/orders/:id/confirm`, then exactly one limit order is submitted to Alpaca, an audit row is written, and repeating the same `Idempotency-Key` returns the original order without creating a second broker order.
  AC: Given Tenant B attempting `POST /api/v1/orders/:id/confirm` on Tenant A's staged order, when called, then the API returns HTTP 403 Forbidden and submits zero orders to Alpaca.
  AC: Given a staged order whose notional value exceeds the configured cap, when confirmed, then the API returns HTTP 422 Unprocessable Entity and records a rejected audit entry.
