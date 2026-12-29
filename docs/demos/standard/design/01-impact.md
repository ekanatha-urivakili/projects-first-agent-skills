# 01 Impact: Alpaca order confirmation

The existing product and its files are invented for this example. In your project, open each file and cite the real line.

- [IM-1] High: The sign-in service starts to hold tokens that can trade, so its database, backups and access list become more sensitive (evidence: `services/auth/oauth.ts:42` stores session tokens only, trace: US-1, SR-2)
- [IM-2] High: The gateway repeats a request that timed out, which would send an order twice (evidence: `services/gateway/routes.ts:18` retries every method, trace: US-2, RR-3)
- [IM-3] Low: One more scheduled job, which looks up UNKNOWN orders (evidence: `services/jobs/index.ts:7` lists the current jobs, trace: US-3)
