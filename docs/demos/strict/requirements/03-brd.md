# 03 BRD — Multi-Broker EU/UK/US Trading Analysis Engine

## Governance, costs & commercial gates
- **Commercial Gate:** Paid UK/EU/US tiers require signed Alpaca Connect commercial approval, Trading 212 written consent (cl. 6.3) before multi-user onboarding, and legal sign-off on regional disclaimers.
- **Cost Ceiling:** AI inference cost capped at <= $0.005 per generated research brief via token budget limits and response caching.

## Business requirements
- [BR-3] Must: Gate each broker adapter's live multi-user activation behind signed partner-approval records and per-region feature flags so no unapproved broker integration reaches production traffic (source: Chief Compliance Officer & Finance Lead, trace: BR-1, BR-2)
