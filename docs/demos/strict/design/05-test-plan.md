# 05 Test Plan — Multi-Broker EU/UK/US Trading Analysis Engine (`strict`)

## Planned test cases
- [TC-1] unit: Deterministic decimal VaR/beta calculator and AI advice-policy filter produce exact reproducible outputs and block personalised buy/sell directives (trace: US-1, US-3, LR-1, DC-3, DC-4)
  Expect: Decimal VaR matches golden fixtures to 6 decimal places; advice filter blocks "you should buy 50 shares" and returns safe fallback.
- [TC-2] integration: Broker capability adapter enforces Trading 212 GET-only policy (403 on write), opens IBKR circuit breaker on HTTP 429 with HTTP 206 cached analytics, and deduplicates confirmed orders by `Idempotency-Key` with hash-chained audit logs (trace: US-1, US-2, IR-1, RR-1, RR-2, IM-2, DC-5, DC-6)
  Expect: Trading 212 write returns 403 `BROKER_READ_ONLY_POLICY`; IBKR 429 trips breaker immediately; duplicate `Idempotency-Key` submits exactly 1 broker order and verifies audit hash chain.
- [TC-3] security: Cross-tenant BOLA confirmation, missing MFA step-up claim, cross-region EU/US data probe, and prompt-injection payload in public filing text are all blocked with zero secret leakage (trace: SR-1, SR-2, US-2, US-3, IM-1, IM-3, DC-2, DC-4, DC-6)
  Expect: Cross-tenant and non-MFA requests return HTTP 403; injected filing instruction cannot override system prompt; logs contain zero KMS/broker secrets.
- [TC-4] compliance: UK/EU GDPR residency routes EU tenants strictly to EU-West, PII erasure preserves pseudonymous audit chain, AI brief prompts contain zero IBKR/Trading 212 data, and FCA/ESMA/SEC disclaimers render per jurisdiction (trace: CR-1, CR-2, IR-2, US-3, IM-1, IM-3, DC-1, DC-4, DC-6)
  Expect: EU tenant rows exist only in EU-West; prompt audit shows zero broker quote fields; ISO 42001 provenance row recorded with public filing IDs.
- [TC-5] e2e: Playwright Chromium journey connects Paper Alpaca + Read-Only Trading 212, passes WCAG 2.1 AA axe scan, verifies Trading 212 has no execute button, and completes MFA-step-up order confirmation on Alpaca (trace: US-1, US-2, CR-1, NF-2, DC-1, DC-2)
  Expect: Zero serious/critical axe violations; Trading 212 displays delayed badge and read-only state; Alpaca confirmation succeeds once with visible disclaimer.
- [TC-6] performance: 200 concurrent simulated users across portfolio analytics and order confirmation sustain p95 <= 350 ms reads, p95 <= 250 ms confirm orchestration, <= 8 req/s IBKR CP Gateway pacing, and <= $0.005 AI brief cost (trace: NF-1, NF-2, IR-1, IM-2, DC-2, DC-3, DC-4, DC-5)
  Expect: Analytics p95 <= 350 ms, confirm p95 <= 250 ms, zero IBKR pacing breaches, and mean AI brief cost <= $0.005.
- [TC-7] regression: Existing single-region JWT authentication, generic HTTP retry for non-broker endpoints, and raw public filing metadata endpoints continue passing without regression (trace: IM-1, IM-2, IM-3, DC-2, DC-4, DC-5)
  Expect: Existing gateway, auth, and filing metadata test suites pass 100%.
