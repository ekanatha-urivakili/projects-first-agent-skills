# Supply chain

The tools are examples. Use the ones your team already has.

## Checks
| Check | Tool or command | Runs on | Blocks a release | Owner |
|---|---|---|---|---|
| code scan | CodeQL | every pull request | yes | security team |
| dependency scan | OSV-Scanner on every lock file | every pull request and nightly | yes | security team |
| secret scan | gitleaks | before commit and every pull request | yes | security team |
| container scan | Trivy | every image, and nightly on images in production | yes | platform team |
| sbom | Syft, SPDX JSON, kept with the image | every image from `main` | yes | platform team |
| signed build | cosign, verified by the cluster before an image starts | every image from `main` | yes | platform team |

## Handling a finding
Critical: 2 days. High: 7 days. Medium: 30 days. The security lead may accept a risk for at most 30 days, in a ticket with the reason. The chief compliance officer also signs if customer data is involved.
