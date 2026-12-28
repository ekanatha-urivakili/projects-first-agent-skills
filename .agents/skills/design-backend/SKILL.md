---
name: design-backend
description: Apply the 15 core system design concepts, backend architecture rules, database design, caching, observability and optional RBAC when designing APIs, services or data stores. Use alongside design-architecture and design-deployment.
---
# Backend and system design rules

Needs confirmed requirements: if `python3 scripts/check_requirements.py --gate` fails, stop and use `req-start`. Normally `design-architecture` brings you here; if there is no `design/` yet, begin with `design-start`.

Read `policies/system-design.md` and `policies/backend-architecture.md`. Record the resulting components, contracts, data rules and decisions in `design/02-architecture.md`, `design/03-data-model.md`, `design/04-deployment.md` and `design/05-test-plan.md`.

1. **Earn every layer of complexity**: for each of the 15 system design concepts in `policies/system-design.md` (indexing, caching, horizontal scaling, load balancing, CDN, API gateway, rate limiting, message queues, event-driven design, replication, sharding, consistent hashing, CAP theorem, distributed transactions, fault tolerance), answer three questions before adding it:
   - What breaks at the numbers in `requirements/05-nfr.md`?
   - What price does it pay (staleness, complexity, cost, latency, or certainty)?
   - Why now instead of "not yet"?

   Record the skips a reviewer would question, not all 15, in the Decisions table of `design/02-architecture.md` with the signal that would trigger revisiting them.
2. **Layering and API contracts**: keep controllers, resolvers and API gateways thin (auth, boundary validation, rate limiting, routing only). Put every `LR` business rule in one domain module. Return explicit DTOs and stable error envelopes without leaking internal details.
3. **Authentication and optional RBAC / ABAC**:
   - Enforce server-side authentication and object-level ownership checks by default.
   - Add RBAC or ABAC only when requirements define multiple roles, tenants or delegated permissions; otherwise document why simple ownership checks suffice.
   - When RBAC/ABAC applies, write a `Role × Resource × Action` matrix in `design/02-architecture.md` and test each cell, allowed and refused, through the "Who may do what" table in `design/05-test-plan.md`.
4. **Database design**: enforce business and safety invariants in the database (`PK`, `FK`, `UNIQUE`, `NOT NULL`, `CHECK`), index only proven query paths (verify with `EXPLAIN`), prevent N+1 queries, bound connection pools, and plan zero-downtime migrations (`expand → migrate → contract`) in `design/03-data-model.md`.
5. **Caching**: if used, document key format (including tenant/user scope), explicit TTL, invalidation trigger, stampede protection, and acceptable staleness. Never cache private data in shared or CDN caches without strict isolation.
6. **Concurrency, idempotency and resilience**: require idempotency keys on external effects and on state changes that are not naturally idempotent; set timeouts on every outbound call; use bounded retries with backoff and jitter only on idempotent operations; check an unknown result before retrying it; isolate risky dependencies with circuit breakers, bulkheads and graceful degradation.
7. **Observability**: define structured logs (no secrets or unnecessary PII), RED/USE metrics, correlation/trace ID propagation across sync and async hops, health/readiness probes, and SLO alerts in `design/02-architecture.md` and `design/04-deployment.md`.
8. **New infrastructure or dependencies**: adding a new datastore, broker, cache, third-party API or paid service needs a person's approval (`agent-guardrails`).
