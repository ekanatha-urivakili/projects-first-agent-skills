# 01 Discovery: Trading 212 watchlist

Profile to confirm: `lite`. A personal tool for one person on their own computer.
Jira: T212-101

## Problem and user
A UK or EU investor with a Trading 212 Invest or Stocks ISA account wants to see which holdings dominate the portfolio and which are losing money, without giving any program the power to trade.

## Scope
- **In**: read positions and the account summary, work out each holding's share and unrealised loss, list the holdings past a limit the owner sets.
- **Out**: placing or cancelling orders, other users, sectors (Q-4), live price streams.

## Business requirements
- [BR-1] Must: Show each holding's share of the portfolio and its unrealised loss against cost within 10 seconds of a manual refresh (source: product owner, T212-101)
- [BR-2] Must: Stay read-only and for the account owner only, as Trading 212 API terms cl. 4.2a, 6.3 and 7.1 require (source: https://trading212.com/legal-documentation/API-Terms_EN.pdf checked 2026-12-29)
