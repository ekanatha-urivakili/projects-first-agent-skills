# 05 Test plan: Alpaca order confirmation

Automated tests use an Alpaca stub that can accept, refuse, answer late, or accept and then drop the connection.

## Connect an account (PH-1)
- [TC-1] integration: OAuth start and callback with a valid, missing, used, expired and foreign `state` (trace: US-1, SR-2, DC-3)
  Expect: Only the valid one stores a token, and what is stored is encrypted; the others give 400 and store nothing.
- [TC-2] security: Alpaca tokens and the app secret never reach a browser, log or error, and only the sign-in service role can read the token table (trace: SR-2, IM-1, DC-3)
  Expect: A search of every response and log for the stub's token finds nothing; another role's query is refused.
- [TC-3] compliance: Live connections are refused while `ALPACA_LIVE_APPROVED` is false (trace: CR-2, US-1, DC-3)
  Expect: 403 and no redirect to Alpaca.
- [TC-4] regression: Existing sign-in, session refresh and sign-out (trace: IM-1, DC-3)
  Expect: The existing suite passes unchanged.

## Confirm an order (PH-2)
- [TC-5] unit: Cap and state rules, including an order exactly on the cap, an expired order and a confirmed order (trace: US-2, RR-1, RR-3, DC-2)
  Expect: 5,000.00 is allowed and 5,000.01 is refused; only STAGED can become SUBMITTING.
- [TC-6] integration: 20 confirmations at the same moment, an accepted order whose answer is lost, and a crash after sending (trace: US-2, US-3, RR-2, RR-3, IM-2, DC-2, DC-4, DC-5)
  Expect: The stub receives one order each time; the lookup ends in ACCEPTED; an order the stub never saw alerts support after 15 minutes and is not sent; every attempt has an audit row.
- [TC-7] integration: The stop switch is turned on while orders are being confirmed (trace: RR-4, US-3, DC-2, DC-5)
  Expect: Confirmations give 503 within 1 minute and nothing more is sent; lookups continue.
- [TC-8] security: Another tenant reads and confirms an order, and sends its own tenant id in the body (trace: SR-1, US-2, DC-2)
  Expect: 404, the body value is ignored, the stub receives nothing.
- [TC-9] compliance: Two traders with different holdings ask for signals, and a live order is tried (trace: CR-1, CR-2, DC-1, DC-2)
  Expect: Same signals and the same notice for both; the live order gives 403.
- [TC-10] e2e: In Chromium with a keyboard alone, a trader connects, opens a signal, checks the total and confirms; then again with no answer from the stub (trace: US-2, US-3, NF-2, CR-1, DC-1)
  Expect: At most 3 clicks from the signal, no serious accessibility problem, and the "Don't place this order again yet" message in the second run.
- [TC-11] performance: 100 requests a second for 10 minutes with a stub that answers in 50 ms (trace: NF-1, DC-2)
  Expect: 95% within 400 ms for signals and 300 ms for confirmations without the stub's time; no order sent twice.
- [TC-12] regression: The gateway still retries reads, and no longer retries changes (trace: IM-2, DC-2)
  Expect: A GET that times out is retried; a POST is sent once.
