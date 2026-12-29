# 01 Impact — Alpaca US Trading Analysis Engine (`standard`)

## Existing system impact
- [IM-1] High: Adds server-side encrypted OAuth token storage and Alpaca Connect callback route into existing auth service (evidence: existing auth module `services/auth/oauth.ts:42` handles session JWTs only; adding broker refresh tokens changes KMS key policy and backup scope, trace: US-1, SR-2, CR-2)
- [IM-2] Medium: Adds idempotency key table and pre-trade notional cap middleware on the order-staging API gateway (evidence: existing gateway `services/gateway/routes.ts:18` has rate limiting but no idempotency store, trace: US-2, RR-1, SR-1, NF-1)
