# 05 Quality targets: multi-broker analysis

- [NF-1] Must: 99.9% of portfolio and order requests succeed in any 30 days; with 200 customers active in a region, 95% of portfolio views finish within 350 ms and 95% of confirmations within 250 ms, not counting broker time (source: SRE lead, trace: BR-1)
- [NF-2] Must: Every screen meets WCAG 2.1 AA (source: policies/frontend-ui.md, trace: BR-1)
- [NF-3] Must: An AI summary costs at most 0.005 USD on average over a day, and summaries stop for the day at 50 USD in a region (source: finance lead, trace: BR-1)
- [NF-4] Must: After losing a region's database, lose at most 5 minutes of data and be back within 1 hour, restoring inside the same region group (source: SRE lead, CR-2, trace: BR-2, CR-2)
