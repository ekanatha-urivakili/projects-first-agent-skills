---
name: design-delivery-plan
description: Split a design into small delivery phases with implementation details, order, tests, exit criteria and rollback for each phase. Use after design-test-plan, or when asked for an implementation plan or phase-wise breakdown.
---
# Delivery plan
Output: `design/06-delivery-plan.md` with PH ids. Start from [template.md](template.md).

1. Each phase delivers something that works, can be released alone and can be rolled back alone. Cut by user journey, not by layer ("all the database work" is not a phase).
2. Order: baseline tests and safety controls first, then the riskiest unknown, then the rest. A phase that can spend, send, delete or publish comes after its limits, approval step and stop switch.
3. For each phase write a PH line that traces to its requirement and DC ids, then:
   - Goal, and what is left out.
   - Implementation steps in order, each with the module path, the change, the DC id and existing code to reuse.
   - Contract, data migration, configuration and environment variable changes.
   - What this phase affects (IM ids), and how old and new versions run together.
   - `Exit:` the TC ids that must pass, and any measured number.
   - `Rollback:` the step back, and what can't be undone.
4. Every Must except BR, every DC and every TC belongs to a phase.
5. Regression tests run at the exit of every phase, not only the last.
6. Give a size or a dependency, not a date, unless a person gave you the date.
7. At the end of a phase, run `python3 scripts/check_evidence.py --phase <PH> --report <file>` (`dev-testing`) and `agent-self-review`, record the real results and update later phases. Show them to a person before the next phase starts.
