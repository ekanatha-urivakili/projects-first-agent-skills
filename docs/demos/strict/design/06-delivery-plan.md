# 06 Delivery plan: multi-broker analysis

Each phase only runs tests for parts that exist by then. The first release is made after PH-4.

- [PH-1] Phase: Regional store, log, customer move and broker adapters (trace: DC-5, DC-6, US-4, CR-2, IR-1, RR-2, SR-2)
  Exit: TC-1, TC-2, TC-3, TC-4 and TC-5 pass, checked with `python3 scripts/check_evidence.py --phase PH-1 --report test-results.xml`.
  Rollback: Switch customers back to the old database, one flag. Possible until the old copy is deleted 30 days later.
- [PH-2] Phase: Portfolio, risk and confirmed orders (trace: DC-1, DC-2, DC-3, US-1, US-2, CR-1, LR-1, RR-1, RR-3, RR-4, SR-1, NF-1, NF-2)
  Exit: TC-6, TC-7, TC-8, TC-9, TC-10 and TC-11 pass, checked with `python3 scripts/check_evidence.py --phase PH-2 --report test-results.xml`.
  Rollback: Set `ORDERS_ENABLED=false`, deploy the previous image, keep looking up UNKNOWN orders. An accepted order can't be undone here.
- [PH-3] Phase: Filing summaries (trace: DC-4, US-3, IR-2, LR-2, SR-3, NF-3)
  Exit: TC-12, TC-13, TC-14, TC-15 and TC-16 pass, checked with `python3 scripts/check_evidence.py --phase PH-3 --report test-results.xml`.
  Rollback: Set `AI_SUMMARY_ENABLED=false`. The filing list keeps working.
- [PH-4] Phase: Recovery and operations files (trace: DC-6, NF-4)
  Exit: TC-17 passes, checked with `python3 scripts/check_evidence.py --phase PH-4 --report test-results.xml`, and `python3 scripts/check_release.py` finds nothing wrong in `ops/`.
  Rollback: None needed: this phase adds no customer feature.
