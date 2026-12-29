# 05 Test plan: Trading 212 watchlist

Automated tests use a local stub of the Trading 212 API. They never use a real key.

- [TC-1] unit: Calculator works out shares and losses, including a zero cost, a gain and a loss exactly on the limit (trace: US-1, US-2, RR-2, DC-3)
  Expect: Shares add up to 100% within 0.01; 1,000 to 900 gives 10.00; a loss equal to the limit is not listed.
- [TC-2] integration: Client sends only the two allowed GET requests, and handles 429, a timeout and no earlier snapshot (trace: US-1, RR-1, RR-2, DC-2)
  Expect: The stub sees no other method or path; every answer says `real_time: false`; 429 gives the old snapshot with `stale: true` and no call before the reset time; no snapshot gives 503.
- [TC-3] security: Endpoints refuse a missing token, a wrong token and a foreign `Host` header, and credentials never appear in logs, errors or the cache (trace: SR-1, SR-2, US-2, DC-1, DC-2)
  Expect: 401 for the token cases and 400 for the header; a search of logs, responses and the SQLite file finds neither the key nor the secret.
