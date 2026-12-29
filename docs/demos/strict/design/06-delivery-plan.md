# 06 Delivery Plan — Multi-Broker EU/UK/US Trading Analysis Engine (`strict`)

- [PH-1] Phase: Provision regional EU-West/US-East KMS credential vault, hash-chained audit store, and broker capability & pacing adapter (Trading 212 GET-only, IBKR circuit breaker, Alpaca OAuth) (trace: DC-5, DC-6, US-1, CR-2, IR-1, RR-2, SR-1, SR-2, IM-1, IM-2, TC-2, TC-3, TC-4, TC-7)
  Exit: TC-2, TC-3, TC-4, TC-7 pass in JUnit XML verified by `scripts/check_evidence.py --phase PH-1`.
  Rollback: Disable regional broker sync flags, revert `services/brokers/router.py` and `services/audit/vault_store.py`, and keep audit tables read-only.
- [PH-2] Phase: Deliver deterministic decimal VaR/risk engine, MFA-guarded human-confirmed order API, and accessible multi-broker confirmation UI (trace: DC-1, DC-2, DC-3, US-1, US-2, CR-1, LR-1, RR-1, SR-1, NF-1, NF-2, TC-1, TC-2, TC-3, TC-5, TC-6)
  Exit: TC-1, TC-2, TC-3, TC-5, TC-6 pass in JUnit XML verified by `scripts/check_evidence.py --phase PH-2` plus local Chromium screenshots/GIF.
  Rollback: Flip `ORDER_CONFIRM_ENABLED=false` and `ALPACA_LIVE_APPROVED=false`, drain in-flight requests, and revert `services/gateway/order_confirm.ts`.
- [PH-3] Phase: Deliver zero-data-retention AI research brief service with prompt-injection sanitiser, advice-policy filter, and ISO 42001 provenance logging (trace: DC-4, US-3, CR-1, CR-2, IR-2, LR-1, RR-2, SR-2, NF-2, IM-3, TC-1, TC-3, TC-4, TC-6, TC-7)
  Exit: TC-1, TC-3, TC-4, TC-6, TC-7 pass in JUnit XML verified by `scripts/check_evidence.py --phase PH-3`.
  Rollback: Disable `AI_BRIEF_ENABLED=false` to fall back cleanly to raw public filing metadata (`services/research/filings.ts`).
