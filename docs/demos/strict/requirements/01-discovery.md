# 01 Discovery: multi-broker analysis

Profile to confirm: `strict`. A financial product in several countries, with personal data and AI output.
Jira: FIN-301

## Problem and users
People in the UK, the EU and the US who invest through more than one broker can't see their total risk in one place. Each broker has different rules about what an outside app may do, and a product that ignores them can lose access for every customer at once.

## Scope
- **In**: one view of holdings and risk across brokers, orders the customer confirms, short AI summaries of public filings, a complete record of what happened.
- **Out**: automatic or copied trades, advice for one person, training AI on broker data, showing one customer's broker data to another, live trading in this release.

## Business requirements
- [BR-1] Must: Show one customer's holdings and risk across their connected brokers in one place (source: VP product, FIN-301)
- [BR-2] Must: Do only what each broker and country allows, and be able to prove it afterwards (source: chief compliance officer, FIN-301)
