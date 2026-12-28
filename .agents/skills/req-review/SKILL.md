---
name: req-review
description: Review all requirements for gaps, conflicts, traceability and unverified facts before confirmation, and record PASS or FAIL.
---
# Readiness review
1. Run `python3 scripts/check_requirements.py` and fix every line it prints.
2. Check by reading: files that conflict; every Must is testable; every BR has a story or a stated reason;
   every feature has a status per country and per supplier; every worst-case loss has a bound;
   no `UNVERIFIED` fact holds up a Must; no technology or design has slipped in.
3. Give each finding a severity from `agent-self-review`. Fix every Major, High and Medium, then review again. If a fix is a person's choice, ask with req-clarify.
4. Write `requirements/07-readiness-review.md`: findings with severity, file and ID, then one verdict on its own line,
   `GATE: PASS` or `GATE: FAIL`. Any script error, blocking question or open Major, High or Medium finding means FAIL.
5. After a PASS, use req-confirm. Architecture starts only when the `--gate` check passes, with `design-start`.
