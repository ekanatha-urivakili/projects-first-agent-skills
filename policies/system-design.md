# System design reference: 15 core concepts & cross-cutting foundations

Checked 28 December 2026. **Read** = that page was read for the claim beside it on the date above. **Pointer** = a place to look, not checked. The concept tables are our own guidance, not quotes from a standard. Starting point for `design-backend`, `design-architecture`, `design-deployment`, and `design-test-plan`.

> **Core premise** (from *15 Concepts. One App. Ten Million Users.*, Ekanatha Urivakili): *"Nothing here is added for fashion. Each concept arrives only when growth breaks something."*

Before adopting any concept in `design/02-architecture.md`, answer three questions:
1. **What breaks?** Name the concrete bottleneck, failure, or `NF` / `RR` / `SR` requirement that forces it.
2. **What does it cost?** Name what it trades away: freshness, simplicity, money, latency, or certainty.
3. **Why now instead of "not yet"?** Skipping a concept until the numbers require it is a valid, senior decision.

## Numbers worth knowing for capacity estimates

| Metric | Reference value | Design implication |
| --- | --- | --- |
| 99% ("two nines") | ≈ 3.7 days downtime / year | Single server with backups may suffice |
| 99.9% ("three nines") | ≈ 8.8 hours downtime / year | Health checks, fast rollback, multi-instance |
| 99.99% ("four nines") | ≈ 53 minutes downtime / year | Multi-AZ, automated failover, zero-downtime migrations |
| 99.999% ("five nines") | ≈ 5 minutes downtime / year | Multi-region, strict blast-radius isolation |
| 1M requests / day | ≈ 12 req/sec average | Measure peak traffic independently |
| Memory / SSD random read / same-datacenter round trip / intercontinental round trip | ≈ 100 ns / 150 µs / 0.5 ms / 150 ms | Keep hot reads in memory; minimize cross-region round trips |

