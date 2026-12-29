# 04 Compliance: Alpaca order confirmation

Not legal advice. Counsel confirms before live trading (Q-5).

- [CR-1] Must: Show every trader the same signals, labelled as general information and not advice, and never use a trader's holdings or goals to choose them (source: publisher's exclusion note via domains/trading/countries.md checked 2026-12-28, trace: BR-1)
- [CR-2] Must: Refuse every live Alpaca connection and order while `ALPACA_LIVE_APPROVED` is false; only a person in compliance may approve the change to true (source: https://docs.alpaca.markets/us/docs/about-connect-api checked 2026-12-29, trace: BR-3)
