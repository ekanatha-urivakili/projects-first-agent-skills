# 04 Compliance — Alpaca US Trading Analysis & Order Staging Engine

## Regulatory & broker-policy requirements
- [CR-1] Must: Publish signals strictly as general, non-personalised quantitative research with a visible informational disclaimer and require explicit per-order user confirmation before submitting any order to Alpaca (source: SEC publisher's exclusion & FINRA market-access notes via domains/trading/countries.md checked 2026-12-28, trace: BR-1)
- [CR-2] Must: Enforce Alpaca Connect OAuth partner approval gating via an environment-controlled feature flag so live brokerage endpoints remain disabled until written commercial approval is recorded (source: Alpaca Connect docs via domains/trading/broker-apis.md checked 2026-12-28, trace: BR-3)
