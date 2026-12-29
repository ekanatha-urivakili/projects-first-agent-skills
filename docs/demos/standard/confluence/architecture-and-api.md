# Confluence Page Draft — Alpaca US Trading Analysis Engine (`standard` Profile)

> **Confluence Metadata (per `design-confluence` skill)**
> - **Space:** `TRADING-ENG` (illustrative)
> - **Parent Page:** `Trading Analysis Engine — Architecture & APIs`
> - **Jira Links:** `TAE-204`
> - **Git Source:** `docs/demos/standard/design/02-architecture.md`, `docs/demos/standard/design/04-deployment.md`, `docs/demos/standard/delivery/stories/TAE-204.md`
> - **Date:** `2026-12-29`
> - **Owner:** Trading Platform Team
> - **Notice:** **Edit the file in Git, not this page.** Comments in Confluence are proposals and do not replace `confirm_requirements.py` or `confirm_design.py`.

## 1. Human-Confirmed Order Staging Sequence (Draw.io Editable PNG)
*(Attached as PNG for Confluence compatibility; edit directly in draw.io from the Git file.)*

![Alpaca US Human-Confirmed Order Staging Sequence](../../diagrams/standard-alpaca-sequence.drawio.png)

## 2. Key Compliance & Security Controls
- **SEC Publisher's Exclusion (`CR-1`):** Signals are non-personalised and identical across accounts; every staged order requires explicit trader confirmation.
- **Alpaca Connect Approval Gate (`CR-2`):** Live brokerage execution stays disabled (`ALPACA_LIVE_APPROVED=false`) until written commercial approval is recorded.
- **OWASP API1 BOLA (`SR-1`) & Idempotency (`RR-1`):** Server derives `tenant_id` solely from the verified JWT and deduplicates retries via `Idempotency-Key`.

## 3. Delivery Phases
- **`PH-1`:** Alpaca Connect OAuth PKCE vault + KMS encryption + `ALPACA_LIVE_APPROVED` gate (`TC-2`, `TC-3`, `TC-6`).
- **`PH-2`:** Order confirmation API + idempotency + audit log + WCAG 2.1 AA confirmation dialog (`TC-1`, `TC-3`, `TC-4`, `TC-5`).
