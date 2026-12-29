# Supply chain

The tools are examples. Use the ones your team already has.

## Checks
| Check | Tool or command | Runs on | Blocks a release | Owner |
|---|---|---|---|---|
| code scan | CodeQL | every pull request | yes | orders team |
| dependency scan | `npm audit --audit-level=high` | every pull request and nightly | yes | orders team |
| secret scan | gitleaks | before commit and every pull request | yes | security team |
| container scan | Trivy | every image | yes | platform team |
| sbom | Syft, SPDX JSON, kept with the image | every image from `main` | yes | platform team |
| signed build | cosign, verified before staging and production | every image from `main` | yes | platform team |

## Handling a finding
Critical: 2 days. High: 7 days. Medium: 30 days. The security lead may accept a risk for at most 30 days, in a ticket with the reason.
