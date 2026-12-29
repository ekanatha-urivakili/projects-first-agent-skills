---
name: ops-infrastructure
description: Review infrastructure as code before it is applied - plan, least privilege, policy checks, cost change, state and scaling limits. Use for Terraform, Pulumi, CloudFormation, Kubernetes or similar changes.
---
# Infrastructure as code
Output: `ops/infrastructure.md`, from [template.md](template.md), and a review of each change.

1. **Plan before apply**: run the plan or diff with read-only access. An agent never applies, destroys or imports. A person approves the exact plan, and the pipeline applies that one.
2. **Read the whole plan** and report:
   - Anything deleted or **replaced**: a replaced database or disk loses its data. Major until a person has seen a tested backup.
   - Anything newly public: storage, ports, load balancers, admin pages.
   - Permissions: name each `*`, each admin role and each long-lived key. Give the smallest set that works.
   - Encryption, logging, backups or deletion protection turned off.
3. **Policy check**: write the rules that matter as an automatic check, so they don't depend on a reviewer noticing.
4. **Cost**: estimate the monthly change with the price source and date (`agent-grounding`), and compare it with the ceiling in `requirements/05-nfr.md`. A person approves an increase.
5. **State** can contain secrets: keep it remote, encrypted, locked and backed up, with few readers. Never commit or print it.
6. **Limits**: every autoscaler has a maximum. Set capacity and cost alerts below it.
7. **Rollback**: say what can't be undone by applying the old code.
8. Infrastructure code is product code, so both gates apply. Check the document with `python3 scripts/check_release.py`.
