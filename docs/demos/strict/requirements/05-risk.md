# 05 Risk and security: multi-broker analysis

## Risk
- [RR-1] Must: Refuse an order above the customer's cap, by default 5,000 USD, 4,500 EUR or 4,000 GBP in the order's own currency (source: chief risk officer, trace: BR-2)
- [RR-2] Must: Record each order attempt, refusal, broker error and AI summary in an add-only log where each entry carries the hash of the one before, and check the chain every night (source: chief compliance officer, trace: BR-2)
- [RR-3] Must: Send each prepared order at most once; after no answer, look it up and never send it again (source: chief risk officer, trace: BR-2)
- [RR-4] Must: Separate switches stop orders, each broker and AI summaries within 1 minute, without a deployment (source: chief risk officer, trace: BR-2, BR-3)

## Security
- [SR-1] Must: Take customer, tenant and region only from the verified session, check ownership on every read and change, and ask for a second factor used within the last 5 minutes before confirming an order (source: OWASP API1 and API2 via policies/owasp.md, trace: BR-2, CR-2)
- [SR-2] Must: Encrypt broker credentials with a key that stays in the customer's region, and never put them in a browser, log or error (source: OWASP API2 via policies/owasp.md, trace: BR-2, CR-2)
- [SR-3] Must: Treat filing text as untrusted: the model has no tools, no secrets and no customer data, its answer is shown as plain text, and it is checked by LR-2 rules outside the model (source: OWASP LLM01 via policies/owasp.md, trace: BR-2, CR-1)
