# Environments

## Environments
| Environment | Data | How a build gets here | Who can change it | Agent access | Credentials | Drift check |
|---|---|---|---|---|---|---|
| local | synthetic | built from source by the developer | the developer | write | none, all outside services are stubs | none, rebuilt when needed |
| test | synthetic | pipeline, on each merge to `main` | pipeline | read-only | test only, in the test vault | rebuilt on every merge |
| staging | synthetic | same image as test, to both regions, after all tests pass and a person approves | pipeline | read-only | staging only, one vault for each region | plan every hour, any difference alerts the platform team |
| production | real | same image as staging, after the release gate and a person; US first, EU one day later | pipeline, approved by the delivery manager | none | issued to the pipeline for 15 minutes, separate for each region | plan every hour, any difference pages operations |

## Differences
- Staging has a tenth of the customers of production, so slow queries over large tables may not show. TC-11 runs on a copy of production's size with invented data.
- Staging uses stubs for Interactive Brokers and Trading 212. Turning either on needs a new release, tested with the real broker's test account.

## Emergency access
Two people from different teams approve. Access ends after 1 hour, covers one region, and every command is logged. The security team reviews it the next working day. An agent never gets it.
