---
name: design-deployment
description: Define deployment configuration, environments, environment variables, secrets, CI/CD, rollout, monitoring and rollback for a planned change. Use after design-architecture and before release work.
---
# Deployment and configuration
Output: `design/04-deployment.md`. Start from [template.md](template.md).

1. Read what the repository already uses: workflows, containers, infrastructure code, hosting configuration, feature flags. Extend it; don't add a second way to deploy.
2. **Environments**: local, test, staging, production or whatever really exists. Say how they differ, what data each holds, and who can reach it. No real personal data outside production.
3. **Environment variables**: list every one the change adds, changes or removes, in the table.
   - Secrets show `Default` as `none` and name where they are stored. Never write the value.
   - The app checks required variables at start and stops with the variable's name, never its value.
   - Variables sent to a browser or mobile app are public. They are never secret.
   - Keep an `env.example` file with names and safe examples. This kit ignores `.env` and `.env.*`.
   - State who rotates each secret, how often, and how to rotate without downtime.
4. **Resources and limits**: size, scaling, timeouts, connection pools, network access and monthly cost against the ceiling in `requirements/05-nfr.md`.
5. **Pipeline**: build once and promote the same build. List the checks that block a release: tests, dependency and secret scan, migration check, approvals.
6. **Order of release**: migration, backend, workers, frontend, flag. Say which orders are unsafe.
7. **Rollout**: start small or behind a flag that is off. Give numbers that mean continue, stop or roll back.
8. **Rollback**: exact steps, time needed, who decides, and what can't be undone. Rehearse it in staging, and prove that a backup restores.
9. **Watching it (observability)**: health and readiness probes, structured logs (no secrets or unnecessary PII), RED/USE metrics, correlation/trace IDs, queue/DLQ depth, alerts and an owner, tied to the NF targets (`policies/system-design.md`).

Deploying to production, changing permissions and spending money each need a person's approval (`agent-guardrails`). This skill plans the release; it does not perform it.
