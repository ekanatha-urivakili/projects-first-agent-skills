# 01 Impact — Multi-Broker EU/UK/US Trading Analysis Engine (`strict`)

## Existing system impact
- [IM-1] High: Introduces regional EU-West / US-East tenant routing and KMS-encrypted broker credential vaulting across Trading 212, IBKR, and Alpaca (evidence: existing platform gateway `services/gateway/region.ts:29` routes all tenants to a single US region; GDPR EU-West residency requires regional DB and KMS isolation, trace: US-1, CR-2, SR-1, SR-2)
- [IM-2] High: Adds broker capability policy router and IBKR token-bucket circuit breaker to prevent Trading 212 write calls and IBKR HTTP 429 10-minute blocks (evidence: existing broker client `services/brokers/http.ts:14` has generic retry logic without per-broker method allowlists or pacing buckets, trace: US-1, US-2, IR-1, RR-1, NF-1)
- [IM-3] Medium: Adds LLM research brief pipeline with prompt-injection sanitiser, zero-data-retention client, and ISO 42001 provenance table (evidence: existing `services/research/filings.ts:51` serves raw filing metadata only; adding LLM summarisation requires OWASP LLM01 and advice-filter guardrails, trace: US-3, CR-1, IR-2, LR-1, SR-2, NF-2)
