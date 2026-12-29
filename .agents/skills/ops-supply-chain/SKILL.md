---
name: ops-supply-chain
description: Plan code, dependency, secret and container scans, a software bill of materials (SBOM) and signed builds, and handle what they find. Use when setting up a pipeline, adding a dependency, or before a release.
---
# Supply chain
Output: `ops/supply-chain.md`, from [template.md](template.md).

1. **Read the pipeline first** and keep the tools it already has. A new tool or service is a new dependency, so a person approves it. Check its licence and what code or data it sends out (`req-integrations`).
2. **Checks**: code, dependency, secret and container scans, an SBOM, and a signed build. Give each a command, when it runs, whether it blocks a release, and an owner. A secret scan and a dependency scan always apply and always block.
3. **Pin what you use**: lock files for packages, a digest for base images, a commit for CI actions. Install from the lock file in CI.
4. **Signed build**: signing helps only if something checks the signature before deploying. Name the step that refuses an unsigned build.
5. **A finding**: check that the vulnerable part is really used, then fix, replace or limit it. Only a person accepts a risk, with a reason and an end date. Never turn a scan off or lower its level to pass.
6. **A leaked secret**: tell a person at once. Rotate it first, then remove it from the code. Deleting it from the latest commit doesn't make it safe. Never repeat the value.
7. Check with `python3 scripts/check_release.py`, and report real scan output (`agent-grounding`).
