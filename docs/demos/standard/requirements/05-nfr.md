# 05 Non-Functional Requirements — Alpaca US Trading Analysis Engine

## Performance, reliability & accessibility
- [NF-1] Must: Serve `GET /api/v1/signals` at p95 latency <= 400 ms and `POST /api/v1/orders/:id/confirm` (excluding upstream Alpaca RTT) at p95 <= 300 ms with structured correlation IDs in logs (source: SRE lead, trace: BR-1, BR-2)
- [NF-2] Must: Meet WCAG 2.1 AA keyboard navigation and contrast requirements on the order-staging confirmation dialog so traders can review limit price, notional value, and disclaimer without visual ambiguity (source: frontend lead via policies/frontend-ui.md, trace: CR-1)
