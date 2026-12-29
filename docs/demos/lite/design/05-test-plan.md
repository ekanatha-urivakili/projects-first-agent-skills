# 05 Test Plan — Trading 212 Portfolio & Risk Watchlist (`lite`)

## Planned test cases
- [TC-1] unit: Sector concentration and drawdown evaluator flags holdings exceeding threshold with `action_mode: "manual_review_only"`, `data_delayed: true`, and ISO-8601 `captured_at` (trace: US-1, US-2, RR-2, DC-3)
  Expect: Returns accurate sector weights summing to 100%, emits alert for drawdown <= -8%, and sets `data_delayed: true`.
- [TC-2] integration: Trading 212 adapter fetches Invest/ISA positions via GET only, blocks any non-GET call, and returns HTTP 429 with `Retry-After` plus last cached snapshot on rate limit (trace: US-1, RR-1, DC-2)
  Expect: Only allowlisted GET URLs are called; attempting POST/DELETE raises ReadOnlyViolationError; HTTP 429 preserves cached snapshot.
- [TC-3] security: Unauthenticated calls to `/api/v1/portfolio/summary` and `/api/v1/portfolio/alerts` are rejected, and simulated upstream errors never leak `T212_API_KEY` in logs or HTTP responses (trace: SR-1, SR-2, US-2, DC-1, DC-2)
  Expect: Missing/invalid bearer token returns HTTP 401; error responses and captured logs contain zero occurrences of the API key string.
