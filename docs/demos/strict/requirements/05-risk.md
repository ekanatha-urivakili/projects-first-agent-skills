# 05 Risk & OWASP Security — Multi-Broker EU/UK/US Trading Analysis Engine

## Risk bounds
- [RR-1] Must: Enforce per-order notional caps (configurable, default $5,000 / EUR 4,500 / GBP 4,000), mandatory `Idempotency-Key`, and a hard broker capability check that rejects any order-staging request targeting a read-only broker such as Trading 212 (source: Chief Risk Officer, trace: BR-1, IR-1)
- [RR-2] Must: Write tamper-evident append-only audit records (hash-chained per tenant) for every signal evaluation, AI brief, broker API error, and human-confirmed or rejected order attempt (source: Chief Compliance Officer, trace: BR-2, CR-2)

## OWASP security controls
- [SR-1] Must: Enforce server-side tenant and object-level authorisation (OWASP API1 BOLA), MFA step-up verification for Live order confirmation, and strict cross-region isolation so EU-West tenant data never leaks to US-East clusters (source: OWASP API1/API2 via policies/owasp.md, trace: BR-2, CR-2, RR-1)
- [SR-2] Must: Vault all broker OAuth tokens and API keys in KMS-encrypted regional secrets stores with zero plaintext logging, and sanitise untrusted filing text against LLM prompt injection (OWASP LLM01) before generating AI research briefs (source: OWASP A02/LLM01 via policies/owasp.md, trace: BR-2, RR-2)
