#!/usr/bin/env python3
"""Check the design files against the confirmed requirements.

No option:     lines, IDs, traces and environment variables of whatever exists.
--gate:        also the requirements gate, every file present, every Must
               delivered and tested, diagrams, nothing left to fill, review PASS.
--fingerprint: print the value that ties the review to the requirements now.
"""
import hashlib
import pathlib
import re
import sys

import check_requirements as requirements

FOLDER = pathlib.Path(__file__).resolve().parent.parent / "design"
NEEDED = [
    "01-impact",
    "02-architecture",
    "03-data-model",
    "04-deployment",
    "05-test-plan",
    "06-delivery-plan",
    "07-design-review",
]
TEST_KINDS = (
    "unit",
    "integration",
    "e2e",
    "regression",
    "performance",
    "security",
    "compliance",
)
KINDS = {
    "IM": ("High", "Medium", "Low"),
    "DC": ("New", "Changed", "Reused"),
    "TC": TEST_KINDS,
    "PH": ("Phase",),
}
# Indented lines an item must have.
DETAILS = {"TC": ("Expect",), "PH": ("Exit", "Rollback")}
TOPICS = ("impact", "sequence", "erd", "env") + TEST_KINDS
LINE = re.compile(r"^- \[((?:IM|DC|TC|PH)-\d+)\] (.*)$")
OPTIONS = {"--gate", "--fingerprint"}
ID_RE = re.compile(r"\b[A-Z]{2}-\d+\b")
EVIDENCE_RE = re.compile(r"\bevidence:\s*[^,)\s]")
NOT_APPLICABLE = re.compile(r"^N/A\s+([\w-]+)\s*(?::\s*(.*))?$")
FENCE = re.compile(r"^\s*(```|~~~)")
VARIABLE = re.compile(r"[A-Z][A-Z0-9_]*")


def fingerprint(folder=requirements.FOLDER):
    """Identify the content of the confirmed requirement files."""
    total = hashlib.sha256()
    for name in requirements.CONFIRMED:
        path = folder / name
        total.update(name.encode())
        total.update((requirements.digest(path) if path.exists() else "").encode())
    return total.hexdigest()[:16]


def prose(path):
    """Yield numbered lines outside code blocks."""
    fence = None
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        mark = FENCE.match(line)
        if mark and fence in (None, mark.group(1)):
            fence = None if fence else mark.group(1)
        elif fence is None:
            yield number, line


def variables(path):
    """Check the environment variable table. Return its size and any errors."""
    names, errors, header = set(), [], None
    for number, line in prose(path):
        stripped = line.lstrip()
        if not stripped.startswith("|"):
            header = None
            continue
        cells = [cell.strip().strip("`") for cell in stripped.strip().strip("|").split("|")]
        if cells[0].lower() == "variable":
            header = [cell.lower() for cell in cells]
            errors += [
                f"{path.name}:{number} variable table has no {column} column"
                for column in ("Secret", "Default")
                if column.lower() not in header
            ]
            continue
        if header is None or all(not cell.strip("-: ") for cell in cells):
            continue
        name, row = cells[0], dict(zip(header, cells))
        where = f"{path.name}:{number} {name}"
        if not VARIABLE.fullmatch(name):
            errors.append(f"{where} is not a valid variable name")
        if name in names:
            errors.append(f"{where} is listed twice")
        names.add(name)
        secret = row.get("secret", "").lower()
        if secret not in ("yes", "no"):
            errors.append(f"{where} must say yes or no under Secret")
        # Never print the value: it could be a real secret.
        if secret == "yes" and row.get("default", "").lower() != "none":
            errors.append(f"{where} is a secret, so Default must be none")
    return len(names), errors


def structure(folder, required):
    """Read design items, N/A topics and errors. `required` holds requirement items."""
    items, skipped, errors = {}, set(), []
    for path in sorted(folder.glob("0[1-6]*.md")):
        current = None
        for number, line in prose(path):
            where = f"{path.name}:{number}"
            match = LINE.match(line)
            if match:
                current, text = match.groups()
                if current in items:
                    errors.append(f"{where} duplicate {current}")
                items[current] = {"text": text, "where": where, "details": {}}
                continue
            if requirements.ITEM_LIKE.match(line):
                errors.append(f"{where} not a valid design line")
                current = None
                continue
            reason = NOT_APPLICABLE.match(line)
            if reason:
                current = None
                topic, why = reason.groups()
                if topic not in TOPICS:
                    errors.append(f"{where} unknown N/A topic {topic}")
                elif not (why or "").strip():
                    errors.append(f"{where} N/A {topic} has no reason")
                else:
                    skipped.add(topic)
            elif current and line.startswith((" ", "\t")):
                item, text = items[current], line.strip()
                detail = re.match(r"(Expect|Exit|Rollback):\s*(.*)$", text)
                if detail:
                    item["details"][detail.group(1)] = detail.group(2)
                elif item["details"]:
                    last = list(item["details"])[-1]
                    item["details"][last] += " " + text
                else:
                    item["text"] += " " + text
            else:
                current = None
    for key, item in items.items():
        where, text, prefix = item["where"], item["text"], key[:2]
        kind, colon, _ = text.partition(": ")
        item["kind"] = kind
        if not colon or kind not in KINDS[prefix]:
            errors.append(f"{where} {key} must start with one of: {', '.join(KINDS[prefix])}")
        item["traces"] = (
            set(ID_RE.findall(text.split("trace:", 1)[1].split(")", 1)[0]))
            if "trace:" in text
            else set()
        )
        if not item["traces"]:
            errors.append(f"{where} {key} has no trace")
        for trace in sorted(item["traces"]):
            if trace == key:
                errors.append(f"{where} {key} cannot trace to itself")
            elif trace not in items and trace not in required:
                errors.append(f"{where} {key} traces to missing {trace}")
        if prefix == "IM" and not EVIDENCE_RE.search(text):
            errors.append(f"{where} {key} has no evidence")
        for detail in DETAILS.get(prefix, ()):
            if not item["details"].get(detail, "").strip():
                errors.append(f"{where} {key} has no {detail}: line")
    deployment = folder / "04-deployment.md"
    if deployment.exists():
        errors += variables(deployment)[1]
    return items, skipped, errors