Sources — Read: downtime per year from the [Google SRE availability table](https://sre.google/sre-book/availability-table/); latencies from [Latency numbers every programmer should know](https://gist.github.com/jboner/2841832) (about 2012, so orders of magnitude only). Measure your own system before a number supports a decision.

## The 15 core concepts by growth tier

### Tier 1 — One server

| # | Concept | Reach for it when… | The price you pay | Skip it ("not yet") when… | Test / verification idea (`TC`) |
| --- | --- | --- | --- | --- | --- |
| 1 | **Database Indexing** | Lookups, joins, or sorts scan whole tables and violate `NF` latency | Slower writes (every index updates on insert/update) and extra storage | Table is tiny or write-heavy with no proven slow query | Run `EXPLAIN` / query plan on top queries; load-test write latency impact |
| 2 | **Caching Basics** | The same hot, slow-changing data is rebuilt from the database repeatedly | Stale reads, invalidation bugs, cache stampede on expiry, extra store to operate | Data changes every read, must never be stale, or DB handles peak easily | Verify TTL expiry, invalidation on mutation, stampede/thundering-herd behaviour, and zero cross-user leakage |

### Tier 2 — Many servers

| # | Concept | Reach for it when… | The price you pay | Skip it ("not yet") when… | Test / verification idea (`TC`) |
| --- | --- | --- | --- | --- | --- |
| 3 | **Horizontal Scaling** | One server is the capacity ceiling or an unacceptable single point of failure | Replica-local state needs a routing, replication or recovery strategy. Fleets add debugging and deployment overhead | One right-sized server meets `NF` uptime and peak load with headroom | Kill one instance mid-session; verify next request succeeds on another instance without lost state |
| 4 | **Load Balancing** | A fleet exists and traffic must spread across healthy instances | Balancer itself needs redundancy; misconfigured health checks can eject healthy nodes | Only one application instance exists | Simulate hung process (accepts TCP, fails HTTP health check); verify fast ejection from rotation |
| 5 | **Content Delivery (CDN)** | Static public assets (images, scripts, public catalogues) are slow for distant users | Only safe for public, identical content; wrong cache headers can leak private user data; purge lag | Users are local or all responses are private/personalized | Audit `Cache-Control` / `Vary` headers; verify private endpoints return `no-store` and versioned static assets hit edge cache |

### Tier 3 — Many services

| # | Concept | Reach for it when… | The price you pay | Skip it ("not yet") when… | Test / verification idea (`TC`) |
| --- | --- | --- | --- | --- | --- |
| 6 | **API Gateway** | Multiple clients (web, mobile, partners) talk to multiple internal services needing shared auth, rate limits, logging, and routing | Extra network hop; temptation to let business rules creep into the gateway (keep it thin) | A single backend service serves all clients directly | Verify auth, routing, and version translation at the gateway; confirm zero domain/pricing rules live in the gateway |
| 7 | **Rate Limiting** | Abuse, scrapers, or buggy clients can drown shared capacity or paid APIs | Shared IPs (offices/carriers) can punish innocent users; distributed counters need a shared store | Internal-only tool with trusted low-volume callers, and no paid or risky call behind it (those always need a ceiling: `policies/owasp.md` API4) | Send burst past tier limit; verify `429 Too Many Requests` + `Retry-After` and tier isolation per API key/user |
| 8 | **Message Queues** | Slow side-jobs (emails, SMS, notifications, analytics) block user-facing replies | At-least-once delivery means duplicates (workers must be idempotent); ordering not guaranteed; queue lag needs alerting | Side-jobs are fast or must complete synchronously before confirming (e.g. payment charge) | Deliver the same message twice (idempotency test); fail a job N times and verify dead-letter queue (DLQ) + alert |
| 9 | **Event-Driven Design** | Services are tightly coupled and every new downstream consumer forces edits to the producer | Eventual consistency; harder debugging without correlation IDs; schema evolution discipline | Simple direct calls or a modular monolith meet release speed and coupling needs | Take a subscriber offline, publish events, bring it back, and verify replay/catch-up without blocking the producer |

### Tier 4 — Many databases & resilience

| # | Concept | Reach for it when… | The price you pay | Skip it ("not yet") when… | Test / verification idea (`TC`) |
| --- | --- | --- | --- | --- | --- |
| 10 | **Database Replication** | Read traffic swamps a single database or you need a standby for failover | Async follower lag causes stale reads; the newest writes not yet replicated can be lost on failover | One node meets both load and recovery targets | Write and immediately read through the documented consistency path. Rehearse failover against RPO and RTO |
| 11 | **Database Sharding** | Data volume or write throughput outgrows a single machine even with replicas | Cross-shard joins/aggregates become scatter-gather; hot shards; rebalancing is high-risk surgery | Vertical scaling, archiving, and partitioning on one database still fit | Test hot-key distribution and verify top queries include the shard key without scatter-gather |
| 12 | **Consistent Hashing** | Adding or removing cache/storage nodes reshuffles nearly all keys and floods the database | Uneven arcs without virtual nodes; hot keys still overload one node; operational complexity | Single cache/DB node or managed service handles partitioning transparently | Add/remove a node in test; verify roughly `1/N` keys remap and virtual nodes keep distribution balanced |
| 13 | **CAP Theorem** | Distributed state spans nodes/regions where network partitions can occur | During a partition, a distributed read/write service cannot guarantee both linearizable consistency and a successful response to every request reaching a healthy replica. Specify the required behaviour per operation | Single-node database with no multi-node split-brain path | Partition replicas and verify which operations must reject or wait and which can return results within a defined staleness bound |
| 14 | **Distributed Transactions (Sagas)** | One business workflow spans multiple services/databases where single-DB ACID is impossible | Intermediate states are visible to users; every step needs an idempotent compensating undo; outbox/orchestrator state | One database can commit the workflow in a single local ACID transaction | Fail step 2 of a 3-step saga; verify compensating action runs backwards and is idempotent on retry |
| 15 | **Fault Tolerance** | A slow or failing dependency can exhaust threads/connections and cascade across the app | Retries can cause retry storms; fallbacks serve partial/stale data; every safeguard must be tested by injecting failure | No external dependencies (still enforce internal timeouts and resource bounds) | Inject latency/5xx on one dependency; verify timeout, backoff+jitter, circuit breaker open/half-open, bulkhead isolation, and graceful degradation |

---

## Cross-cutting foundations

### Observability (Logs, Metrics, Traces)
Always required at a level matched to system size (documented in `design/02-architecture.md` and `design/04-deployment.md`):
- **Structured logs**: JSON/key-value logs with timestamp, level, service, correlation/request ID, and outcome. Never log secrets, tokens, passwords, or unnecessary personal data (`policies/owasp.md` A09:2025).
- **Metrics**: Track **RED** (Rate, Errors, Duration) for request-driven services and **USE** (Utilization, Saturation, Errors) for queues, pools, and databases. Tie alerts to `NF` SLOs, not noisy raw spikes.
- **Distributed tracing**: Propagate a correlation/trace ID (`traceparent` / W3C Trace Context — Pointer: [w3.org/TR/trace-context](https://www.w3.org/TR/trace-context/)) across HTTP calls, message queues, and background jobs.
- **Health probes**: Separate liveness (the process itself is healthy) from readiness (this instance can serve traffic: started, migrations compatible, not draining). Never check a dependency in liveness: an outage would restart healthy instances. In readiness, check only a dependency without which no request can succeed; if a fallback exists, stay ready and degrade (#15), because a failed shared dependency makes every instance unready at once. Pointer: [Kubernetes probes](https://kubernetes.io/docs/concepts/workloads/pods/probes/).

### RBAC / ABAC Authorization (Optional)
Use simple authenticated ownership checks first; adopt **RBAC** (Role-Based Access Control) or **ABAC** (Attribute-Based Access Control) when requirements define multiple roles, tenants, or delegated permissions:
- **When to skip**: Single-user tools or apps where every authenticated user has identical capabilities on their own resources (still enforce server-side object ownership checks, and note the skip in the Decisions table of `design/02-architecture.md` rather than using a bare `N/A` topic line).
- **When to adopt**: Use RBAC or ABAC when confirmed requirements distinguish actions by role or attributes, such as tenant membership, delegated approvals or a compliance control (`CR`/`SR`). Require tenant isolation for every tenant-scoped operation, including when all users have the same role.
- **Rules**: Deny by default; enforce on the server on every endpoint/resolver (never rely on client-hidden buttons; before using a JWT claim, verify the signature with an allowed algorithm, issuer, audience and expiry, then scope and revocation); document a `Role × Resource × Action` matrix in `design/02-architecture.md`; test both positive access and refusal for every role in the "Who may do what" table of `design/05-test-plan.md` (`401` not signed in, `403` not allowed, or `404` where even the record's existence is private) (`policies/owasp.md` A01/API1/API5).

### Database Design Fundamentals
Documented in `design/03-data-model.md`:
- **Model for integrity first**: Start normalized (3NF) to avoid update anomalies; denormalize only for a measured read bottleneck and document how copies stay in sync.
- **Enforce invariants in the DB**: Use `PRIMARY KEY`, `FOREIGN KEY`, `UNIQUE`, `NOT NULL`, and `CHECK` constraints for business/safety invariants (e.g., non-negative balances, unique idempotency keys).
- **Query-driven indexing**: Every index must cite the real query it serves; prefer composite indexes ordered by equality columns first, then range/sort columns.
- **Lifecycle & migrations**: Record personal-data retention/deletion per entity (`CR`); use **expand → migrate → contract** so old and new app versions run safely together; never drop columns/tables without human approval (`agent-guardrails`).
- **Connection management**: Bound pool sizes per service instance so horizontal scaling does not exhaust database max connections.

## Sources and pointers
- [Gilbert and Lynch’s CAP theorem paper](https://www.comp.nus.edu.sg/~gilbert/pubs/BrewersConjecture-SigAct.pdf) — checked 28 December 2026.
- Twelve-Factor App (Stateless Processes, Factor VI) — Pointer: [12factor.net/processes](https://12factor.net/processes)
- OpenTelemetry (Logs, Metrics, Traces) — Pointer: [opentelemetry.io/docs](https://opentelemetry.io/docs/)
- W3C Trace Context — Pointer: [w3.org/TR/trace-context](https://www.w3.org/TR/trace-context/)
- OWASP security and access control: see `policies/owasp.md`
