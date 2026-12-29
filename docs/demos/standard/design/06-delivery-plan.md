# 06 Delivery plan: Alpaca order confirmation

Each phase only runs tests for parts that exist by then.

- [PH-1] Phase: Connect an Alpaca paper account (trace: DC-3, US-1, CR-2, SR-2)
  Exit: TC-1, TC-2, TC-3 and TC-4 pass, checked with `python3 scripts/check_evidence.py --phase PH-1 --report test-results.xml`.
  Rollback: Deploy the previous image. Ask connected traders to remove the app at Alpaca, then delete the stored tokens.
- [PH-2] Phase: Prepare and confirm an order (trace: DC-1, DC-2, DC-4, DC-5, US-2, US-3, CR-1, RR-1, RR-2, RR-3, RR-4, SR-1, NF-1, NF-2)
  Exit: TC-5, TC-6, TC-7, TC-8, TC-9, TC-10, TC-11 and TC-12 pass, checked with `python3 scripts/check_evidence.py --phase PH-2 --report test-results.xml`.
  Rollback: Set `ORDER_CONFIRM_ENABLED=false`, deploy the previous image, keep the tables, and leave the lookup job running until no order is UNKNOWN. An order Alpaca accepted can't be undone here; the trader cancels it at Alpaca.
