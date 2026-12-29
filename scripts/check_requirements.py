#!/usr/bin/env python3
"""Check the requirement files.

No option:       IDs, priorities, traces and acceptance criteria of whatever exists.
--gate:          also every file present for the active profile, no blocking question,
                 no UNVERIFIED Must, review PASS, and a person's confirmation matching
                 the files now (with per-ID diff details when files drift).
--profile P:     check against profile lite, standard, or strict (cannot override a
                 confirmed profile during --gate).
--min-profile P: require the confirmed profile to be at least P (for CI enforcement).
"""
import hashlib
import json
import pathlib
import re
import sys

FOLDER = pathlib.Path(__file__).resolve().parent.parent / "requirements"
DEFAULT_PROFILE = "strict"
PROFILE_ORDER = {"lite": 0, "standard": 1, "strict": 2}
PROFILES = {
    "lite": {
        "needed": [
            "01-discovery",
            "05-risk",
            "06-prd",
            "07-readiness-review",
        ],
        "prefixes": ("BR", "RR", "US"),
    },
    "standard": {
        "needed": [
            "01-discovery",
            "03-brd",
            "04-compliance",
            "05-risk",
            "05-nfr",
            "06-prd",
            "07-readiness-review",
        ],
        "prefixes": ("BR", "CR", "RR", "NF", "US"),
    },
    "strict": {
        "needed": [
            "01-discovery",
            "02-market",
            "03-brd",
            "04-compliance",
            "04-integrations",
            "05-logic",
            "05-risk",
            "05-nfr",
            "06-prd",
            "07-readiness-review",
        ],
        "prefixes": ("BR", "CR", "IR", "LR", "RR", "NF", "US"),
    },
}
NEEDED = PROFILES[DEFAULT_PROFILE]["needed"]
CONFIRMED = [f"{n}.md" for n in NEEDED] + ["open-questions.md"]
LINE = re.compile(r"^- \[((?:BR|CR|IR|LR|RR|SR|NF|US)-\d+)\] (.*)$")
# Anything that looks like an item but breaks the format, so it is never just ignored.
ITEM_LIKE = re.compile(
    r"^\s*(?:[-*+]|\d+[.)])\s+\[(?:[A-Za-z]{2}[\s-]*\d|[A-Z]{2}-)[^\]]*\](?!\()"
)
QUESTION = re.compile(r"- \[Q-\d+\] (?:(?:non-)?blocking: *\S|answered: *\S.*->\s*\S)")
# Anything that looks like a question but breaks the format, so none is just ignored.
QUESTION_LIKE = re.compile(
    r"^[\s>]*(?:"
    r"[*_`]*\[[*_`]*Q[\s-]*\d"
    r"|(?:[-*+]|\d+[.)]|#+|\|)\s*(?:\[[ xX]?\]\s*)?[*_`]*"
    r"(?:\[?[*_`]*Q[\s-]*\d|(?:non-)?blocking\b)"
    r")"
    # A line that starts with Q-1 or "Blocking:", whatever bullet or bracket comes first.
    r"|^[\W_]*(?:Q-\d|(?:non-)?blocking[*_`\s]*:)"
    # An id followed by its status, anywhere in the line.
    r"|(?<![A-Za-z0-9])Q(?:uestion)?[\W_]*\d+[\W_]*(?:non-)?(?:blocking|answered)\b",
    re.I,
)
SOURCE_RE = re.compile(r"\bsource:\s*[^,)\s]")


def needed_files(profile=DEFAULT_PROFILE):
    return PROFILES[profile]["needed"]


def confirmed_files(profile=DEFAULT_PROFILE):
    return [f"{n}.md" for n in needed_files(profile)] + ["open-questions.md"]


def required_prefixes(profile=DEFAULT_PROFILE):
    return PROFILES[profile]["prefixes"]


def tracked_files(folder=FOLDER, profile=DEFAULT_PROFILE):
    base = confirmed_files(profile)
    base_set = set(base)
    extras = (
        sorted(p.name for p in folder.glob("0[1-6]*.md") if p.name not in base_set)
        if folder.exists()
        else []
    )
    return base + extras


def digest(path):
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def item_digest(item):
    parts = [item["text"].strip()] + [c.strip() for _, c in item["ac"]]
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()


def item_digests(items):
    return {key: item_digest(item) for key, item in sorted(items.items())}


