# 01 Discovery — Trading 212 Read-Only Portfolio & Risk Watchlist

**Governance profile:** `lite` (personal / internal single-owner tool)
**Domain pack:** `domains/trading/broker-apis.md`, `domains/trading/countries.md` (checked 2026-12-28)
**Linked Jira story:** `T212-101` (`delivery/stories/T212-101.md`)

## Problem & users
A UK/EU retail investor using Trading 212 Invest and Stocks ISA accounts wants a lightweight, read-only local dashboard that computes sector concentration and unrealized drawdown from delayed Trading 212 API snapshots without risking automated trading violations or leaking API keys.

## Scope & non-goals
- **In scope:** Read-only sync of positions and cash balances from Trading 212 beta API (Invest & Stocks ISA), sector concentration calculation, drawdown threshold alert feed, local-only dashboard.
- **Non-goals:** Automated order placement or cancellation (prohibited by Trading 212 API Terms cl. 4.2a), multi-user SaaS sharing or market-data redistribution (prohibited by cl. 6.3 and cl. 7.1), real-time tick streaming (Trading 212 beta API data is not real-time).

## Business requirements
- [BR-1] Must: Surface daily portfolio sector concentration and unrealized drawdown metrics from Trading 212 Invest and Stocks ISA accounts in under 10 seconds per manual refresh (source: product owner, Jira T212-101)
- [BR-2] Must: Operate strictly read-only for the account owner's personal use so no Trading 212 API Terms clause (cl. 4.2a, cl. 6.3, cl. 7.1) is breached (source: Trading 212 API Terms via domains/trading/broker-apis.md checked 2026-12-28)
