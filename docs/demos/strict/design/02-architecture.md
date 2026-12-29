# 02 Architecture — Multi-Broker EU/UK/US Trading Analysis Engine (`strict`)

## Editable Draw.io High-Level Architecture Diagram
> Open directly in [draw.io / diagrams.net](https://app.diagrams.net) or VS Code Draw.io extension to edit layers, zones, and broker adapters — full `<mxfile>` XML is embedded inside the PNG.

![Strict Profile — Multi-Broker EU/UK/US Trading Analysis Engine HLD](../../diagrams/strict-multibroker-hld.drawio.png)

## High-level design (Mermaid flowchart)

```mermaid
flowchart TB
    Web["DC-1: Multi-Broker Web UI<br/>(WCAG 2.1 AA + MFA Step-Up + Regional Disclaimers)"]
    GW["DC-2: Regional API Gateway & Policy Router<br/>(EU-West / US-East BOLA + MFA + Idempotency + Notional Cap)"]
    Quant["DC-3: Deterministic Quant & VaR Engine<br/>(Decimal Arithmetic)"]
    AI["DC-4: Zero-Retention AI Research Service<br/>(Prompt Sanitiser + Advice Policy Filter + ISO 42001 Log)"]
    Router["DC-5: Broker Capability & Pacing Adapter<br/>(T212 GET-only | IBKR 8/40 rps Circuit Breaker | Alpaca OAuth)"]
    Vault["DC-6: Regional KMS Vault & Hash-Chained Audit DB<br/>(PostgreSQL EU-West / US-East)"]

    Web --> GW
    GW --> Quant
    GW --> AI
    GW --> Router
    GW --> Vault
    Router --> T212["Trading 212 Beta API (Read-Only)"]
    Router --> IBKR["Interactive Brokers Web API / CP Gateway"]
    Router --> Alpaca["Alpaca Connect & Trading API"]
    AI --> Filings["Public Regulatory Filings Only"]
```

## Order confirmation & capability guard sequence (Mermaid sequenceDiagram)

```mermaid
sequenceDiagram
    actor Trader
    participant UI as Multi-Broker Web UI (DC-1)
    participant GW as Regional Gateway (DC-2)
    participant Router as Broker Capability Adapter (DC-5)
    participant Audit as Hash-Chained Audit DB (DC-6)
    participant Broker as IBKR / Alpaca / Trading 212

    Trader->>UI: Review staged order & regional disclaimer, pass MFA step-up
    UI->>GW: POST /api/v1/orders/{id}/confirm (JWT+MFA, Idempotency-Key)
    GW->>GW: Verify tenant BOLA (SR-1), MFA claim, notional cap (RR-1)
    GW->>Router: Check broker capability_policy (IR-1)
    alt Broker is Trading 212 (read_only)
        Router-->>GW: Reject BROKER_READ_ONLY_POLICY (403)
        GW->>Audit: Append hash-chained rejection event (RR-2)
        GW-->>UI: 403 Forbidden (zero broker writes)
    else Broker is IBKR or Alpaca (human_confirmed_only)
        Router->>Router: Acquire IBKR pacing token or check ALPACA_LIVE_APPROVED
        Router->>Broker: Submit single limit order with client_order_id
        Broker-->>Router: 200 OK (broker_order_id)
        Router->>Audit: Append hash-chained confirmed order record (RR-2)
        Router-->>UI: 200 OK (confirmed order summary)
    end
```

## Components
- [DC-1] New: Accessible multi-broker React dashboard with regional FCA/ESMA/SEC disclaimers, delayed-data badges for Trading 212, and MFA step-up order confirmation modal (`web/src/features/trading/ConfirmOrderModal.tsx`) (trace: US-1, US-2, CR-1, NF-2)
- [DC-2] Changed: Regional API gateway enforcing EU-West/US-East isolation, OWASP API1 BOLA checks, MFA step-up verification, `Idempotency-Key` deduplication, and per-order notional caps (`services/gateway/order_confirm.ts`) (trace: US-1, US-2, CR-2, RR-1, SR-1, NF-1, IM-1)
- [DC-3] New: Deterministic decimal portfolio beta, sector concentration, and VaR calculator (`services/quant/risk_engine.py`) (trace: US-1, LR-1, NF-1)
- [DC-4] Changed: Zero-data-retention LLM research brief pipeline consuming public filings only, with OWASP LLM01 prompt sanitiser, post-generation advice-policy filter, token cost cap, and ISO 42001 provenance logger (`services/research/ai_brief.py`) (trace: US-3, CR-1, CR-2, IR-2, LR-1, SR-2, NF-2, IM-3)
- [DC-5] Changed: Broker capability & pacing adapter enforcing Trading 212 GET-only allowlist, IBKR token-bucket rate limiter (8 req/s CP Gateway / 40 req/s Web API) with HTTP 429 circuit breaker, and Alpaca Connect OAuth + `ALPACA_LIVE_APPROVED` flag (`services/brokers/router.py`) (trace: US-1, US-2, IR-1, RR-1, NF-1, IM-2)
- [DC-6] New: Regional KMS-encrypted credential vault and hash-chained append-only PostgreSQL audit store supporting GDPR PII erasure (`services/audit/vault_store.py`) (trace: US-1, US-2, US-3, CR-2, RR-2, SR-1, SR-2, IM-1)
