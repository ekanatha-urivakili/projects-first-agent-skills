#!/usr/bin/env python3
"""Check the design files against the confirmed requirements.

No option:       lines, IDs, traces and environment variables of whatever exists.
--gate:          also the requirements gate, every file present for the confirmed
                 profile, every Must delivered and tested, diagrams, nothing left
                 to fill, review PASS, and a person's agreement to these files
                 (scripts/confirm_design.py).
--fingerprint:   print the value that ties the review to the requirements now.
--min-profile P: require the confirmed profile to be at least P (lite/standard/strict).
"""
import hashlib
import json
import pathlib
import re
import sys

import check_requirements as requirements

FOLDER = pathlib.Path(__file__).resolve().parent.parent / "design"
TEST_KINDS = (
    "unit",
    "integration",
    "e2e",
    "regression",
    "performance",
    "security",
    "compliance",
)
DESIGN_PROFILES = {
    "lite": {
        "needed": [
            "02-architecture",
            "05-test-plan",
            "06-delivery-plan",
            "07-design-review",
        ],
        "test_kinds": ("unit", "integration", "security"),
        "diagrams": (("02-architecture.md", "flowchart", None),),
        "require_env": False,
        "require_im": False,
    },
    "standard": {
        "needed": [
            "01-impact",
            "02-architecture",
            "04-deployment",
            "05-test-plan",
            "06-delivery-plan",
            "07-design-review",
        ],
        "test_kinds": ("unit", "integration", "e2e", "regression", "security"),
        "diagrams": (
            ("02-architecture.md", "flowchart", None),
            ("02-architecture.md", "sequenceDiagram", "sequence"),
        ),
        "require_env": True,
        "require_im": True,
    },
    "strict": {
        "needed": [
            "01-impact",
            "02-architecture",
            "03-data-model",
            "04-deployment",
            "05-test-plan",
            "06-delivery-plan",
            "07-design-review",
        ],
        "test_kinds": TEST_KINDS,
        "diagrams": (
            ("02-architecture.md", "flowchart", None),
            ("02-architecture.md", "sequenceDiagram", "sequence"),
            ("03-data-model.md", "erDiagram", "erd"),
        ),
        "require_env": True,
        "require_im": True,
    },
}
NEEDED = DESIGN_PROFILES[requirements.DEFAULT_PROFILE]["needed"]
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
ID_RE = re.compile(r"\b[A-Z]{2}-\d+\b")
EVIDENCE_RE = re.compile(r"\bevidence:\s*[^,)\s]")
NOT_APPLICABLE = re.compile(r"^N/A\s+([\w-]+)\s*(?::\s*(.*))?$")
FENCE = re.compile(r"^\s*(```|~~~)")
VARIABLE = re.compile(r"[A-Z][A-Z0-9_]*")


def fingerprint(folder=requirements.FOLDER, profile=None):
    """Identify the content of the confirmed requirement files."""
    active = profile or requirements.active_profile(folder)
    total = hashlib.sha256()
    for name in requirements.tracked_files(folder, active):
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


def coverage(items, required, skipped, profile=requirements.DEFAULT_PROFILE):
    """Every Must is delivered and tested, and nothing planned is left out."""
    spec = DESIGN_PROFILES[profile]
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
        for kind in spec["test_kinds"]
        if kind not in planned and kind not in skipped
    ]
    required_prefixes = [("DC", None), ("PH", None)]
    if spec["require_im"]:
        required_prefixes.insert(0, ("IM", "impact"))
    for prefix, topic in required_prefixes:
        if topic not in skipped and not any(k.startswith(prefix) for k in items):
            hint = f" and no 'N/A {topic}: reason' line" if topic else ""
            errors.append(f"no {prefix} lines{hint}")
    return errors


def ready(folder, items, skipped, required, required_folder, profile=requirements.DEFAULT_PROFILE):
    spec = DESIGN_PROFILES[profile]
    errors = [
        f"missing {n}.md"
        for n in spec["needed"]
        if not (folder / f"{n}.md").exists()
    ]
    errors += coverage(items, required, skipped, profile=profile)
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
    for name, diagram, topic in spec["diagrams"]:
        found = re.search(
            rf"^\s*(?:```|~~~)mermaid\b(?:[ \t]*\n(?:\s*(?:%%[^\n]*)?\n)*|\s+)\s*{diagram}\b",
            texts.get(name, ""),
            re.M,
        )
        if name in texts and topic not in skipped and not found:
            hint = f" and no 'N/A {topic}: reason' line" if topic else ""
            errors.append(f"{name} has no Mermaid {diagram}{hint}")
    deployment = folder / "04-deployment.md"
    if (
        spec["require_env"]
        and deployment.exists()
        and "env" not in skipped
        and not variables(deployment)[0]
    ):
        errors.append("04-deployment.md has no variable table and no 'N/A env: reason' line")
    review_path = folder / "07-design-review.md"
    if review_path.exists():
        review_prose = "\n".join(line for _, line in prose(review_path))
        if re.findall(r"^DESIGN: (\w+)\s*$", review_prose, re.M) != ["PASS"]:
            errors.append("07-design-review.md needs exactly one verdict line: DESIGN: PASS")
        reviewed = re.findall(r"^Requirements: (\w+)\s*$", review_prose, re.M)
        if reviewed != [fingerprint(required_folder, profile=profile)]:
            errors.append(
                "07-design-review.md was not written for the current requirements: "
                "review the design again, then record the --fingerprint value"
            )
    return errors


