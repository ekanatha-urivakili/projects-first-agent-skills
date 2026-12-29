# Confluence Page Draft — Trading 212 Watchlist (`lite` Profile)

> **Confluence Metadata (per `design-confluence` skill)**
> - **Space:** `TRADING-PERSONAL` (illustrative)
> - **Parent Page:** `Personal Trading Tools`
> - **Jira Links:** `T212-101`
> - **Git Source:** `docs/demos/lite/requirements/06-prd.md`, `docs/demos/lite/design/02-architecture.md`
> - **Date:** `2026-12-29`
> - **Owner:** Portfolio Owner (Senior Full-Stack Engineer)
> - **Notice:** **Edit the file in Git, not this page.** Comments in Confluence are proposals and do not replace `confirm_requirements.py` or `confirm_design.py`.

## 1. Overview & Broker Policy Guardrails
- **Broker:** Trading 212 Beta API (UK/EU Invest & Stocks ISA accounts only).
- **Hard Guardrail (`RR-1`):** Strictly read-only HTTP `GET` allowlist. Trading 212 API Terms cl. 4.2a prohibit placing orders with limited or no human input; cl. 6.3 and cl. 7.1 prohibit third-party sharing and market-data redistribution.
- **Data Freshness (`RR-2`):** Every portfolio response includes `data_delayed: true` and `captured_at`.

## 2. Architecture Diagram (Draw.io Editable PNG)
*(Attached as PNG because Confluence may render Mermaid blocks as raw text; editable `.drawio.png` source lives in Git.)*

![Trading 212 Watchlist Architecture](../../diagrams/lite-trading212-architecture.drawio.png)

## 3. Traceability Summary
| Requirement | Component | Test Case | Delivery Phase |
|---|---|---|---|
| `BR-1`, `BR-2`, `US-1`, `US-2` | `DC-1`, `DC-2`, `DC-3` | `TC-1` (unit), `TC-2` (integration) | `PH-1` |
| `RR-1`, `RR-2`, `SR-1`, `SR-2` | `DC-1`, `DC-2` | `TC-2` (integration), `TC-3` (security) | `PH-1` |
