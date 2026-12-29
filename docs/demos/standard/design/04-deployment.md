# 04 Deployment — Alpaca US Trading Analysis Engine (`standard`)

## Environments & rollout
- **Environments:** `dev` (Alpaca Paper only), `staging` (Alpaca Paper only), `production` (Paper enabled; Live gated behind `ALPACA_LIVE_APPROVED=true` after written commercial approval).
- **CI/CD & Observability:** Structured JSON logs with `correlation_id`, Prometheus latency histograms for `NF-1`, KMS audit trail for token decryption.

## Environment variables & secrets

| Variable | Secret | Default | Purpose |
|---|---|---|---|
| `ALPACA_CLIENT_ID` | no | `paper-client-placeholder` | Alpaca Connect OAuth application client ID |
| `ALPACA_CLIENT_SECRET` | yes | `none` | Alpaca Connect OAuth client secret (injected from Vault/KMS at runtime) |
| `TOKEN_ENCRYPTION_KMS_KEY_ID` | yes | `none` | KMS key ARN/ID used to encrypt OAuth access and refresh tokens at rest |
| `ALPACA_LIVE_APPROVED` | no | `false` | Feature gate blocking Live Alpaca endpoints until written approval is recorded |
| `DEFAULT_MAX_ORDER_NOTIONAL_USD` | no | `5000` | Default per-order notional cap in USD (`RR-1`) |
