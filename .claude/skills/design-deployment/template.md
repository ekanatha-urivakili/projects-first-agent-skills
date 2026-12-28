# Deployment and configuration

## Environments
| Environment | Purpose | Data in it | Who can reach it | Differs from production by |
|---|---|---|---|---|
| Local | Development | Synthetic | Developer | <fill: differences> |
| Staging | Release rehearsal | Synthetic | <fill: roles> | <fill: differences> |
| Production | Live use | Real | <fill: roles> | None |

## Environment variables
| Variable | Purpose | Secret | Required in | Default | Stored in | Rotation and owner | Change |
|---|---|---|---|---|---|---|---|
| `APP_LOG_LEVEL` | How much is logged | no | all | info | deployment configuration | not needed | <fill: new, changed or removed> |
| `SUPPLIER_API_KEY` | Sign in to the outside service | yes | staging, production | none | <fill: secret store> | <fill: every n days, owner> | <fill: new, changed or removed> |

## Resources and limits
| Component | Size and scaling | Timeouts and pools | Network access | Monthly cost |
|---|---|---|---|---|
| DC-1 | <fill: size, minimum, maximum> | <fill: numbers> | <fill: allowed in and out> | <fill: amount, link and date> |

## Pipeline and checks that block a release
<fill: build, tests, scans, migration check, approvals, and the workflow file for each>

## Release order
1. <fill: step, check, who does it>

## Rollout
| Stage | Who gets it | Continue when | Stop or roll back when |
|---|---|---|---|
| 1 | <fill: internal users or percentage> | <fill: number over a time> | <fill: number over a time> |

## Rollback
<fill: exact steps, time needed, who decides, what can't be undone, date of the last rehearsal>

## Monitoring
| Signal | Target | Alert when | Who acts | Requirement |
|---|---|---|---|---|
| <fill: metric> | <fill: number> | <fill: threshold and time> | <fill: owner> | NF-1 |
