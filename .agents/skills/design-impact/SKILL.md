---
name: design-impact
description: Work out how confirmed requirements fit into the existing system, what they affect, and which side effects to plan for. Use before architecture on any change to an existing codebase, API, database or deployment.
---
# Impact on the existing system
Output: `design/01-impact.md` with IM ids. Start from [template.md](template.md).

1. **Map what exists.** Read the code, configuration, migrations, workflows and tests. List components, entry points, data stores, scheduled jobs, outside services and who calls whom, each with `path:line`. Don't describe a part you have not opened.
2. **Place each requirement.** For every Must: what does this today, and is the fit reuse, extend, replace or new? Prefer reuse (`dev-code-reuse`). Name anything that conflicts with how the system works now.
3. **Follow the effect outwards.** Search for every caller and reader of what will change, including ones outside this repository. Cover:
   - Interfaces: API, event, file and command contracts; old clients still in use.
   - Data: schema, existing rows, volume, reports, exports, caches, search indexes, backups, retention.
   - Behaviour: defaults, ordering, time zones, permissions, error messages, notifications.
   - Running it: load, cost, rate limits, timeouts, queues, jobs, alerts, dashboards.
   - Security and privacy: new entry points, wider access, new personal data or a new place it goes.
   - People: support, training, documentation, other teams.
4. **Look for side effects that hide**: retries that repeat an action, old and new versions running at the same time, partly finished migrations, stale caches, clock and ordering assumptions, one shared resource slowing others.
5. Write one IM line per effect: `High` can harm people, money, data or availability; `Medium` breaks a user or another team; `Low` is noticed but harmless. Say how it is prevented or detected.
6. Every High and Medium needs a test in `05-test-plan.md`. A High that can't be reversed needs a person's decision first (`agent-guardrails`).
7. List what must stay the same. That list becomes the regression tests.

Nothing exists yet? Write `N/A impact: new product, no existing system` and list only outside services and people affected.
