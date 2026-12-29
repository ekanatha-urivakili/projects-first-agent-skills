# 06 Delivery plan: Trading 212 watchlist

- [PH-1] Phase: Read-only client, calculator and local API (trace: DC-1, DC-2, DC-3, US-1, US-2, RR-1, RR-2, SR-1, SR-2)
  Exit: TC-1, TC-2 and TC-3 pass, checked with `python3 scripts/check_evidence.py --phase PH-1 --report test-results.xml`.
  Rollback: Stop the app, install the previous version and delete the SQLite file. If the credentials may have leaked, revoke the API key in Trading 212 first.
