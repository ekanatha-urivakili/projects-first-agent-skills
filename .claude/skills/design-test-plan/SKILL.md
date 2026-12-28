---
name: design-test-plan
description: Plan test cases before code - unit, integration, Playwright end-to-end, regression, performance, security (OWASP) and ISO or compliance checks - each traced to a requirement. Use after design-deployment, or when asked for test cases or a test strategy.
---
# Test plan
Output: `design/05-test-plan.md` with TC ids. Start from [template.md](template.md). This plans the tests; `dev-testing` and `dev-e2e-playwright` write and run them.

1. Every Must except BR has at least one TC. Every `AC:` line has a success case and a failure case. Every High and Medium IM has a TC.
2. Test each thing at the lowest level that can prove it. Use end-to-end tests only for the journeys that matter most.

| Kind | What it proves | Always include |
|---|---|---|
| unit | One rule or function (LR) | Limits, rounding, time zones, empty, wrong and duplicate input |
| integration | Parts work together: database, queue, API contract, outside service stub | Timeout, retry, partial result, migration up and back, authorisation |
| e2e | A person can finish a journey (US) | Main path, one refusal, keyboard use, the browsers and devices in the NF lines |
| regression | What worked still works (IM) | The "must stay the same" list; run it before the change, to get a baseline |
| performance | The numbers in NF hold | Normal load, peak, sudden spike, long run; data at expected size |
| security | Each SR and RR control stops abuse | Every role against every action, another user's data, injection, limits, secrets in logs |
| compliance | Each CR has evidence | Consent, export, deletion, retention, audit trail, accessibility, AI labelling |

3. **Performance**: state load, data size, environment, duration and pass mark (p95, error rate, cost). A result without them proves nothing. Never load-test production or a supplier's live service without written permission.
4. **Security**: go through the test tables in `policies/owasp.md` for the lists that apply: Web, API, LLM and Agentic. Record each item as a TC id or a reason it does not apply. Every Must SR has a `security` test. Test only systems you are allowed to test.
5. **ISO and compliance**: use the evidence table in `policies/standards.md`. Every Must CR has a `compliance` test. Some are checks by a person: name who looks at what, and the record kept. Passing them does not make a product certified or compliant (`req-standards`).
6. **Adopted concepts**: for each caching, queue, scaling, resilience or role decision in `design/02-architecture.md`, use the test idea in `policies/system-design.md`; for a web UI, use section 3 of `policies/frontend-ui.md`.
7. For each TC give the exact expected result in `Expect:`, whether it is automated or manual, its test data, and where it runs: every change, nightly or before release.
8. Use synthetic data only.
9. A kind that does not apply gets `N/A <kind>: reason`. "No time" is not a reason.
