# Open questions — Trading 212 Portfolio & Risk Watchlist (`lite` profile)

> **Demo scenario (`lite` profile):** Personal UK/EU Trading 212 Read-Only Portfolio & Risk Watchlist.
> All blocking questions were answered by the product owner before `req-review` and `confirm_requirements.py --profile lite`.

- [Q-1] answered: Should the app place or cancel orders automatically via Trading 212 API when a drawdown threshold is breached? -> No. Trading 212 API Terms cl. 4.2a prohibit placing orders with limited or no human input; the app is strictly read-only and sends manual review alerts only (verified 2026-12-28 against domains/trading/broker-apis.md).
- [Q-2] answered: Will other users or friends be able to view portfolio snapshots or alerts? -> No. Trading 212 API Terms cl. 6.3 and cl. 7.1 restrict third-party access and data redistribution; single-owner local deployment only.
- [Q-3] answered: Which Trading 212 account types are in scope? -> Invest and Stocks ISA accounts only, matching Trading 212 beta API coverage; CFD accounts are out of scope.
