# Open questions: multi-broker analysis

- [Q-1] answered: May customers copy signals automatically into orders? -> No. The FCA and ESMA pages treat automatic copying with no client action for each trade as portfolio management. Every order is confirmed by the customer (domains/trading/countries.md, checked 2026-12-28).
- [Q-2] answered: May broker data go to an AI model? -> No. The AI summary uses public filings only (domains/trading/broker-apis.md, Interactive Brokers and eToro notes).
- [Q-3] answered: Must UK and EU customer data stay in the EU? -> It is our decision, not a rule we found in the GDPR. We keep it in an EU region to make transfers simpler to explain. The data protection lead agreed to record it as a product rule.
- [Q-4] answered: Can customers connect Interactive Brokers through us? -> Only after its Compliance team approves the product in every region we serve, and an agreement is signed. Third parties use OAuth 1.0a (https://www.interactivebrokers.com/campus/ibkr-api-page/web-api-trading/, checked 2026-12-29).
- [Q-5] answered: Can customers connect Trading 212 through us? -> Not under the standard terms: cl. 6.3 needs prior written consent for other users, and cl. 4.2a prohibits commercial services. Its adapter ships turned off until a written agreement covers both (https://trading212.com/legal-documentation/API-Terms_EN.pdf, checked 2026-12-29).
- [Q-6] non-blocking: Which permissions do we need in the UK, the EU and the US to offer order confirmation and AI summaries? Counsel answers for each country before live trading is turned on there. This release is Alpaca paper trading only.
- [Q-7] non-blocking: How long must order records be kept in each country? Until counsel answers, nothing in the audit log is deleted, and customers are told so.
