# 01 Discovery — Alpaca US Trading Analysis & Order Staging Engine

**Governance profile:** `standard` (production SaaS)
**Domain pack:** `domains/trading/broker-apis.md`, `domains/trading/countries.md` (checked 2026-12-28)
**Linked Jira story:** `TAE-204` (`delivery/stories/TAE-204.md`)

## Problem & users
Active US equity traders want a multi-tenant web SaaS that computes general quantitative momentum/volatility signals and lets them review and explicitly confirm staged limit orders against their own Alpaca Paper or Live brokerage account via Alpaca Connect OAuth.

## Scope & non-goals
- **In scope:** Multi-tenant OAuth connection to Alpaca, general technical signal scoring, pre-trade notional/quantity sanity checks, human-confirmed order staging with idempotency keys, audit trail.
- **Non-goals:** Autonomous/unattended order execution, personalised investment advice tailored to individual risk tolerance, redistributing paid exchange feeds without licence.

## Business requirements
- [BR-1] Must: Enable US retail traders to connect their own Alpaca account via Alpaca Connect OAuth and stage human-confirmed limit orders from general technical signals in under 3 clicks (source: product lead, Jira TAE-204)
- [BR-2] Must: Enforce pre-trade notional caps and multi-tenant isolation so no user can ever view or submit an order against another tenant's Alpaca account (source: head of engineering, Jira TAE-204)
