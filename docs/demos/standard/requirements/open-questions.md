# Open questions: Alpaca order confirmation

- [Q-1] answered: May the service send an order without the trader confirming it? -> No. The trader confirms every order. Automatic execution is out of scope.
- [Q-2] answered: How do traders connect their account? -> Alpaca Connect, OAuth 2.0 authorization code flow. Its documentation describes `state` but no PKCE and no refresh token, so the design relies on neither (https://docs.alpaca.markets/us/docs/using-oauth2-and-trading-api, checked 2026-12-29).
- [Q-3] answered: Are signals tailored to a trader? -> No. Everyone sees the same signals. Personalised signals are a different legal matter (domains/trading/countries.md, United States).
- [Q-4] answered: What happens when Alpaca doesn't answer after we send an order? -> Never send it again blindly. Mark it UNKNOWN and look it up by `client_order_id` (https://docs.alpaca.markets/us/reference/getorderbyclientorderid, checked 2026-12-29).
- [Q-5] non-blocking: Does offering order confirmation to US customers need a broker-dealer or adviser registration? Counsel answers before live trading is turned on. Paper trading, the only mode in this release, doesn't wait for it.
