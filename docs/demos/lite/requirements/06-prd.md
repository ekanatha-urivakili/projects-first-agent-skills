# 06 PRD: Trading 212 watchlist

- [US-1] Must: As the account owner I refresh the dashboard and see each holding's share and unrealised loss, with the time of the snapshot (source: T212-101, trace: BR-1, RR-1, RR-2, SR-1)
  AC: Given a valid session token and stored API credentials, when I call `GET /api/v1/portfolio/summary`, then I get 200 within 10 seconds with each holding's share, unrealised loss in percent, `captured_at`, `real_time: false` and `stale: false`, and the shares add up to 100% within 0.01.
  AC: Given Trading 212 answers 429, when I refresh, then I get 200 with the last snapshot, its original `captured_at` and `stale: true`, and the app doesn't call again before the time in `x-ratelimit-reset`.
  AC: Given Trading 212 can't be reached and there is no earlier snapshot, when I refresh, then I get 503 and no made-up numbers.
- [US-2] Must: As the account owner I see which holdings have lost more than a limit I choose, and decide myself what to do (source: T212-101, trace: BR-1, BR-2, RR-1, SR-2)
  AC: Given a limit of 8 and a holding bought for 1,000 that is now worth 900, when I call `GET /api/v1/portfolio/alerts?loss_limit_pct=8`, then the holding is listed with a loss of 10.00 and no request other than an allowed GET is sent to Trading 212.
  AC: Given a limit that is not a number from 0 to 100, when I call the endpoint, then I get 400.
  AC: Given a missing or wrong session token, when I call either endpoint, then I get 401 and no portfolio data.
