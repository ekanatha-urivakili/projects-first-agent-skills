# 01 Discovery — Multi-Broker EU/UK/US Trading Analysis Engine

**Governance profile:** `strict` (regulated / enterprise)
**Domain pack:** `domains/trading/broker-apis.md`, `domains/trading/countries.md` (checked 2026-12-28)
**Linked Jira story:** `FIN-301` (`delivery/stories/FIN-301.md`)

## Problem & users
Cross-border retail and prosumer investors holding portfolios across UK/EU (Trading 212 Invest/ISA, Interactive Brokers) and US (Alpaca, Interactive Brokers) lack a single, compliance-safe Trading Analysis Engine that enforces each broker's legal API boundary (read-only vs human-confirmed order staging), respects exchange/broker pacing limits, and maintains an ISO-ready audit trail.

## Scope & non-goals
- **In scope:** Multi-broker portfolio ingestion (Trading 212 read-only, IBKR Web API/CP Gateway, Alpaca Connect OAuth), deterministic multi-factor risk & technical scoring, non-personalised AI research briefs, human-confirmed order staging (IBKR/Alpaca only), regional compliance gating (UK/EU/US), full audit logging.
- **Non-goals:** Auto-copying or unattended algorithmic execution (regulated portfolio management under FCA/ESMA), personalised investment advice (FCA PERG 8 / SEC IA Act), training AI models on broker market data, redistributing broker quotes to other users.

## Business requirements
- [BR-1] Must: Provide a unified multi-broker Trading Analysis Engine across Trading 212 (read-only), Interactive Brokers, and Alpaca that enforces broker-specific capability boundaries automatically per jurisdiction (source: VP Product, Jira FIN-301)
- [BR-2] Must: Maintain full regulatory compliance (FCA, ESMA, SEC/FINRA, UK/EU GDPR) and ISO 27001/42001 auditability across every signal, AI summary, and human-confirmed order ticket (source: Chief Compliance Officer, Jira FIN-301)
