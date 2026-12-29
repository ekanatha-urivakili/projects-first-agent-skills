---
name: ops-environments
description: Set the rules for each environment - data, access, credentials, how a build is promoted, and how configuration drift is found. Use after design-deployment, when adding an environment, or when staging and production behave differently.
---
# Environments
Output: `ops/environments.md`, from [template.md](template.md). Start from `design/04-deployment.md` and what the repository and hosting really use.

1. **List what exists**, not what should. Ask about any environment you can't see.
2. **Data**: real personal data stays in production. Other environments use synthetic data.
3. **Promotion**: build once. The same build moves from dev to staging to production; nothing is rebuilt or edited on the way. A person approves the step into production.
4. **Agent access**: `none`, `read-only` or `write` for each environment. Production is never `write`: an agent never holds a credential that can change production, even when a person asks for speed. The pipeline deploys after a person approves.
5. **Credentials**: separate for each environment, so a staging leak can't reach production. Prefer short-lived ones issued to the pipeline. Write where they are stored, never the value.
6. **Drift**: say how a manual change is found, how often, and who fixes it. Put the change into code or undo it. Don't leave the difference.
7. **Differences** between staging and production: list each one and what it could hide.
8. Check with `python3 scripts/check_release.py`.

Creating an environment, changing access or rotating a credential needs a person's approval (`agent-guardrails`).
