# 01 Discovery: Alpaca order confirmation

Profile to confirm: `standard`. A web service for many customers.
Jira: TAE-204

## Problem and users
US traders follow general market signals in one tool and place orders in another. They retype symbols, prices and quantities, and make mistakes. They want to review one prepared order and confirm it, and know for certain whether it was sent.

## Scope
- **In**: connect an Alpaca paper account, see general signals, prepare a limit order, confirm it, see what happened.
- **Out**: live trading in this release, orders without confirmation, advice for one person, market orders, showing Alpaca market data to other people.

## Business requirements
- [BR-1] Must: Let a trader connect their own Alpaca account and confirm a prepared limit order in at most 3 clicks from the signal (source: product lead, TAE-204)
- [BR-2] Must: No order is sent twice, sent without confirmation, or sent for another customer's account (source: head of engineering, TAE-204)
