# 04 Integrations: multi-broker analysis

- [IR-1] Must: Enforce one rule set for each broker in one place: Trading 212 allows two GET paths; Interactive Brokers gets at most 8 requests a second for each session, and a 429 stops all calls from our IP address for 10 minutes; Alpaca allows paper only while its live flag is off (source: broker documentation in requirements/02-market.md checked 2026-12-29, trace: BR-1, BR-3)
- [IR-2] Must: Send the AI provider only the text of public filings and our fixed instructions, never broker data, holdings or anything about the customer, on a contract with no training on our input and no storage after the answer (source: Interactive Brokers data notes via domains/trading/broker-apis.md checked 2026-12-28, trace: BR-2)
