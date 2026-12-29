# Open questions — Alpaca US Trading Analysis Engine (`standard` profile)

> **Demo scenario (`standard` profile):** Production US SaaS Trading Analysis & Human-Confirmed Order Staging Engine integrated with Alpaca Connect OAuth.

- [Q-1] answered: May the signal engine auto-execute orders on behalf of subscribers without per-order user confirmation? -> No. Every staged order requires an explicit human confirmation click with an idempotency key; auto-execution is out of scope to stay outside discretionary portfolio-management rules.
- [Q-2] answered: How do subscribers connect their Alpaca accounts? -> Via Alpaca Connect OAuth 2.0 with Alpaca's partner approval (and written commercial approval obtained before monetisation, per domains/trading/broker-apis.md checked 2026-12-28).
- [Q-3] answered: Are signals personalised to a subscriber's financial profile? -> No. Signals are general technical/quantitative indicators shown identically to all users of a watchlist to stay within the SEC publisher's exclusion boundary (domains/trading/countries.md checked 2026-12-28).
