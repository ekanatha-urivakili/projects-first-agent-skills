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
        # Decode strictly as UTF-8 so UTF-16/UTF-32 cannot smuggle DTD/entity declarations.
        text = path.read_bytes().decode("utf-8-sig")
        # A JUnit report needs neither, and both can be used to attack the parser.
        if re.search(r"<!(?:DOCTYPE|ENTITY)\b", text, re.I):
            raise ValueError
        cases = list(ET.fromstring(text).iter("testcase"))
    except (OSError, UnicodeDecodeError, ValueError, ET.ParseError):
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


def _clean_value(value):
    return bool(value) and "<fill:" not in value and "UNVERIFIED" not in value


def manual_tests(folder):
    """Ids of the manual tests, those with a complete passing record, and any that failed."""
    path = folder / "05-test-plan.md"
    if not path.exists():
        return set(), set(), set()
    manual, recorded, failed = set(), set(), set()
    for _, row in delivery.tables(line for _, line in design.prose(path)):
        if row.get("automated or manual", "").lower() == "manual":
            manual.update(TC_ID.findall(row.get("test", "")))
    for header, row in delivery.tables(delivery.sections(path).get("Manual results", [])):
        ids = TC_ID.findall(row.get("test", ""))
        result = row.get("result", "").lower()
        if result == "failed":
            failed.update(ids)
        elif "checked by" in header and (
            result == "passed"
            and _clean_value(row.get("checked by", ""))
            and _clean_value(row.get("evidence", ""))
            and delivery.DATE.fullmatch(row.get("date", ""))
        ):
            recorded.update(ids)
    return manual, recorded, failed


def outcome(key, results, manual, recorded, failed_manual):
    """Return "passed", "failed", "no manual record" or "not run" for one planned test."""
    outcomes = results.get(key, set())
    if "failed" in outcomes or key in failed_manual:
        return "failed"
    if key in manual:
        return "passed" if key in recorded else "no manual record"
    return "passed" if "passed" in outcomes else "not run"


def planned_tests(phase):
    """Ids of the tests a PH item names in its trace or its Exit line."""
    return {t for t in phase["traces"] if t.startswith("TC-")} | set(
        TC_ID.findall(phase["details"].get("Exit", ""))
    )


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
        planned |= planned_tests(item)
    errors, results = [], {}
    if not planned:
        errors.append(f"{phase or 'the plan'} names no test")
    for path in reports:
        found, problems = read_report(path)
        errors += problems
        for key, outcomes in found.items():
            results.setdefault(key, set()).update(outcomes)
    manual, recorded, failed_manual = manual_tests(folder)
    for key in sorted(planned, key=lambda k: int(k[3:])):
        state = outcome(key, results, manual, recorded, failed_manual)
        if state == "failed":
            errors.append(f"{key} failed")
        elif state == "no manual record":
            errors.append(
                f"{key} is manual and has no passed row with date, checked by and "
                "evidence under 'Manual results' in 05-test-plan.md"
            )
        elif state == "not run":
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
