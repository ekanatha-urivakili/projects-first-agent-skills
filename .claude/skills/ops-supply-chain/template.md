# Supply chain

## Checks
A check that doesn't apply has a line `N/A container scan: reason` instead of a row.

| Check | Tool or command | Runs on | Blocks a release | Owner |
|---|---|---|---|---|
| code scan | <fill: tool> | <fill: every pull request> | yes | <fill: team> |
| dependency scan | <fill: tool> | <fill: every pull request and nightly> | yes | <fill: team> |
| secret scan | <fill: tool> | <fill: before commit and every pull request> | yes | <fill: team> |
| container scan | <fill: tool> | <fill: every build> | yes | <fill: team> |
| sbom | <fill: tool, format, where it is kept> | <fill: every release build> | yes | <fill: team> |
| signed build | <fill: tool, and where the signature is verified> | <fill: every release build> | yes | <fill: team> |

## Handling a finding
<fill: time to fix by severity, who may accept a risk, how long an exception lasts>
