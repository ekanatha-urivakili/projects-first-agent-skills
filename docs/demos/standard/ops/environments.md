# Environments

## Environments
| Environment | Data | How a build gets here | Who can change it | Agent access | Credentials | Drift check |
|---|---|---|---|---|---|---|
| local | synthetic | built from source by the developer | the developer | write | own Alpaca paper app, in the developer's keychain | none, rebuilt from `main` when needed |
| test | synthetic | pipeline, on each merge to `main` | pipeline | read-only | test only, in the test vault | rebuilt on every merge |
| staging | synthetic | same image as test, after TC-1 to TC-12 pass and a person approves | pipeline | read-only | staging only, in the staging vault | daily plan of the infrastructure code, any difference alerts the platform team |
| production | real | same image as staging, after the release gate passes and a person approves | pipeline, approved by the delivery manager | none | issued to the pipeline for 15 minutes, never to a person or an agent | daily plan of the infrastructure code, any difference pages operations |

## Differences
- Staging has one small database server and production has two, so staging can't show replication delay.
- Staging uses the team's paper account. It can't show the variety of customer accounts, such as restricted ones.

## Emergency access
Two people from operations approve, access ends after 1 hour, every command is logged, and the security team reviews it the next working day.
