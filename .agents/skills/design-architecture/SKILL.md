---
name: design-architecture
description: Write the software architecture for confirmed requirements - high-level design (HLD), low-level design (LLD), sequence diagrams, data model and ERD, with decisions and trade-offs. Use after design-impact and before code.
---
# Architecture and data model
Output: `design/02-architecture.md` with DC ids and `design/03-data-model.md`. Start from [architecture-template.md](architecture-template.md) and [data-model-template.md](data-model-template.md).

1. **High-level design (HLD)**: one diagram of people, components, data stores, outside services and trust boundaries. Mark new and changed parts. Show where personal data and secrets flow.
2. **Components**: one DC line each, tracing to the requirements it serves. No requirement, no component.
3. **Low-level design (LLD)** for each new or changed component:
   - Responsibility, module path, inputs, outputs, and who may call it.
   - Contract: endpoint, event or function; validation; authorisation check; errors; limits; version.
   - Business rules by LR id, with the one place each rule lives.
   - States and allowed transitions, if it has any.
   - Concurrency, idempotency, timeouts, retries, and what happens after an unknown result.
4. **Sequence diagrams**: the main path, and the failure path that matters most (timeout, duplicate, refusal or partial result). Add one for each flow that crosses a trust boundary, or moves money or personal data.
5. **Data model**: an ERD with keys, relations and cardinality. For each entity: owner, personal data, retention and deletion, indexes for the known queries, and expected size.
6. **Migration**: use expand, migrate, contract, so old and new versions run together. Give the backfill, the check that it worked, and the way back. Deleting data needs a person's approval.
7. **Decisions**: options considered, choice, reason, cost, and what would change your mind. Check versions, limits and prices on the official page, with link and date.
8. **Quality, security, backend & frontend rules**: show which part of the design meets each NF, RR and SR. Go through `policies/owasp.md` for every entry point. Apply `design-backend` (`policies/system-design.md`, `policies/backend-architecture.md`) for backend/system scaling, caching, observability, database design and optional RBAC, and `design-frontend` (`policies/frontend-ui.md`) for web UI libraries, styling, accessibility and client boundaries.
9. New dependency, UI library, supplier, AI model or data store: ask a person first (`agent-guardrails`).

Use the simplest design that meets the numbers in the requirements. Follow the repository's existing patterns unless a decision says why not.
