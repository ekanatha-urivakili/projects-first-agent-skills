# 05 Quality targets: Alpaca order confirmation

- [NF-1] Must: At 100 requests a second, 95% of `GET /api/v1/signals` calls finish within 400 ms and 95% of confirmations within 300 ms, not counting the time Alpaca takes (source: SRE lead, trace: BR-1)
- [NF-2] Must: The confirmation dialog meets WCAG 2.1 AA and works with a keyboard alone (source: policies/frontend-ui.md, trace: BR-1)
