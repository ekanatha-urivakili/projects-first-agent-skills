---
name: ops-slo
description: Turn quality targets into reliability objectives, error budgets, and alerts that each have an owner and a runbook. Use after the first release plan, when alerts are noisy or missing, or when asked for SLOs or on-call.
---
# Reliability targets
Output: `ops/slo.md`, from [template.md](template.md).

1. **Start from the NF requirements**. If a target isn't in `requirements/05-nfr.md`, add it there first and have a person confirm it. Never invent a number (`req-clarify`).
2. **Measure what users notice**: did the payment work, how long did the page take. CPU and memory help find a cause; they aren't targets.
3. **Few targets**: one to three for each main journey. State the objective, the window, and exactly what counts as good.
4. **Error budget**: the failure the objective allows. 99.9% over 30 days is about 43 minutes. A person decides what stops when it is used up, usually new features until it recovers.
5. **Alerts**: page someone only when a person must act now. Every alert has an owner and a runbook that says what to check, what is safe to do, and when to escalate. Delete or fix an alert nobody acts on.
6. **Test each alert** by causing it in staging. An alert that has never fired is not proven.
7. **On-call**: link to the rota. Names and phone numbers don't belong in Git. The handover covers open incidents, risky changes and noisy alerts.
8. Check with `python3 scripts/check_release.py`.
