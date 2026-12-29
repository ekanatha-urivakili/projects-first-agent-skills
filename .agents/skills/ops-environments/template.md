# Environments

## Environments
| Environment | Data | How a build gets here | Who can change it | Agent access | Credentials | Drift check |
|---|---|---|---|---|---|---|
| dev | synthetic | <fill: every merge> | <fill: team> | write | <fill: dev only, where they are stored> | <fill: how and how often> |
| staging | synthetic | <fill: same build as dev, after tests pass> | <fill: pipeline> | read-only | <fill: separate from production, where they are stored> | <fill: how and how often> |
| production | real | <fill: same build as staging, after a person approves> | <fill: pipeline, named approver> | none | <fill: short-lived, issued to the pipeline> | <fill: how and how often> |

## Differences
<fill: every way staging differs from production, and what that could hide>

## Emergency access
<fill: who can approve it, how long it lasts, where it is logged, who reviews it afterwards>
