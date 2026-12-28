#!/usr/bin/env python3
"""Check the requirement files.

No option: IDs, priorities, traces and acceptance criteria of whatever exists.
--gate:    also every file present, no blocking question, review PASS, and a person's
           confirmation that matches the files as they are now.
"""
import hashlib, json, pathlib, re, sys

FOLDER = pathlib.Path(__file__).resolve().parent.parent / "requirements"
NEEDED = ["01-discovery", "02-market", "03-brd", "04-compliance", "04-integrations",
          "05-logic", "05-risk", "05-nfr", "06-prd", "07-readiness-review"]
CONFIRMED = [f"{n}.md" for n in NEEDED] + ["open-questions.md"]
LINE = re.compile(r"^- \[((?:BR|CR|IR|LR|RR|NF|US)-\d+)\] (.*)$")


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def structure():
    items, errors = {}, []
    for path in sorted(FOLDER.glob("0[1-6]*.md")):
        current = None
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            match = LINE.match(line)
            if match:
                current, text = match.groups()
                if current in items:
                    errors.append(f"{path.name}:{number} duplicate {current}")
                items[current] = {"text": text, "where": f"{path.name}:{number}", "ac": False}
            elif current and line.strip().startswith("AC:"):
                items[current]["ac"] = True
            elif line.startswith("- ["):
                errors.append(f"{path.name}:{number} not a valid requirement line")
                current = None
            elif current and line.startswith((" ", "\t")):
                items[current]["text"] += " " + line.strip()
            else:
                current = None
    for key, item in items.items():
        where, text = item["where"], item["text"]
        if not re.match(r"(Must|Should|Could|Wont): ", text):
            errors.append(f"{where} {key} has no priority")
        if "source:" not in text:
            errors.append(f"{where} {key} has no source")
        traces = re.findall(r"[A-Z]{2}-\d+", text.split("trace:", 1)[1]) if "trace:" in text else []
        if not key.startswith("BR") and not traces:
            errors.append(f"{where} {key} has no trace")
        errors += [f"{where} {key} traces to missing {t}" for t in traces if t not in items]
        if key.startswith("US") and not item["ac"]:
            errors.append(f"{where} {key} has no acceptance criteria")
    return items, errors


def before_confirmation(items):
    errors = [f"missing {n}.md" for n in NEEDED if not (FOLDER / f"{n}.md").exists()]
    errors += [f"no {p} requirements" for p in ("BR", "CR", "IR", "LR", "RR", "NF", "US")
               if not any(k.startswith(p) for k in items)]
    questions = FOLDER / "open-questions.md"
    if questions.exists():
        errors += [f"open question {m}" for m in
                   re.findall(r"^- \[(Q-\d+)\] blocking:", questions.read_text(encoding="utf-8"), re.M)]
    else:
        errors.append("missing open-questions.md")
    review = FOLDER / "07-readiness-review.md"
    if review.exists():
        verdicts = re.findall(r"^GATE: (\w+)\s*$", review.read_text(encoding="utf-8"), re.M)
        if verdicts != ["PASS"]:
            errors.append("07-readiness-review.md needs exactly one verdict line: GATE: PASS")
    return errors


def confirmation():
    path = FOLDER / "confirmation.json"
    if not path.exists():
        return ["not confirmed by a person (scripts/confirm_requirements.py)"]
    try:
        saved = json.loads(path.read_text(encoding="utf-8"))["files"]
    except (ValueError, KeyError, TypeError):
        return ["confirmation.json is not readable"]
    return [f"{name} changed since it was confirmed" for name in CONFIRMED
            if (FOLDER / name).exists() and saved.get(name) != digest(FOLDER / name)]


if __name__ == "__main__":
    found, problems = structure()
    if "--gate" in sys.argv:
        problems += before_confirmation(found) + confirmation()
    print("\n".join(problems) if problems else f"OK: {len(found)} requirements")
    sys.exit(1 if problems else 0)
