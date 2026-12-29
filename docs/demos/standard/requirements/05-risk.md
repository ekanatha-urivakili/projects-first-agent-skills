# 05 Risk & OWASP Security — Alpaca US Trading Analysis Engine

## Risk bounds
- [RR-1] Must: Reject any staged order whose notional value exceeds the user's configured per-order cap (default $5,000) or lacks a client-supplied `Idempotency-Key` header to prevent fat-finger or duplicate order submissions (source: risk lead, trace: BR-2)
- [RR-2] Must: Persist an immutable audit log entry (user ID, tenant ID, staged order ID, symbol, limit price, quantity, confirmation timestamp, broker order ID) for every confirmed or rejected order attempt (source: compliance lead, trace: BR-2, CR-1)

## OWASP security controls
- [SR-1] Must: Enforce server-side tenant and object ownership checks (OWASP API1 BOLA) on every `GET /orders/:id` and `POST /orders/:id/confirm` request using the authenticated JWT subject rather than request-body tenant IDs (source: OWASP API1 via policies/owasp.md, trace: BR-2, RR-1)
- [SR-2] Must: Encrypt Alpaca OAuth access and refresh tokens at rest with KMS-managed keys, never expose tokens to browser clients, and validate OAuth `state` + PKCE on callback to block CSRF (source: OWASP API2/A02 via policies/owasp.md, trace: BR-1, CR-2)