def diff_confirmation(items, saved_items):
    current = item_digests(items)
    added = sorted(k for k in current if k not in saved_items)
    removed = sorted(k for k in saved_items if k not in current)
    changed = sorted(
        k for k in current if k in saved_items and current[k] != saved_items[k]
    )
    return added, changed, removed


def question_lines(path):
    # Both question checks read lines the same way, so neither misses what the other accepts.
    # utf-8-sig drops the byte order mark some Windows editors put before the first line.
    return path.read_text(encoding="utf-8-sig").splitlines()


def question_errors(folder=FOLDER):
    path = folder / "open-questions.md"
    if not path.exists():
        return []
    return [
        f"{path.name}:{number} not a valid question line"
        for number, line in enumerate(question_lines(path), 1)
        if QUESTION_LIKE.search(line) and not QUESTION.match(line)
    ]


def structure(folder=FOLDER):
    items, errors = {}, []
    if not folder.exists():
        return items, [f"missing requirements directory: {folder}"]
    for path in sorted(folder.glob("0[1-6]*.md")):
        current = None
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
            match = LINE.match(line)
            if match:
                current, text = match.groups()
                if current in items:
                    errors.append(f"{path.name}:{number} duplicate {current}")
                items[current] = {
                    "text": text,
                    "where": f"{path.name}:{number}",
                    "ac": [],
                }
            elif current and line.strip().startswith("AC:"):
                criterion = line.strip()[len("AC:"):].strip()
                if criterion:
                    items[current]["ac"].append((f"{path.name}:{number}", criterion))
                else:
                    errors.append(f"{path.name}:{number} {current} has an empty AC: line")
            elif line.startswith("- [") or ITEM_LIKE.match(line):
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
        if not SOURCE_RE.search(text):
            errors.append(f"{where} {key} has no source")
        traces = (
            re.findall(r"[A-Z]{2}-\d+", text.split("trace:", 1)[1])
            if "trace:" in text
            else []
        )
        if not key.startswith("BR") and not traces:
            errors.append(f"{where} {key} has no trace")
        for t in traces:
            if t == key:
                errors.append(f"{where} {key} cannot trace to itself")
            elif t not in items:
                errors.append(f"{where} {key} traces to missing {t}")
            elif key.startswith("SR-") and not t.startswith(("BR-", "CR-", "RR-")):
                errors.append(f"{where} {key} must trace to BR, CR, or RR; found {t}")
        if key.startswith("US") and not item["ac"]:
            errors.append(f"{where} {key} has no acceptance criteria")
    errors += question_errors(folder)
    return items, errors


def before_confirmation(items, folder=FOLDER, profile=DEFAULT_PROFILE):
    errors = [
        f"missing {n}.md"
        for n in needed_files(profile)
        if not (folder / f"{n}.md").exists()
    ]
    errors += [
        f"no {p} requirements"
        for p in required_prefixes(profile)
        if not any(k.startswith(p) for k in items)
    ]
    for key, item in items.items():
        if not item["text"].startswith("Must: "):
            continue
        if "UNVERIFIED" in item["text"]:
            errors.append(f"{item['where']} {key} is a Must with UNVERIFIED fact")
        for where, criterion in item["ac"]:
            if "UNVERIFIED" in criterion:
                errors.append(f"{where} {key} has an AC: line with an UNVERIFIED fact")
    questions = folder / "open-questions.md"
    if questions.exists():
        found = (re.match(r"- \[(Q-\d+)\] blocking:", line) for line in question_lines(questions))
        errors += [f"open question {match.group(1)}" for match in found if match]
    else:
        errors.append("missing open-questions.md")
    review = folder / "07-readiness-review.md"
    if review.exists():
        verdicts = re.findall(
            r"^GATE: (\w+)\s*$", review.read_text(encoding="utf-8"), re.M
        )
        if verdicts != ["PASS"]:
            errors.append(
                "07-readiness-review.md needs exactly one verdict line: GATE: PASS"
            )
    return errors


