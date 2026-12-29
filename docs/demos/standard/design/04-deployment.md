# 04 Deployment: Alpaca order confirmation

## Environments
| | Local | Test | Staging | Production |
|---|---|---|---|---|
| Alpaca | Stub in the test suite; your own paper account to try it by hand | Stub | Paper, team account | Paper, customer accounts |
| Data | Invented | Invented | Invented | Real |
| Build | From source | Image built once from `main` | Same image | Same image |
| Who deploys | You | Pipeline, on merge | Pipeline, after a person approves | Pipeline, after the release gate and a person |

Details and access rules: `ops/environments.md`.

## Variables
| Variable | Secret | Default | Purpose |
|---|---|---|---|
| `ALPACA_CLIENT_ID` | no | none | Alpaca Connect app id, one for each environment |
| `ALPACA_CLIENT_SECRET` | yes | none | Alpaca Connect app secret |
| `ALPACA_LIVE_APPROVED` | no | `false` | Live trading stays refused until compliance approves (CR-2) |
| `ORDER_CONFIRM_ENABLED` | no | `false` | Stop switch, read again every 30 seconds (RR-4) |
| `ORDER_CAP_USD` | no | `5000` | Default cap for one order (RR-1) |
| `TOKEN_KMS_KEY_ID` | no | none | Key that encrypts Alpaca tokens (SR-2) |
| `DATABASE_URL` | yes | none | PostgreSQL connection |

## Rollout and rollback
- The migration only adds tables, so the previous version keeps working while both run.
- Turn `ORDER_CONFIRM_ENABLED` on for staff, then 10% of customers, then everyone.
- To roll back, turn the switch off, deploy the previous image, and leave the tables and the lookup job running until no order is UNKNOWN.
