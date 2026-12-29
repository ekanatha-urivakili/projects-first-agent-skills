# 06 PRD — Trading 212 Portfolio & Risk Watchlist

## Prioritised user stories
- [US-1] Must: Sync open positions and cash summary from Trading 212 Invest/ISA via read-only GET endpoints and return sector weights plus unrealized drawdown with snapshot timestamp (source: Jira T212-101, trace: BR-1, RR-1, RR-2)
  AC: Given a valid owner session token and configured Trading 212 read-only API key, when the owner requests `GET /api/v1/portfolio/summary`, then the service fetches only allowlisted Trading 212 GET endpoints, returns sector weights, drawdown percentage, and `data_delayed: true` with an ISO-8601 `captured_at` timestamp within 10 seconds.
  AC: Given a Trading 212 HTTP 429 rate-limit response, when the owner triggers a refresh, then the service returns HTTP 429 with `Retry-After` and serves the last cached snapshot without crashing.
- [US-2] Must: Generate local drawdown alert records when any holding drops below the owner-configured percentage threshold without placing or staging any broker order (source: Jira T212-101, trace: BR-1, BR-2, RR-1)
  AC: Given a holding with unrealized drawdown exceeding the configured threshold (e.g. -8%), when the summary refreshes, then an alert is recorded with `action_mode: "manual_review_only"` and zero HTTP POST/PUT/DELETE calls are made to Trading 212.
  AC: Given an unauthenticated request or missing bearer token on `GET /api/v1/portfolio/alerts`, when called, then the API returns HTTP 401 Unauthorized and exposes zero portfolio data or API keys.
