#!/usr/bin/env python3
"""Print a traceability matrix and a one-page status, made from the files you already have.

  --matrix        only the matrix: requirement, component, test, result, phase
  --status        only the status page: scope, progress, risks, cost, decisions waiting
  --report FILE   a JUnit XML report. Repeat it for several test runs
  --check         also fail if any Must has no passing test (needs --report)

It writes nothing: send the output to a file or a CI job summary. Don't edit or commit a
copy, because it goes out of date. Results come from the reports it is given.
"""
import pathlib
import re
import sys

import check_design as design
import check_evidence as evidence
import check_requirements as requirements

OPEN_QUESTION = re.compile(r"- \[(Q-\d+)\] ((?:non-)?blocking): *(.*)")
COST = re.compile(r"\b(?:costs?|budget|price|spend(?:ing)?)\b", re.I)
SHOWN = 5


def number(key):
    prefix, _, digits = key.partition("-")
    return prefix, int(digits)


def short(text):
    """The sentence without its priority, source and trace."""
    text = re.sub(r"^\w+: ", "", text)
    return re.split(r"\s*\((?:source|trace|evidence):", text)[0].strip()


def priority(item):
    return item["text"].partition(":")[0]


class Project:
    def __init__(self, folder, required_folder, reports):
        self.folder, self.required_folder = folder, required_folder
        self.required, self.errors = requirements.structure(required_folder)
        self.items, _, errors = design.structure(folder, self.required)
        self.errors += errors
        results = {}
        for path in reports:
            found, problems = evidence.read_report(path)
            self.errors += problems
            for key, outcomes in found.items():
                results.setdefault(key, set()).update(outcomes)
        manual = evidence.manual_tests(folder)
        self.tests = {
            key: "failed" if state == "failed" else "passed" if state == "passed" else "not proven"
            for key in self.items
            if key.startswith("TC-")
            for state in (evidence.outcome(key, results, *manual),)
        }

    def tracing(self, prefix, key):
        return sorted(
            (k for k, item in self.items.items() if k.startswith(prefix) and key in item["traces"]),
            key=number,
        )

    def result(self, key):
        """A requirement passes only when every test planned for it passed."""
        states = {self.tests[t] for t in self.tracing("TC-", key)}
        if not states:
            return "no test"
        return next(s for s in ("failed", "not proven", "passed") if s in states)

    def in_scope(self):
        # A BR is proven by the requirements that trace to it, not by a test of its own.
        return sorted(
            (k for k, item in self.required.items()
             if not k.startswith("BR-") and priority(item) != "Wont"),
            key=number,
        )

    def unproven_musts(self):
        return [
            (key, self.result(key)) for key in self.in_scope()
            if priority(self.required[key]) == "Must" and self.result(key) != "passed"
        ]


def matrix(project):
    lines = [
        "# Traceability matrix", "",
        "| Requirement | Priority | What | Components | Tests | Phase | Result |",
        "|---|---|---|---|---|---|---|",
    ]
    for key in project.in_scope():
        item = project.required[key]
        tests = [f"{t} {project.tests[t]}" for t in project.tracing("TC-", key)]
        cells = [
            key, priority(item), short(item["text"]),
            ", ".join(project.tracing("DC-", key)) or "none",
            ", ".join(tests) or "none",
            ", ".join(project.tracing("PH-", key)) or "none",
            project.result(key),
        ]
        lines.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    return lines


def bullets(lines, empty):
    return [f"- {line}" for line in lines] or [f"- {empty}"]


def shorten(lines):
    extra = len(lines) - SHOWN
    return lines if extra <= 0 else lines[:SHOWN] + [f"and {extra} more in the matrix"]


def status(project):
    required, items = project.required, project.items
    confirmed = not requirements.confirmation(project.required_folder, items=required)
    agreed = project.folder.exists() and not design.agreement(project.folder)
    stories = {
        wanted: [
            f"{k}: {short(required[k]['text'])}" for k in sorted(required, key=number)
            if k.startswith("US-") and priority(required[k]) == wanted
        ]
        for wanted in ("Must", "Wont")
    }
    phases = []
    for key in sorted((k for k in items if k.startswith("PH-")), key=number):
        planned = evidence.planned_tests(items[key])
        passed = sum(project.tests.get(t) == "passed" for t in planned)
        phases.append(f"{key}: {short(items[key]['text'])}: {passed} of {len(planned)} tests passed")
    unproven = project.unproven_musts()
    risks = [
        f"{k}: {short(required[k]['text'])} ({state})"
        for k, state in unproven if k.startswith(("RR-", "SR-", "CR-"))
    ]
    risks += [
        f"{k}: {short(items[k]['text'])} (high impact on the existing system)"
        for k in sorted(items, key=number) if k.startswith("IM-") and items[k]["kind"] == "High"
    ]
    cost = [
        f"{k}: {short(item['text'])}" for k, item in required.items()
        if k.startswith(("BR-", "NF-")) and COST.search(short(item["text"]))
    ]
    questions = project.required_folder / "open-questions.md"
    waiting = [
        f"{m[1]} ({m[2]}): {m[3]}"
        for line in (requirements.question_lines(questions) if questions.exists() else [])
        for m in (OPEN_QUESTION.match(line),) if m
    ]
    waiting.sort(key=lambda line: "(non-blocking)" in line)
    musts = sum(priority(required[k]) == "Must" for k in project.in_scope())
    return [
        "# Status", "",
        f"- Requirements: {'confirmed' if confirmed else 'not confirmed'} by a person",
        f"- Design: {'agreed' if agreed else 'not agreed'} by a person",
        f"- Proven: {musts - len(unproven)} of {musts} Must requirements have every test passing",
        "", "## Included", *bullets(stories["Must"], "No Must story yet"),
        "", "## Not included", *bullets(stories["Wont"], "Nothing recorded"),
        "", "## Progress", *bullets(phases, "No delivery phase yet"),
        "", "## Top risks", *bullets(shorten(risks), "None open in the files"),
        "", "## Cost", *bullets(cost, "No cost limit recorded"),
        "", "## Decisions waiting", *bullets(waiting, "None"),
    ]


def main(argv=None, folder=design.FOLDER, required_folder=requirements.FOLDER):
    args, reports, flags = list(sys.argv[1:] if argv is None else argv), [], set()
    while args:
        arg = args.pop(0)
        if arg == "--report" and args:
            reports.append(pathlib.Path(args.pop(0)))
        elif arg in ("--matrix", "--status", "--check"):
            flags.add(arg)
        else:
            print(f"unknown or incomplete option: {arg}", file=sys.stderr)
            return 2
    if "--check" in flags and not reports:
        print("--check needs at least one --report FILE", file=sys.stderr)
        return 2
    project = Project(folder, required_folder, reports)
    # A report made from broken files would be wrong, so say what to fix instead.
    if project.errors:
        print("\n".join(project.errors), file=sys.stderr)
        return 1
    both = not flags & {"--matrix", "--status"}
    pages = [make(project) for flag, make in (("--status", status), ("--matrix", matrix))
             if both or flag in flags]
    print("\n\n".join("\n".join(page) for page in pages))
    if "--check" not in flags:
        return 0
    problems = [f"{key} is a Must: {state}" for key, state in project.unproven_musts()]
    if not project.in_scope():
        problems.append("no requirement to check")
    if problems:
        print("\n".join(problems), file=sys.stderr)
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
