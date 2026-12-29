---
name: design-review
description: Review impact, architecture, data, deployment, test and delivery plans against the confirmed requirements before code, and record PASS or FAIL. Use when design files are finished or after confirmed requirements change.
---
# Design review
1. Run `python3 scripts/check_requirements.py --gate` and `python3 scripts/check_design.py`. Fix every line they print.
2. Check by reading:
   - **Fits**: open the files cited as evidence. Do they say what the design claims? Is a caller, job, report or client missing?
   - **Agrees**: names, fields, states and errors are the same in the HLD, LLD, sequence diagrams, ERD and environment table.
   - **Fails safely**: timeout, duplicate, partial result, old and new versions together, half-finished migration, supplier outage.
   - **Secure**: each entry point has a server-side permission check, input limits and a test; every applicable OWASP item has a row.
   - **Lawful**: personal data, retention and suppliers match `requirements/04-compliance.md` and `04-integrations.md`.
   - **Runs**: every variable has a home and an owner; rollback is possible at each phase; cost is under the ceiling.
   - **Testable**: each `Expect:` could fail. Performance tests name load, data and pass mark.
   - **Not too much**: nothing is built that no requirement asks for; every adopted system design concept (caching, queues, sharding, RBAC, new UI library) has a concrete bottleneck or requirement behind it (`policies/system-design.md`, `policies/frontend-ui.md`).
3. Write `design/07-design-review.md`:
   - Findings, most serious first: `severity | file and ID | what goes wrong | fix`, with the severities in `agent-self-review`. Fix every Major, High and Medium, then review again.
   - `Requirements: <fingerprint>` on its own line. `python3 scripts/check_design.py --fingerprint` prints it. It ties this review to the requirements as they are now, so record it only after reading them.
   - One verdict on its own line, `DESIGN: PASS` or `DESIGN: FAIL`. A script error or an open Major, High or Medium finding means FAIL.
4. Show a person the diagrams, the High effects, the decisions, the phases and what can't be undone. If they agree, ask them to run `python3 scripts/confirm_design.py` in their own terminal. Never run it for them or write `design/confirmation.json`. "Looks good" in chat is not the agreement.
5. Check with `python3 scripts/check_design.py --gate`. Merge the confirmation in its own pull request, before the code.
6. When requirements change, the fingerprint no longer matches: run design-impact on the difference, update the files, review again and ask for a new agreement. Any design edit needs a new agreement, except new rows in the Results, Performance baseline and Manual results tables.
