---
name: dev-testing
description: Enforce test-driven verification and always-run-tests discipline after the requirements gate passes. Maps acceptance criteria and security/risk controls to automated tests.
---
# Always run tests and verify acceptance criteria

Use this skill for every code, script, or configuration change (for product code, only after `python3 scripts/check_requirements.py --gate` passes).

1. **Trace tests to requirements**:
   - If `design/05-test-plan.md` exists, implement its `TC` lines and put the TC id in the test name or tag. If you find a missing case, add it to the plan.
   - Every `US` acceptance criterion (`AC:` Given / When / Then) must have at least one automated test covering both the happy path and the failure path.
   - Every `RR` and `SR` (risk/security requirement) must have a negative or abuse-case test (e.g. unauthorised access denied, limit enforced, duplicate action prevented, invalid input rejected).
2. **Use the right kind of test**:
   - `unit` for one rule; `integration` for parts together, including timeout, retry, partial result and migration; `e2e` for a person's journey (`dev-e2e-playwright` for browsers).
   - `regression`: run it before the change to record the baseline, then after. For behaviour that has no test, write one that passes on the old code first.
   - `performance`: use the load, data size, environment and pass mark in the plan. Report the numbers beside the baseline. Run it on a test system, never on production or a supplier's live service without written permission.
   - `security`: every role against every action, another user's object, hostile input, limits, and secrets in logs, plus the items in `policies/owasp.md` that apply. Run the dependency and secret scans the repository has.
   - `compliance`: run what can be automated, such as export, deletion, retention, audit trail and accessibility. For checks by a person, record who, when and the evidence. Never mark one done yourself.
3. **Always run tests after edits**:
   - Run baseline checks or reproduce a bug with a failing test before editing when the task calls for it.
   - Run the relevant unit, integration, and repository check commands after your final edit.
   - Report the exact commands executed and their real pass/fail counts. If a test cannot run in the environment, state why clearly; never claim it passed.
4. **Never weaken tests to pass**:
   - Do not delete, skip, loosen assertions in, or mock away a failing test unless the requirement itself changed and was re-confirmed.
   - Fix the underlying defect, not the test expectation.
5. **Keep tests trustworthy**:
   - Deterministic: no dependence on wall-clock flakiness, network access, or execution order.
   - Safe data only: use synthetic fixtures, never real credentials, tokens, or personal data.
   - Fast and isolated: clean up temporary files and state after each test.
6. **Before handing off**:
   - Run repository gates (`python3 scripts/sync_skills.py --check`, `python3 scripts/check_requirements.py`, `python3 scripts/check_design.py`, and `--gate` for both checks when product code changed) alongside the test suite.
   - At the end of a phase, have the test runner write a JUnit XML report and run `python3 scripts/check_evidence.py --phase <PH> --report <file>`. It fails if a planned test failed, was skipped or never ran. A manual test needs its row under "Manual results", written by the person who did it.
   - For a traceability matrix with real results, or a status page, use `dev-evidence`.
   - Report by kind: TC ids passed, failed and not run, with the reason for each one not run.
   - Finish with `agent-self-review`.
