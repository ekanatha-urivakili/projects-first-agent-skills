#!/usr/bin/env python3
"""Check that the planned tests of a delivery phase really passed.

  --phase PH-1 | --all    the phase, or every phase, in design/06-delivery-plan.md
  --report FILE           a JUnit XML report. Repeat it for several test runs

Put the TC id in each test's name: "TC-12 refuses another user" or test_tc_12_refuses.
A test marked manual in design/05-test-plan.md needs a row under "Manual results" instead.
It trusts the report it is given: produce it in the same CI run, not by hand.
"""
import pathlib
import re
import sys
import xml.etree.ElementTree as ET

import check_delivery as delivery
import check_design as design

TC_IN_NAME = re.compile(r"(?<![A-Za-z0-9])TC[-_ ]?(\d+)(?!\d)", re.I)
TC_ID = re.compile(r"\bTC-\d+\b")


def read_report(path):
    """Return {TC id: set of "passed", "failed", "skipped"} and any errors."""
    try:
        data = path.read_bytes()
        # A JUnit report needs neither, and both can be used to attack the parser.
        if b"<!DOCTYPE" in data or b"<!ENTITY" in data:
            raise ValueError
        cases = list(ET.fromstring(data).iter("testcase"))
    except (OSError, ValueError, ET.ParseError):
        return {}, [f"{path.name} is not a readable JUnit report"]
    if not cases:
        return {}, [f"{path.name} has no tests in it"]
    results = {}
    for case in cases:
        if case.find("failure") is not None or case.find("error") is not None:
            outcome = "failed"
        elif case.find("skipped") is not None:
            outcome = "skipped"
        else:
            outcome = "passed"
        for number in TC_IN_NAME.findall(f"{case.get('classname', '')} {case.get('name', '')}"):
            results.setdefault(f"TC-{int(number)}", set()).add(outcome)
    return results, []


def manual_tests(folder):
    """Ids of the manual tests, and those with a complete passing record."""
    path = folder / "05-test-plan.md"
    if not path.exists():
        return set(), set()
    manual, recorded = set(), set()
    for header, row in delivery.tables(line for _, line in design.prose(path)):
        ids = TC_ID.findall(row.get("test", ""))
        if row.get("automated or manual", "").lower() == "manual":
            manual.update(ids)
        if "checked by" in header and (
            row.get("result", "").lower() == "passed"
            and row.get("checked by")
            and row.get("evidence")
            and delivery.DATE.fullmatch(row.get("date", ""))
        ):
            recorded.update(ids)
    return manual, recorded


def check(folder, phase, reports):
    items, _, _ = design.structure(folder, {})
    phases = {
        key: item for key, item in items.items()
        if key.startswith("PH-") and phase in (None, key)
    }
    if not phases:
        return 0, [f"{phase or 'no phase'} is not in 06-delivery-plan.md"]
    planned = set()
    for item in phases.values():
        planned |= {t for t in item["traces"] if t.startswith("TC-")}
        planned |= set(TC_ID.findall(item["details"].get("Exit", "")))
    errors, results = [], {}
    if not planned:
        errors.append(f"{phase or 'the plan'} names no test")
    for path in reports:
        found, problems = read_report(path)
        errors += problems
        for key, outcomes in found.items():
            results.setdefault(key, set()).update(outcomes)
    manual, recorded = manual_tests(folder)
    for key in sorted(planned, key=lambda k: int(k[3:])):
        outcomes = results.get(key, set())
        if "failed" in outcomes:
            errors.append(f"{key} failed")
        elif key in manual:
            if key not in recorded:
                errors.append(
                    f"{key} is manual and has no passed row with date, checked by and "
                    "evidence under 'Manual results' in 05-test-plan.md"
                )
        elif "passed" not in outcomes:
            errors.append(f"{key} has no passing test in the reports")
    return len(planned), errors


def main(argv=None, folder=design.FOLDER):
    args = sys.argv[1:] if argv is None else argv
    phase, every, reports, err, i = None, False, [], None, 0
    while i < len(args) and not err:
        if args[i] == "--all":
            every = True
            i += 1
        elif args[i] in ("--phase", "--report") and i + 1 < len(args):
            if args[i] == "--phase":
                phase = args[i + 1]
            else:
                reports.append(pathlib.Path(args[i + 1]))
            i += 2
        else:
            err = f"unknown or incomplete option: {args[i]}"
    if not err and (every == bool(phase) or not reports):
        err = "use --phase PH-n or --all, and at least one --report FILE"
    if err:
        print(err, file=sys.stderr)
        return 2
    count, problems = check(folder, phase, reports)
    print("\n".join(problems) if problems else f"OK: {count} planned tests passed")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
