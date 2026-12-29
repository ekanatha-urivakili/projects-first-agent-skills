# 01 Impact: multi-broker analysis

The existing product and its files are invented for this example. In your project, open each file and cite the real line.

- [IM-1] High: Customers move from one US database to a database for each region, and existing EU customers must be moved (evidence: `services/gateway/region.ts:29` sends everyone to one region, trace: US-1, CR-2, SR-2)
- [IM-2] High: The shared HTTP client retries every request, which would send orders twice and use up the Interactive Brokers limit (evidence: `services/brokers/http.ts:14` retries three times, trace: US-1, US-2, IR-1, RR-3)
- [IM-3] Medium: The filings page gets a new AI part that can fail or be turned off (evidence: `services/research/filings.ts:51` returns the filing list only, trace: US-3, NF-3)
