# Backend architecture rules

Checked 28 December 2026. Starting point for `design-backend`, `design-architecture`, `dev-code-reuse`, and `req-pr-review`.

These rules apply across backend stacks (Node.js/TypeScript, Python, Go, Java, C#, Rust, Ruby, etc.). Keep the architecture as simple as the confirmed requirements allow; never add microservices, queues, sharding, or complex patterns without a concrete requirement or measured bottleneck (`policies/system-design.md`).

## 1. Module boundaries & layering
- **Keep transport thin**: HTTP controllers, GraphQL resolvers, gRPC handlers, and API gateways handle only auth, input parsing/validation, rate limiting, and response mapping.
- **Single source of truth for business rules**: Every `LR` rule lives in one domain/service module—never duplicated across routes, workers, API gateways, or frontend clients.
- **Explicit dependency direction**: Transport → Domain/Application Services → Data/External Adapters. Domain logic must not depend on HTTP request/response objects or ORM internals where avoidable.
- **Modular monolith first**: Prefer clear module boundaries inside one deployable service until team scale, independent scaling, or fault-isolation requirements justify splitting services.

## 2. API contracts & boundary validation
- **Validate at the boundary**: Validate types, required fields, lengths, numeric bounds, enums, and pagination limits before domain logic runs. Reject unknown/extra fields on write payloads (`policies/owasp.md` API3).
- **Explicit response DTOs**: Return only fields the caller is authorised to see; never serialise raw database models directly to clients.
- **Consistent error envelopes**: Return stable machine-readable error codes and safe user-facing messages; never leak stack traces, SQL errors, internal hostnames, or secrets (`policies/owasp.md` A10).
- **Backward-compatible evolution**: Additive changes only within a version; version breaking changes explicitly and document deprecation timelines.

## 3. Authentication & authorization (optional RBAC/ABAC)
- **Deny by default**: Every non-public endpoint requires server-side authentication and explicit authorisation.
- **Object-level & function-level checks**: Always verify both *can this principal perform this action?* (function/role) and *does this principal own or have access to this specific record?* (object/tenant scope) (`policies/owasp.md` A01, API1, API5).
- **Optional RBAC / ABAC**:
  - Skip full RBAC when a single user role + ownership check satisfies all requirements (record why in the Decisions table of `design/02-architecture.md`).
  - When multi-role or multi-tenant permissions are required, centralise policy evaluation in one authorisation module, define a `Role × Resource × Action` matrix in `design/02-architecture.md`, and write refusal tests for every privileged action (which status to return: `policies/system-design.md`, RBAC / ABAC).
- **Least-privilege credentials**: Separate service credentials per environment and per datastore/integration; rotate secrets without downtime (`design-deployment`).

## 4. Database design & data access
- **Parameterised queries only**: Never interpolate untrusted input into SQL, NoSQL filters, or shell commands (`policies/owasp.md` A05).
- **Database-enforced invariants**: Back critical rules with `UNIQUE`, `NOT NULL`, `FOREIGN KEY`, and `CHECK` constraints—application checks alone race under concurrency.
- **Query & transaction discipline**:
  - Prevent N+1 queries; bound every list endpoint with cursor or offset pagination and a hard max page size.
  - Keep database transactions short; never hold an open DB transaction across an external HTTP/API call.
  - Verify critical query paths with `EXPLAIN` rather than guessing index usage.
- **Zero-downtime migrations**: Use **expand → migrate → contract** (`design/03-data-model.md`). Destructive drops or data deletions require explicit human approval (`agent-guardrails`).

## 5. Caching rules
- **Justify before adding**: Add caching only for measured hot reads or expensive computations (`policies/system-design.md` #2).
- **Mandatory cache contract**: Every cache entry must specify: (1) key format (including tenant/user scope if private), (2) explicit TTL, (3) invalidation strategy on mutation, and (4) acceptable staleness window.
- **Never leak private data**: Never store user-specific or sensitive responses in a shared/CDN cache without strict isolation; default private API responses to `Cache-Control: no-store`.
- **Stampede protection**: For hot keys, use request coalescing (singleflight), probabilistic early refresh, or staggered TTLs so expiry does not flood the database.

## 6. Concurrency, idempotency & resilience
- **Idempotency on side effects**: Every payment, order, email, webhook consumer, or other state change that is not naturally idempotent and could be repeated must accept and persist an idempotency key. Make it unique per caller and operation, so one caller can never receive another's stored result, and refuse the same key with a different payload.
- **Timeouts everywhere**: Set explicit connect and read/request timeouts on every outbound HTTP call, DB query, cache call, and queue operation.
- **Safe retries**: Retry only transient errors on idempotent operations, using bounded attempts, exponential backoff, and jitter to prevent retry storms.
- **Unknown results**: A timeout on a side effect does not mean it failed. Mark it unknown, then check its status, or retry with the same idempotency key if the other side documents that it honours one. If it supports neither, stop and hand it to a person (`req-risk`).
- **Containment**: Wrap flaky or critical external dependencies in circuit breakers and bulkhead connection/worker pools; define explicit graceful degradation (`policies/system-design.md` #15).
- **Async safety**: Use transactional outbox or verified enqueueing when publishing events/jobs after a DB write; ensure dead-letter queues (DLQs) are monitored and replayable.

## 7. Observability & operability
- **Correlation IDs**: Generate or propagate a request/trace ID on every ingress request and forward it to logs, downstream calls, and queued jobs.
- **Safe structured logging**: Log auth events, access denials, state transitions, and errors as structured JSON; scrub secrets, tokens, card data, and unnecessary PII.
- **Actionable metrics & alerts**: Instrument latency histograms, error rates, saturation (pool/queue depth), and business invariants; alert on SLO breach or growing DLQs.
- **Graceful shutdown**: Handle `SIGTERM` by stopping new traffic (failing readiness), draining in-flight requests/jobs within a bounded grace period, and closing DB/cache pools cleanly.