def coverage(items, required, skipped):
    """Every Must is delivered and tested, and nothing planned is left out."""
    errors = []

    def traced(prefix, kind=None):
        return {
            trace
            for key, item in items.items()
            if key.startswith(prefix) and kind in (None, item["kind"])
            for trace in item["traces"]
        }

    tested, delivered, designed = traced("TC"), traced("PH"), traced("DC")
    for key, item in required.items():
        if key.startswith("BR-") or not item["text"].startswith("Must: "):
            continue
        if key not in delivered:
            errors.append(f"{key} is a Must that no phase delivers")
        if key not in tested:
            errors.append(f"{key} is a Must with no test case")
        if key.startswith("US-") and key not in designed:
            errors.append(f"{key} is a Must that no component serves")
        for prefix, kind in (("SR-", "security"), ("CR-", "compliance")):
            if key.startswith(prefix) and key in tested and key not in traced("TC", kind):
                errors.append(f"{key} is a Must with no {kind} test")
    run = set()
    for key, item in items.items():
        if key.startswith("PH-"):
            run |= item["traces"] | set(ID_RE.findall(item["details"].get("Exit", "")))
    for key, item in items.items():
        if key.startswith("DC-") and key not in delivered:
            errors.append(f"{item['where']} {key} is in no phase")
        if key.startswith("TC-") and key not in run:
            errors.append(f"{item['where']} {key} is not run at any phase exit")
        if key.startswith("IM-") and item["kind"] != "Low" and key not in tested:
            errors.append(f"{item['where']} {key} is {item['kind']} with no test case")
    planned = {item["kind"] for key, item in items.items() if key.startswith("TC-")}
    errors += [
        f"no {kind} test and no 'N/A {kind}: reason' line"
        for kind in TEST_KINDS
        if kind not in planned and kind not in skipped
    ]
    for prefix, topic in (("IM", "impact"), ("DC", None), ("PH", None)):
        if topic not in skipped and not any(k.startswith(prefix) for k in items):
            hint = f" and no 'N/A {topic}: reason' line" if topic else ""
            errors.append(f"no {prefix} lines{hint}")
    return errors


def ready(folder, items, skipped, required, required_folder):
    errors = [f"missing {n}.md" for n in NEEDED if not (folder / f"{n}.md").exists()]
    errors += coverage(items, required, skipped)
    texts = {
        path.name: path.read_text(encoding="utf-8")
        for path in sorted(folder.glob("0[1-7]*.md"))
    }
    for name, text in texts.items():
        for number, line in enumerate(text.splitlines(), 1):
            if "<fill:" in line:
                errors.append(f"{name}:{number} still has a <fill: ...> to replace")
            if "UNVERIFIED" in line:
                errors.append(f"{name}:{number} has an UNVERIFIED fact")
    for name, diagram, topic in (
        ("02-architecture.md", "flowchart", None),
        ("02-architecture.md", "sequenceDiagram", "sequence"),
        ("03-data-model.md", "erDiagram", "erd"),
    ):
        found = re.search(
            rf"^\s*(?:```|~~~)mermaid\b(?:[ \t]*\n(?:\s*(?:%%[^\n]*)?\n)*|\s+)\s*{diagram}\b",
            texts.get(name, ""),
            re.M,
        )
        if name in texts and topic not in skipped and not found:
            hint = f" and no 'N/A {topic}: reason' line" if topic else ""
            errors.append(f"{name} has no Mermaid {diagram}{hint}")
    deployment = folder / "04-deployment.md"
    if deployment.exists() and "env" not in skipped and not variables(deployment)[0]:
        errors.append("04-deployment.md has no variable table and no 'N/A env: reason' line")
    review_path = folder / "07-design-review.md"
    if review_path.exists():
        review_prose = "\n".join(line for _, line in prose(review_path))
        if re.findall(r"^DESIGN: (\w+)\s*$", review_prose, re.M) != ["PASS"]:
            errors.append("07-design-review.md needs exactly one verdict line: DESIGN: PASS")
        reviewed = re.findall(r"^Requirements: (\w+)\s*$", review_prose, re.M)
        if reviewed != [fingerprint(required_folder)]:
            errors.append(
                "07-design-review.md was not written for the current requirements: "
                "review the design again, then record the --fingerprint value"
            )
    return errors


def main(argv=None, folder=FOLDER, required_folder=requirements.FOLDER):
    args = sys.argv[1:] if argv is None else argv
    unknown = sorted(set(args) - OPTIONS)
    if unknown:
        print(f"unknown option: {' '.join(unknown)}", file=sys.stderr)
        return 2
    if "--fingerprint" in args:
        print(fingerprint(required_folder))
        return 0
    gate = "--gate" in args
    if not folder.exists() and not gate:
        print("OK: no design files yet")
        return 0
    required, problems = requirements.structure(required_folder)
    if gate:
        problems += requirements.before_confirmation(required, required_folder)
        problems += requirements.confirmation(required_folder)
    problems = [f"requirements: {p}" for p in problems]
    items, skipped, errors = structure(folder, required)
    problems += errors
    if gate:
        problems += ready(folder, items, skipped, required, required_folder)
    print("\n".join(problems) if problems else f"OK: {len(items)} design items")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
