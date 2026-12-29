# 05 Risk and security: Alpaca order confirmation

## Risk
- [RR-1] Must: Refuse an order whose limit price times quantity is above the trader's cap, 5,000 USD by default (source: risk lead, trace: BR-2)
- [RR-2] Must: Record who, what, when and the result for every attempt to confirm, in a table the service can only add to; save the attempt before the order leaves (source: compliance lead, trace: BR-2)
- [RR-3] Must: Send each prepared order to Alpaca at most once, even with two clicks at the same moment, a retry, a crash or no answer; settle an unknown result by looking the order up, never by sending it again (source: head of engineering, Q-4, trace: BR-2)
- [RR-4] Must: One switch stops all confirmations within 1 minute, without a deployment (source: risk lead, trace: BR-2)

## Security
- [SR-1] Must: Take the tenant and user only from the verified session token, and check that the order belongs to them on every read and change (source: OWASP API1 via policies/owasp.md, trace: BR-2)
- [SR-2] Must: Keep Alpaca tokens encrypted on the server, never in a browser, log or error, and refuse an OAuth callback whose `state` is missing, used, older than 10 minutes or from another session (source: OWASP API2 via policies/owasp.md, trace: BR-2)
