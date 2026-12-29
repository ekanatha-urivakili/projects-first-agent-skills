# 06 Delivery Plan — Trading 212 Portfolio & Risk Watchlist (`lite`)

- [PH-1] Phase: Build local read-only Trading 212 adapter, drawdown analyser, and 127.0.0.1 authenticated API server (trace: DC-1, DC-2, DC-3, US-1, US-2, RR-1, RR-2, SR-1, SR-2, TC-1, TC-2, TC-3)
  Exit: TC-1, TC-2, TC-3 pass in JUnit XML verified by `scripts/check_evidence.py --phase PH-1`.
  Rollback: Stop local server process, revoke local session token, and revert `src/` commits.