def load_confirmation(folder=FOLDER):
    path = folder / "confirmation.json"
    if not path.exists():
        return None, ["not confirmed by a person (scripts/confirm_requirements.py)"]
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            return None, ["confirmation.json is not readable"]
        confirmed_by = data.get("confirmed_by")
        confirmed_date = data.get("date")
        saved = data.get("files")
        profile = data.get("profile", DEFAULT_PROFILE)
        saved_items = data.get("items")
        if not isinstance(confirmed_by, str) or not confirmed_by.strip():
            return None, ["confirmation.json is missing confirmed_by"]
        if not isinstance(confirmed_date, str) or not re.fullmatch(
            r"\d{4}-\d{2}-\d{2}", confirmed_date
        ):
            return None, ["confirmation.json has an invalid date"]
        if not isinstance(saved, dict):
            return None, ["confirmation.json files map is not readable"]
        if not isinstance(profile, str) or profile not in PROFILES:
            return None, [
                f"confirmation.json has an unknown profile: {profile!r}"
            ]
        if saved_items is not None and (
            not isinstance(saved_items, dict)
            or not all(
                isinstance(k, str) and isinstance(v, str)
                for k, v in saved_items.items()
            )
        ):
            return None, ["confirmation.json items map is not readable"]
    except (ValueError, TypeError, OSError):
        return None, ["confirmation.json is not readable"]
    return data, []


def active_profile(folder=FOLDER):
    data, errors = load_confirmation(folder)
    if errors or data is None:
        return DEFAULT_PROFILE
    return data.get("profile", DEFAULT_PROFILE)


def confirmation(folder=FOLDER, items=None, min_profile=None, requested_profile=None):
    data, errors = load_confirmation(folder)
    if errors or data is None:
        return errors
    profile = data.get("profile", DEFAULT_PROFILE)
    saved = data["files"]
    out = []
    if requested_profile is not None and requested_profile != profile:
        out.append(
            f"cannot override confirmed profile '{profile}' with '--profile {requested_profile}'"
        )
    if min_profile is not None and PROFILE_ORDER[profile] < PROFILE_ORDER[min_profile]:
        out.append(
            f"confirmed profile '{profile}' is below required minimum '{min_profile}'"
        )
    files_to_check = tracked_files(folder, profile)
    for name in sorted(saved):
        if name not in files_to_check:
            files_to_check.append(name)
    changed_files = []
    for name in files_to_check:
        file_path = folder / name
        if file_path.exists():
            if saved.get(name) != digest(file_path):
                changed_files.append(name)
        elif name in saved:
            changed_files.append(name)
    out += [f"{name} changed since it was confirmed" for name in changed_files]
    saved_items = data.get("items")
    if changed_files and isinstance(saved_items, dict):
        current_items = items if items is not None else structure(folder)[0]
        added, changed, removed = diff_confirmation(current_items, saved_items)
        parts = []
        if changed:
            parts.append("changed: " + ", ".join(changed))
        if added:
            parts.append("added: " + ", ".join(added))
        if removed:
            parts.append("removed: " + ", ".join(removed))
        if parts:
            out.append("requirements diff since confirmation: " + "; ".join(parts))
        else:
            out.append("requirements diff since confirmation: non-ID prose changed")
    return out


def parse_args(args):
    gate = False
    profile = None
    min_profile = None
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--gate":
            gate = True
        elif arg in ("--profile", "--min-profile"):
            if i + 1 >= len(args):
                return None, f"{arg} requires one of: {', '.join(PROFILES)}"
            value = args[i + 1]
            if value not in PROFILES:
                return None, f"unknown profile: {value} (choose from {', '.join(PROFILES)})"
            if arg == "--profile":
                profile = value
            else:
                min_profile = value
            i += 1
        else:
            return None, f"unknown option: {arg}"
        i += 1
    return (gate, profile, min_profile), None


def main(argv=None, folder=FOLDER):
    args = sys.argv[1:] if argv is None else argv
    parsed, err = parse_args(args)
    if err:
        print(err, file=sys.stderr)
        return 2
    gate, cli_profile, min_profile = parsed
    found, problems = structure(folder)
    if gate:
        data, conf_errors = load_confirmation(folder)
        if conf_errors or data is None:
            effective_profile = cli_profile or min_profile or DEFAULT_PROFILE
            problems += before_confirmation(found, folder, profile=effective_profile)
            problems += conf_errors
        else:
            locked_profile = data.get("profile", DEFAULT_PROFILE)
            problems += before_confirmation(found, folder, profile=locked_profile)
            problems += confirmation(
                folder,
                items=found,
                min_profile=min_profile,
                requested_profile=cli_profile,
            )
    print("\n".join(problems) if problems else f"OK: {len(found)} requirements")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
