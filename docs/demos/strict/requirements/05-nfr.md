# 05 Non-Functional Requirements — Multi-Broker EU/UK/US Trading Analysis Engine

## Speed, availability, capacity & accessibility
- [NF-1] Must: Achieve 99.9% monthly API availability, p95 <= 350 ms for portfolio analytics reads, p95 <= 250 ms for order-confirm orchestration (excluding broker RTT), and sustain 200 concurrent users per region without tripping IBKR's 10 req/s CP Gateway or 50 req/s Web API pacing limits (source: SRE Lead, trace: BR-1, IR-1)
- [NF-2] Must: Meet WCAG 2.1 AA accessibility across the multi-broker dashboard and order confirmation workflow, and keep AI brief inference cost <= $0.005 per brief via caching and token caps (source: Frontend & FinOps Leads, trace: BR-2, CR-1, LR-1)
