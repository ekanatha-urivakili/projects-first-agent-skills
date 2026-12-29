# Confluence Page Draft — Multi-Broker EU/UK/US Trading Analysis Engine (`strict` Profile)

> **Confluence Metadata (per `design-confluence` skill)**
> - **Space:** `FINTECH-ARCH` (illustrative)
> - **Parent Page:** `Regulated Trading Platform — HLD, ERD & Release Plans`
> - **Jira Links:** `FIN-301`, `FIN-318`
> - **Git Source:** `docs/demos/strict/design/02-architecture.md`, `docs/demos/strict/design/03-data-model.md`, `docs/demos/strict/delivery/releases/2027.01-production.md`
> - **Date:** `2026-12-29`
> - **Owner:** Trading Platform Architecture & Compliance Guild
> - **Notice:** **Edit the file in Git, not this page.** Comments in Confluence are proposals and do not replace `confirm_requirements.py`, `confirm_design.py`, or `check_delivery.py`.

## 1. High-Level Architecture (Draw.io Editable PNG)
*(Attached as PNG for Confluence compatibility; open directly in draw.io from Git to edit.)*

![Multi-Broker EU/UK/US Trading Analysis Engine HLD](../../diagrams/strict-multibroker-hld.drawio.png)

## 2. Regional Data Model & Audit Chain ERD (Draw.io Editable PNG)

![Multi-Broker EU/UK/US Data Model ERD](../../diagrams/strict-multibroker-erd.drawio.png)

## 3. Broker Policy & Regulatory Guardrails Summary
- **Trading 212 (UK/EU):** Strictly HTTP `GET` read-only (`BROKER_READ_ONLY_POLICY` 403 on write attempts), Invest & Stocks ISA only, delayed-data badge, multi-user gated behind cl. 6.3 consent (`T212_PARTNER_CONSENT_ENABLED=false`).
- **Interactive Brokers (US/UK/EU):** Token-bucket rate limiter capped at 8 req/s via CP Gateway (40 req/s Web API) with HTTP 429 circuit breaker returning HTTP 206 cached analytics; zero broker data sent to AI training.
- **Alpaca (US):** OAuth 2.0 + PKCE with `ALPACA_LIVE_APPROVED=false` gate until signed commercial approval.
- **FCA / ESMA / SEC / GDPR / ISO 27001 & 42001:** Per-trade human confirmation with MFA step-up, non-personalised public-filings-only AI research briefs, EU-West GDPR isolation, and hash-chained append-only audit logs.

## 4. Release Readiness (`2027.01`)
- **Staging gate:** `python3 scripts/check_delivery.py --release 2027.01 --to staging` -> **PASS** (5/5 staging sign-offs).
- **Production gate:** `python3 scripts/check_delivery.py --release 2027.01 --to production` -> **PASS** (5/5 production sign-offs, 10% canary rollout).
