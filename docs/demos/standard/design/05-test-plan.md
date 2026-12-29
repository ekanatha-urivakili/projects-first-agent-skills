# 05 Test Plan — Alpaca US Trading Analysis Engine (`standard`)

## Planned test cases
- [TC-1] unit: Notional cap validator rejects orders above $5,000, requires non-empty `Idempotency-Key`, and writes rejected audit row (trace: US-2, RR-1, RR-2, DC-2, DC-4)
  Expect: Returns HTTP 422 on notional > cap, HTTP 400 on missing Idempotency-Key, and persists an immutable rejected audit row.
- [TC-2] integration: Alpaca Connect OAuth callback validates `state` + PKCE, encrypts tokens via KMS, and blocks Live mode when `ALPACA_LIVE_APPROVED=false` (trace: US-1, CR-2, SR-2, IM-1, DC-3)
  Expect: Valid callback stores ciphertext only; mismatched `state` returns 400; Live submission returns 403 when `ALPACA_LIVE_APPROVED=false`.
- [TC-3] security: Cross-tenant confirmation attempt (Tenant B JWT targeting Tenant A order ID) is rejected with 403 and zero broker orders, and OAuth tokens never appear in API responses or logs (trace: SR-1, SR-2, US-2, IM-1, IM-2, DC-2, DC-3)
  Expect: Tenant B receives HTTP 403 Forbidden; Alpaca mock receives 0 calls; response/logs contain zero plaintext tokens.
- [TC-4] e2e: Playwright Chromium journey signs in, reviews general signal disclaimer with keyboard navigation (WCAG 2.1 AA axe scan), confirms staged Paper order, and verifies single order on duplicate click (trace: US-2, CR-1, NF-2, DC-1, DC-2)
  Expect: Zero serious/critical axe violations; confirmation dialog displays disclaimer and notional value; duplicate submit produces exactly 1 Alpaca Paper order.
- [TC-5] regression: Existing auth JWT session refresh and gateway rate-limiter continue passing alongside new idempotency middleware and p95 latency <= 300 ms (trace: NF-1, IM-1, IM-2, DC-2, DC-3)
  Expect: Existing auth and rate-limit suites pass; 100-request benchmark on confirm endpoint (mocked upstream) stays at p95 <= 300 ms.
- [TC-6] compliance: General-signal endpoint serves identical non-personalised scores across distinct user profiles and blocks live broker execution until `ALPACA_LIVE_APPROVED=true` (trace: CR-1, CR-2, DC-1, DC-3)
  Expect: Two accounts with different holdings receive identical signal payload with informational disclaimer; Live order route returns 403 under default flag.
