---
name: dev-evidence
description: Show which requirements are proven by passing tests, and make a one-page status for stakeholders. Use at the end of a phase, before a release, or when someone asks for a traceability matrix, test evidence, progress or project status.
---
# Test evidence and status
Both pages are generated from `requirements/`, `design/` and the test reports. Never write or edit them by hand, and don't commit a copy: it goes out of date.

1. **Get a real report**: have the test runner write JUnit XML in the same run you are reporting. Put the `TC` id in each test's name (`dev-testing`). Never write or change a report by hand.
2. **Check the phase**: `python3 scripts/check_evidence.py --phase <PH> --report <file>`.
3. **Matrix**: `python3 scripts/report_status.py --matrix --report <file>` shows requirement, component, tests with results, and phase.
   - `failed`: a test failed. `not proven`: a planned test was skipped, never ran, or has no manual record. `no test`: nothing covers it.
   - Before a release, add `--check` with a report for every test run. It fails if any Must has no passing test.
4. **Status page**: `python3 scripts/report_status.py --status --report <file>` shows what is included, progress, top risks, cost limits and decisions waiting. Without `--report`, automated tests show as not proven.
5. **Tell a person what it can't show**: a passing test proves only what it checks. Say which tests are weak, which were manual, and which environment they ran in.
6. **Flaky tests**: a test that passes only when repeated is a failure. Record it with an owner and a date, fix the cause, and never delete it or retry until it passes to get a clean report.

Sending the page to anyone, or posting it, needs a person's approval (`agent-guardrails`).
