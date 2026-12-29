# Open questions: Trading 212 watchlist

- [Q-1] answered: May the app place or cancel orders when a loss limit is passed? -> No. Trading 212 API terms cl. 4.2a don't allow orders with limited or no human input, so the app only reads (domains/trading/broker-apis.md).
- [Q-2] answered: Can friends or family see the dashboard? -> No. Terms cl. 6.3 needs written consent for other users and cl. 7.1 doesn't allow showing the data to others.
- [Q-3] answered: Which accounts are in scope? -> Invest and Stocks ISA. The API supports no other type (https://docs.trading212.com/api, checked 2026-12-29).
- [Q-4] answered: Should the dashboard group holdings by sector? -> Not in this release. The API returns no sector field, so it would need a second data source (https://docs.trading212.com/api, checked 2026-12-29).
- [Q-5] non-blocking: The terms give access "only for testing purposes" (cl. 6.2). The owner asks Trading 212 whether daily personal use is fine before relying on the app.
