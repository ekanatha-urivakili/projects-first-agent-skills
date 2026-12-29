# 04 Deployment — Multi-Broker EU/UK/US Trading Analysis Engine (`strict`)

## Environments & regional rollout
- **Regional clusters:** `eu-west-1` (UK/EU tenants, GDPR/UK GDPR residency) and `us-east-1` (US tenants).
- **Canary & Rollback:** Deploy to `test` -> `staging` (full regression, edge cases, QA/Perf/Security/Support/Delivery sign-offs) -> `production` (10% canary for 2 hours with automated rollback on HTTP 5xx > 0.5% or IBKR HTTP 429 spike).

## Environment variables & secrets

| Variable | Secret | Default | Purpose |
|---|---|---|---|
| `DATA_REGION` | no | `EU_WEST` | Regional cluster identifier (`EU_WEST` or `US_EAST`) for GDPR isolation (`CR-2`) |
| `KMS_KEY_ARN` | yes | `none` | Regional KMS key ARN for encrypting broker OAuth/API credentials (`SR-2`) |
| `T212_PARTNER_CONSENT_ENABLED` | no | `false` | Gates multi-user Trading 212 onboarding until written cl. 6.3 consent (`BR-3`, `IR-1`) |
| `ALPACA_CLIENT_SECRET` | yes | `none` | Alpaca Connect OAuth client secret injected from Vault (`SR-2`) |
| `ALPACA_LIVE_APPROVED` | no | `false` | Gates Alpaca Live brokerage endpoints until written approval (`BR-3`, `IR-1`) |
| `IBKR_GATEWAY_CLIENT_SECRET` | yes | `none` | Interactive Brokers OAuth/gateway secret injected from Vault (`SR-2`) |
| `IBKR_MAX_RPS_CP_GATEWAY` | no | `8` | Token-bucket cap below IBKR's 10 req/s CP Gateway limit (`IR-1`, `NF-1`) |
| `LLM_API_KEY` | yes | `none` | Zero-data-retention LLM provider key injected from Vault (`IR-2`, `SR-2`) |
| `LLM_MAX_COST_PER_BRIEF_USD` | no | `0.005` | Hard per-brief inference cost ceiling (`NF-2`) |
