# 04 Deployment: multi-broker analysis

## Environments
| | Local | Test | Staging | Production |
|---|---|---|---|---|
| Brokers | Stubs | Stubs | Alpaca paper, team account; stubs for the others | Alpaca paper; the others off |
| AI provider | Stub with saved answers | Stub | Real, 5 USD a day | Real, 50 USD a day for each region |
| Regions | One | EU and US | EU and US | EU and US |
| Data | Invented | Invented | Invented | Real |
| Who deploys | You | Pipeline, on merge | Pipeline, after a person approves | Pipeline, after the release gate and a person |

Details and access rules: `ops/environments.md` and `ops/infrastructure.md`.

## Variables
| Variable | Secret | Default | Purpose |
|---|---|---|---|
| `DATA_REGION` | no | none | `EU` or `US`. The service doesn't start without it (CR-2) |
| `CREDENTIAL_KMS_KEY_ID` | no | none | This region's key for broker credentials (SR-2) |
| `DATABASE_URL` | yes | none | This region's PostgreSQL |
| `ORDERS_ENABLED` | no | `false` | Stops all orders (RR-4) |
| `ALPACA_ENABLED` | no | `false` | Stops this broker (RR-4) |
| `ALPACA_CLIENT_ID` | no | none | Alpaca Connect app id |
| `ALPACA_CLIENT_SECRET` | yes | none | Alpaca Connect app secret |
| `ALPACA_LIVE_APPROVED` | no | `false` | Live trading, needs BR-3 |
| `IBKR_APPROVED` | no | `false` | Interactive Brokers, needs BR-3 |
| `IBKR_CONSUMER_KEY` | yes | none | OAuth 1.0a key Interactive Brokers gives after approval |
| `IBKR_MAX_PER_SECOND` | no | `8` | Below the limit of 10 for each session (IR-1) |
| `T212_CONSENT_ON_FILE` | no | `false` | Trading 212, needs BR-3 |
| `AI_SUMMARY_ENABLED` | no | `false` | Stops AI summaries (RR-4) |
| `AI_API_KEY` | yes | none | AI provider key |
| `AI_DAILY_LIMIT_USD` | no | `50` | Summaries stop for the day here (NF-3) |

## Rollout and rollback
Migrations only add. Deploy the US region first, watch for a day, then the EU. To roll back, turn off the switch for the part that fails, then deploy the previous image. Orders in UNKNOWN keep being looked up.
