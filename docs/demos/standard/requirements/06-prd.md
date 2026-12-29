# 06 PRD: Alpaca order confirmation

- [US-1] Must: As a trader I connect my Alpaca paper account without giving this service my Alpaca password (source: TAE-204, trace: BR-1, BR-3, CR-2, SR-2)
  AC: Given I am signed in, when I approve access at Alpaca and return with a valid `state`, then the token is stored encrypted, I see "Paper account connected", and the token is not in any response.
  AC: Given a callback with a missing, used, expired or foreign `state`, when it arrives, then I get 400 and nothing is stored.
  AC: Given `ALPACA_LIVE_APPROVED` is false, when anyone asks to connect a live account, then they get 403 and are not sent to Alpaca.
- [US-2] Must: As a trader I prepare a limit order from a signal, check it, and confirm it once (source: TAE-204, trace: BR-1, BR-2, CR-1, RR-1, RR-2, RR-3, SR-1, NF-1, NF-2)
  AC: Given my prepared order for 10 shares at 100.00 USD, when I confirm it, then Alpaca receives one limit order, I get 200 with its status, and the attempt and the result are in the audit table.
  AC: Given I click Confirm twice at the same moment, when both requests arrive, then Alpaca receives one order and both answers show the same order.
  AC: Given an order worth more than my cap, when I confirm it, then I get 422, nothing is sent, and the refusal is recorded.
  AC: Given another tenant's order id, when I read or confirm it, then I get 404 and nothing is sent.
- [US-3] Must: As a trader I always learn what happened to my order, even when Alpaca doesn't answer (source: TAE-204, trace: BR-2, RR-2, RR-3, RR-4)
  AC: Given Alpaca doesn't answer within 5 seconds, when I confirm, then I get 202 with status UNKNOWN and "Checking with Alpaca. Don't place this order again yet.", and the order is not sent a second time.
  AC: Given an UNKNOWN order, when the lookup by `client_order_id` finds it, then its status changes to ACCEPTED or REJECTED.
  AC: Given an UNKNOWN order that Alpaca still doesn't know after 15 minutes, when the last lookup ends, then support is alerted and a person decides; the order is not sent again.
  AC: Given the stop switch is on, when I confirm, then I get 503, nothing is sent, and orders already sent are still looked up.
