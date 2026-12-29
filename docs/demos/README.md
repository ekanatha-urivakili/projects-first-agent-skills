# Real-World Trading & Finance Demos (`lite`, `standard`, `strict`)

End-to-end worked examples of **Projects First Agent Skills** in the **finance & trading domain**, integrating **Trading 212 (UK/EU)**, **Alpaca (US)**, and **Interactive Brokers (US/UK/EU)** alongside **Jira story reviews (`req-jira-story`)**, **Confluence page drafts (`design-confluence`)**, **staged release plans (`ops-release`)**, and **editable Draw.io diagrams (`.drawio.png`)**.

<p align="center">
  <img src="demo-trading-profiles.gif" alt="Walkthrough of lite (Trading 212), standard (Alpaca US), and strict (Multi-Broker EU/UK/US) demos" width="100%">
</p>
<p align="center">
  <em>720p walkthrough across all three profiles, Jira/Confluence/Release gates, and Draw.io diagrams — <a href="demo-trading-profiles.mp4">Watch full 720p MP4 (582 KB)</a></em>
</p>

---

## Profile comparison at a glance

| Profile | Real-World Trading Scenario | Brokers & Jurisdiction | Requirements & Design | Jira & Confluence | Draw.io Diagram (Editable PNG) |
| --- | --- | --- | --- | --- | --- |
| **[`lite`](lite/)** | Personal **Trading 212 Read-Only Portfolio & Risk Watchlist** | Trading 212 Beta API (UK/EU Invest & Stocks ISA — GET-only per cl. 4.2a, cl. 6.3, cl. 7.1) | 4 req files (`8` IDs) + 4 design files (`7` items) | Jira [`T212-101`](lite/delivery/stories/T212-101.md) · [Confluence](lite/confluence/architecture-and-requirements.md) | [Lite Architecture](diagrams/lite-trading212-architecture.drawio.png) |
| **[`standard`](standard/)** | Production SaaS **Alpaca US Trading Analysis & Human-Confirmed Order Staging Engine** | Alpaca Connect OAuth 2.0 + PKCE (US — SEC publisher's exclusion, OWASP API1 BOLA, $5k cap, idempotency) | 7 req files (`13` IDs) + 6 design files (`14` items) | Jira [`TAE-204`](standard/delivery/stories/TAE-204.md) · [Confluence](standard/confluence/architecture-and-api.md) | [Standard Sequence](diagrams/standard-alpaca-sequence.drawio.png) |
| **[`strict`](strict/)** | Regulated Enterprise **Multi-Broker EU/UK/US Trading Analysis Engine** | Trading 212 (read-only) + Interactive Brokers (8/40 rps circuit breaker, no AI training) + Alpaca OAuth (FCA, ESMA, SEC/FINRA, GDPR EU-West, ISO 27001/42001) | All 10 req files (`17` IDs) + all 7 design files (`19` items, all 7 test kinds) | Jira [`FIN-301`](strict/delivery/stories/FIN-301.md) · [Staging](strict/delivery/releases/2027.01-staging.md) & [Prod](strict/delivery/releases/2027.01-production.md) · [Confluence](strict/confluence/enterprise-architecture-and-release.md) | [Strict HLD](diagrams/strict-multibroker-hld.drawio.png) · [Strict ERD](diagrams/strict-multibroker-erd.drawio.png) |

---

## Editable Draw.io Diagrams

Every `.drawio.png` below embeds the full native Draw.io `<mxfile>` XML inside its PNG `tEXt` chunk — it renders directly in GitHub Markdown and Confluence **and** opens directly in [app.diagrams.net](https://app.diagrams.net) or the VS Code Draw.io extension for editing.

### 1. `lite` — Trading 212 Read-Only Portfolio & Risk Watchlist Architecture
![Lite Profile — Trading 212 Architecture](diagrams/lite-trading212-architecture.drawio.png)

### 2. `standard` — Alpaca US Human-Confirmed Order Staging Sequence
![Standard Profile — Alpaca US Sequence](diagrams/standard-alpaca-sequence.drawio.png)

### 3. `strict` — Multi-Broker EU/UK/US Trading Analysis Engine (HLD)
![Strict Profile — Multi-Broker HLD](diagrams/strict-multibroker-hld.drawio.png)

### 4. `strict` — Multi-Broker EU/UK/US Data Model (ERD)
![Strict Profile — Multi-Broker ERD](diagrams/strict-multibroker-erd.drawio.png)

---

## Verified broker & regulatory references
All broker API constraints and country rules in these demos trace directly to the repository's verified domain packs (checked 28 December 2026):
- [domains/trading/broker-apis.md](../../domains/trading/broker-apis.md) — Trading 212 cl. 4.2a/6.3/7.1, Interactive Brokers 50/10 req/s pacing & no-AI-training FAQ, Alpaca Connect OAuth & written commercial approval.
- [domains/trading/countries.md](../../domains/trading/countries.md) — UK FCA copy-trading & automated advice rules, EU ESMA Supervisory Briefing 35-42-1428, US SEC publisher's exclusion & FINRA market-access controls.
- [policies/atlassian.md](../../policies/atlassian.md) — Jira and Confluence local-file workflow and HITL approval rules.

---

## Reproducing the gate checks locally

Because `requirements/confirmation.json` and `design/confirmation.json` are created only by a human via interactive TTY (`scripts/confirm_requirements.py` and `scripts/confirm_design.py`), these demo folders intentionally omit confirmation files. To test any demo end-to-end in a temporary copy:

```sh
# 1. Copy one demo (lite, standard, or strict) to a scratch workspace
cp -R docs/demos/strict /tmp/demo-strict

# 2. Confirm requirements & design interactively as a human
python3 scripts/confirm_requirements.py --profile strict   # run inside /tmp/demo-strict
python3 scripts/confirm_design.py

# 3. Verify all gates
python3 scripts/check_requirements.py --gate
python3 scripts/check_design.py --gate
python3 scripts/check_delivery.py --story FIN-301
python3 scripts/check_delivery.py --release 2027.01 --to staging
python3 scripts/check_delivery.py --release 2027.01 --to production
```
