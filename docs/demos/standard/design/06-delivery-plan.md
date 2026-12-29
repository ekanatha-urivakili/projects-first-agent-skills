# 06 Delivery Plan — Alpaca US Trading Analysis Engine (`standard`)

- [PH-1] Phase: Implement Alpaca Connect OAuth PKCE vault, `ALPACA_LIVE_APPROVED` feature gate, and encrypted token storage (trace: DC-3, US-1, CR-2, SR-2, IM-1, TC-2, TC-3, TC-6)
  Exit: TC-2, TC-3, TC-6 pass in JUnit XML verified by `scripts/check_evidence.py --phase PH-1`.
  Rollback: Set `ALPACA_LIVE_APPROVED=false`, disable `/api/v1/oauth/alpaca/*` routes, and revoke newly issued session tokens.
- [PH-2] Phase: Implement BOLA-guarded order confirmation API, idempotency store, immutable audit log, and accessible confirmation UI (trace: DC-1, DC-2, DC-4, US-2, CR-1, RR-1, RR-2, SR-1, NF-1, NF-2, IM-2, TC-1, TC-3, TC-4, TC-5)
  Exit: TC-1, TC-3, TC-4, TC-5 pass in JUnit XML verified by `scripts/check_evidence.py --phase PH-2` plus local Chromium screenshots/GIF.
  Rollback: Disable order-confirm route flag, retain audit table read-only, and revert `services/orders/` and `web/src/components/OrderConfirmDialog.tsx`.