# Tables filled in while building. Recording a result doesn't change what was agreed.
RECORDS = ("Results", "Performance baseline", "Manual results")


def agreed_digest(path):
    """Hash a design file without the rows of its result tables."""
    kept, section, fence = [], None, None
    for line in path.read_text(encoding="utf-8").splitlines():
        mark = FENCE.match(line)
        if mark and fence in (None, mark.group(1)):
            fence = None if fence else mark.group(1)
            kept.append(line)
            continue
        if fence is None:
            heading = re.match(r"^#+ +(.+?)\s*$", line)
            if heading:
                section = heading.group(1)
            if section in RECORDS and line.lstrip().startswith("|"):
                continue
        kept.append(line)
    return hashlib.sha256("\n".join(kept).encode("utf-8")).hexdigest()


def agreed_digests(folder=FOLDER):
    return {
        path.relative_to(folder).as_posix(): agreed_digest(path)
        for path in sorted(folder.rglob("*.md"))
    }


def agreement(folder=FOLDER):
    """Errors unless a person agreed to the design files as they are now."""
    path = folder / "confirmation.json"
    if not path.exists():
        return ["design not agreed by a person (scripts/confirm_design.py)"]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        saved = data["files"]
        valid = (
            isinstance(saved, dict)
            and data["agreed_by"].strip()
            and re.fullmatch(r"\d{4}-\d{2}-\d{2}", data["date"])
        )
    except (ValueError, TypeError, KeyError, AttributeError, OSError):
        valid = False
    if not valid:
        return ["design/confirmation.json is not readable"]
    current = agreed_digests(folder)
    return [
        f"{name} changed since a person agreed to the design"
        for name in sorted(current.keys() | saved.keys())
        if current.get(name) != saved.get(name)
    ]


def gate_problems(folder=FOLDER, required_folder=requirements.FOLDER, min_profile=None):
    """Design items, and everything that must be right before a person agrees."""
    required, problems = requirements.structure(required_folder)
    profile = requirements.active_profile(required_folder)
    problems += requirements.before_confirmation(required, required_folder, profile=profile)
    problems += requirements.confirmation(
        required_folder, items=required, min_profile=min_profile
    )
    problems = [f"requirements: {p}" for p in problems]
    items, skipped, errors = structure(folder, required)
    problems += errors
    problems += ready(folder, items, skipped, required, required_folder, profile=profile)
    return items, problems


def parse_args(args):
    gate = False
    want_fingerprint = False
    min_profile = None
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--gate":
            gate = True
        elif arg == "--fingerprint":
            want_fingerprint = True
        elif arg == "--min-profile":
            if i + 1 >= len(args):
                return None, f"--min-profile requires one of: {', '.join(requirements.PROFILES)}"
            value = args[i + 1]
            if value not in requirements.PROFILES:
                return None, (
                    f"unknown profile: {value} "
                    f"(choose from {', '.join(requirements.PROFILES)})"
                )
            min_profile = value
            i += 1
        else:
            return None, f"unknown option: {arg}"
        i += 1
    return (gate, want_fingerprint, min_profile), None


def main(argv=None, folder=FOLDER, required_folder=requirements.FOLDER):
    args = sys.argv[1:] if argv is None else argv
    parsed, err = parse_args(args)
    if err:
        print(err, file=sys.stderr)
        return 2
    gate, want_fingerprint, min_profile = parsed
    if want_fingerprint:
        print(fingerprint(required_folder))
        return 0
    if not folder.exists() and not gate:
        print("OK: no design files yet")
        return 0
    if gate:
        items, problems = gate_problems(folder, required_folder, min_profile)
        # Ask a person to agree only once everything else is right.
        problems = problems or agreement(folder)
    else:
        required, problems = requirements.structure(required_folder)
        problems = [f"requirements: {p}" for p in problems]
        items, _, errors = structure(folder, required)
        problems += errors
    print("\n".join(problems) if problems else f"OK: {len(items)} design items")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
