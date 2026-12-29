---
name: ops-resilience
description: Prove recovery with restore drills, failover tests and load tests against the quality targets. Use before a first release, after a change to data or hosting, or when a drill is overdue.
---
# Resilience
Output: `ops/resilience.md`, from [template.md](template.md).

1. **Targets** come from the `NF` requirements: how much data may be lost, how fast service returns, and the expected peak. Missing? Ask (`req-clarify`), don't guess.
2. **Restore**: restore a real backup into a separate place, then check the data is complete and the app works with it. Time it. A backup that has never been restored is not proven.
3. **Failover**: stop one part at a time (instance, zone, database, supplier) and record what users see. Check that no action happens twice.
4. **Load**: run at the expected peak and then past it, to find what breaks first. Use synthetic data and stubs for suppliers.
5. **Where**: staging or a separate copy. A person must approve any drill in production, or any test that reaches a supplier's live service, in writing and with a stop switch.
6. **Record** the date, result, numbers and link, including failures. A failed drill is a finding: fix it and run it again.
7. **Repeat** at the stated interval and after a change to data, hosting or the restore steps. The release gate fails when a drill is overdue.
8. Check with `python3 scripts/check_release.py`.
