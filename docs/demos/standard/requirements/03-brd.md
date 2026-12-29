# 03 BRD — Alpaca US Trading Analysis & Order Staging Engine

## Stakeholders & commercial model
- **Product Owner:** Owns signal catalog and trader UX.
- **Compliance & Legal:** Approves Alpaca Connect commercial agreement and general-publication disclaimers before monetisation.
- **Engineering & Security:** Owns OAuth token vaulting, tenant isolation, pre-trade risk controls, and observability.

## Business objectives & constraints
- [BR-3] Must: Obtain Alpaca Connect OAuth approval (and written approval prior to paid subscription tiers) before enabling live-account order staging (source: Alpaca Connect docs via domains/trading/broker-apis.md checked 2026-12-28, trace: BR-1)
