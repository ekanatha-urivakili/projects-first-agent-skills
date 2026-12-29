#!/usr/bin/env python3
"""Check the optional delivery files: Jira story reviews and release plans.

No option:                      format of whatever exists, and every story marked READY.
--story KEY:                    that story must exist and be READY.
--release NAME --to staging:    the staging plan is complete, so staging can be deployed.
--release NAME --to production: also every staging and production sign-off is recorded,
                                with the same build and tickets as staging.

It reads local files only. It never contacts Jira or Confluence, and it can't tell
whether a recorded sign-off is genuine: a person opens the linked evidence.
"""
import pathlib
import re
import sys

import check_design as design
import check_requirements as requirements

FOLDER = pathlib.Path(__file__).resolve().parent.parent / "delivery"
JIRA_KEY = r"[A-Z][A-Z0-9_]+-\d+"
RELEASE_NAME = re.compile(r"[A-Za-z0-9][A-Za-z0-9._-]*")
DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
# What a story must answer before work starts.
TOPICS = (
    "business-goal",
    "consumers",
    "third-parties",
    "endpoints",
    "headers",
    "request-body",
    "response-body",
    "status-codes",
    "roles",
    "acceptance-success",
    "acceptance-failure",
    "functional",
    "non-functional",
    "security",
    "personal-data",
    "notifications",
    "mfa",
    "identity-provider",
    "test-cases",
    "design-docs",
)
OPTIONAL_TOPICS = ("subtasks",)
ALWAYS_APPLIES = (
    "business-goal",
    "consumers",
    "acceptance-success",
    "acceptance-failure",
    "functional",
    "non-functional",
    "security",
    "test-cases",
)
# These may be produced later by another skill.
CAN_BE_PLANNED = ("test-cases", "design-docs", "subtasks")
TOPIC_LINE = re.compile(r"^- \[([^\]]*)\] (Covered|Gap|Planned|N/A): *(.*)$")
VERDICT = re.compile(r"^STORY: (READY|NOT READY)\s*$", re.M)
API_COLUMNS = (
    "endpoint",
    "caller",
    "auth and role",
    "headers",
    "request body",
    "success",
    "errors",
)
ENDPOINT = re.compile(r"`?(GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS) /\S*")
# Section -> columns its table needs. An empty tuple means text is enough.
SHARED_SECTIONS = {
    "Tickets": ("jira", "summary", "requirement", "pull request"),
    "Configuration steps": ("setting", "secret", "value or where it is stored", "owner"),
    "Deployment instructions": (),
    "Rollback": (),
    "Escalation contacts": ("level", "role or team", "how to reach them", "response time"),
    "Known issues": ("jira", "severity", "issue", "workaround", "owner", "recorded by"),
    "Sign-offs": ("role", "name", "decision", "date", "evidence"),
}
SECTIONS = {
    "staging": {
        **SHARED_SECTIONS,
        "Key components": ("component", "change", "owner"),
        "Test environment result": (),
        "Support notification": (),
        "Regression tests": ("test", "expected", "result"),
        "Edge cases": ("test", "expected", "result"),
    },
    "production": {
        **SHARED_SECTIONS,
        "Staging result": (),
        "Rollout": (),
        "Monitoring": (),
        "Customer communication": (),
        "Support handover": (),
    },
}
ROLES = {
    "staging": ("QA", "Performance", "Security", "Support", "Delivery manager"),
    "production": (
        "Stakeholder",
        "Operations",
        "Customer success",
        "Support",
        "Delivery manager",
    ),
    # A release record without Jira (check_release.py).
    "record": ("Release approver",),
}
# These need real rows: "None: reason" is not enough.
NEVER_NONE = ("Tickets", "Regression tests", "Escalation contacts", "Sign-offs")
SEVERITIES = ("major", "high", "medium", "low")
EMAIL = re.compile(r"(?<![\w.+-])(?!git@)[\w.+-]+@((?:[\w-]+\.)+[A-Za-z]{2,})\b")
SAFE_DOMAIN = re.compile(r"(?:.*\.)?(?:example\.(?:com|org|net)|example|test|invalid)", re.I)


def one_line(text, name):
    """Values of `Name: value` lines."""
    return re.findall(rf"^{re.escape(name)}: *(\S.*?)\s*$", text, re.M)


def prose_text(path):
    return "\n".join(line for _, line in design.prose(path))


def tables(lines):
    """Rows of every table, as (columns, cells by column)."""
    header, rows = None, []
    for line in lines:
        stripped = line.strip()
        if not stripped.startswith("|"):
            header = None
            continue
        cells = [
            c.strip().replace("\\|", "|")
            for c in re.split(r"(?<!\\)\|", re.sub(r"(?<!\\)\|$", "", stripped[1:]))
        ]
        if header is None:
            header = [c.lower() for c in cells]
        elif any(c.strip("-: ") for c in cells):
            rows.append((header, dict(zip(header, cells))))
    return rows


def personal_data(path):
    """Contact details belong in the rota or directory, not in Git."""
    return [
        f"{path.name}:{number} has an email address: use a role, or a link to the rota"
        for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1)
        for domain in EMAIL.findall(line)
        if not SAFE_DOMAIN.fullmatch(domain)
    ]


def leftovers(path):
    out = []
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if "<fill:" in line:
            out.append(f"{path.name}:{number} still has a <fill: ...> to replace")
        if "UNVERIFIED" in line:
            out.append(f"{path.name}:{number} has an UNVERIFIED fact")
    return out


def api_table(path, text):
    rows = [r for r in tables(text.splitlines()) if r[0] and r[0][0] == "endpoint"]
    if not rows:
        return [f"{path.name} has no row in the API table"]
    errors = [
        f"{path.name} API table has no {column} column"
        for column in API_COLUMNS
        if column not in rows[0][0]
    ]
    for _, row in rows:
        name = row["endpoint"]
        where = f"{path.name} {name or 'API row'}"
        if not ENDPOINT.match(name):
            errors.append(f"{where} must be an HTTP method and a path")
        errors += [f"{where} has an empty {c}" for c in API_COLUMNS if not row.get(c)]
        if row.get("success") and not re.search(r"\b[23]\d\d\b", row["success"]):
            errors.append(f"{where} has no success status code")
        if row.get("errors") and not re.search(r"\b4\d\d\b", row["errors"]):
            errors.append(f"{where} has no 4xx status code under Errors")
    return errors


def check_story(path, required):
    """Return (is the story READY, errors)."""
    text, errors, seen = prose_text(path), personal_data(path), {}
    if not re.fullmatch(JIRA_KEY, path.stem):
        errors.append(f"{path.name} must be named after its Jira key, like ABC-123.md")
    if one_line(text, "Jira") != [path.stem]:
        errors.append(f"{path.name} needs one line: Jira: {path.stem}")
    for number, line in design.prose(path):
        where = f"{path.name}:{number}"
        match = TOPIC_LINE.match(line)
        if not match:
            if re.match(r"^\s*[-*+]\s+\[[a-z][a-z-]*\](?!\()", line):
                errors.append(f"{where} not a valid topic line")
            continue
        topic, status, note = match.groups()
        if topic not in TOPICS + OPTIONAL_TOPICS:
            errors.append(f"{where} unknown topic {topic}")
            continue
        if topic in seen:
            errors.append(f"{where} duplicate topic {topic}")
        seen[topic] = status
        if not note.strip():
            errors.append(f"{where} {topic} has no text")
        if status == "Covered" and not requirements.SOURCE_RE.search(note):
            errors.append(f"{where} {topic} is Covered with no source")
        if status == "Gap" and not re.search(r"\bQ-\d+\b", note):
            errors.append(f"{where} {topic} is a Gap with no question id")
        if status == "Planned" and topic not in CAN_BE_PLANNED:
            errors.append(f"{where} {topic} can't be Planned: answer it or mark a Gap")
        if status == "N/A" and topic in ALWAYS_APPLIES:
            errors.append(f"{where} {topic} always applies, so it can't be N/A")
    verdicts = VERDICT.findall(text)
    if len(verdicts) != 1:
        errors.append(f"{path.name} needs exactly one line: STORY: READY or STORY: NOT READY")
    if verdicts != ["READY"]:
        return False, errors
    # READY is a claim, so everything behind it is checked.
    errors += leftovers(path)
    errors += [f"{path.name} is READY without topic {t}" for t in TOPICS if t not in seen]
    errors += [f"{path.name} is READY with a Gap in {t}" for t in seen if seen[t] == "Gap"]
    if not DATE.fullmatch("".join(one_line(text, "Read on"))):
        errors.append(f"{path.name} needs one line: Read on: YYYY-MM-DD")
    if seen.get("endpoints") == "Covered":
        errors += api_table(path, text)
    ids = design.ID_RE.findall(" ".join(one_line(text, "Requirements")))
    if not any(i.startswith("US-") for i in ids):
        errors.append(f"{path.name} is READY with no US id on its Requirements: line")
    errors += [
        f"{path.name} names {i}, which is not in requirements/"
        for i in ids
        if i not in required
    ]
    return not errors, errors


def sections(path):
    found, current = {}, None
    for _, line in design.prose(path):
        heading = re.match(r"^## +(.+?)\s*$", line)
        if heading:
            current = found.setdefault(heading.group(1), [])
        elif current is not None:
            current.append(line)
    return found


def tickets(path):
    return {
        row.get("jira", "")
        for _, row in tables(sections(path).get("Tickets", []))
    }


def plan_errors(path, stage, folder, required):
    """Everything except the sign-off decisions."""
    errors, found = leftovers(path) + personal_data(path), sections(path)
    if len(one_line(prose_text(path), "Build")) != 1:
        errors.append(f"{path.name} needs one line: Build: <image digest or commit>")
    for name, columns in SECTIONS[stage].items():
        where = f"{path.name} '{name}'"
        lines = [line for line in found.get(name, []) if line.strip()]
        if not lines:
            errors.append(f"{where} is missing or empty")
            continue
        rows = tables(lines)
        nothing = re.match(r"^None: *\S", lines[0].strip())
        if name in NEVER_NONE:
            nothing = None
        if not columns or (nothing and not rows):
            continue
        if not rows:
            hint = "" if name in NEVER_NONE else " and no 'None: reason' line"
            errors.append(f"{where} has no table row{hint}")
            continue
        errors += [f"{where} has no {c} column" for c in columns if c not in rows[0][0]]
        if name == "Sign-offs":
            continue
        for _, row in rows:
            label = row.get(columns[0]) or "row"
            errors += [f"{where} {label} has an empty {c}" for c in columns if not row.get(c)]
            if columns[0] == "jira" and not re.search(rf"\b{JIRA_KEY}\b", row.get("jira", "")):
                errors.append(f"{where} {label} is not a Jira key")
            if name == "Known issues" and row.get("severity", "").lower() not in SEVERITIES:
                errors.append(f"{where} {label} severity must be Major, High, Medium or Low")
            if name == "Known issues" and row.get("severity", "").lower() == "major":
                errors.append(f"{where} {label} is Major: fix it before release")
            if name == "Configuration steps":
                secret = row.get("secret", "").lower()
                stored = row.get("value or where it is stored", "").lower()
                if secret not in ("yes", "no"):
                    errors.append(f"{where} {label} must say yes or no under Secret")
                # Never print the value: it could be a real secret.
                if secret == "yes" and not stored.startswith("stored in "):
                    errors.append(f"{where} {label} is a secret: write 'stored in <place>' only")
    for key in sorted(ticket_keys(path)):
        story = folder / "stories" / f"{key}.md"
        if story.exists() and not check_story(story, required)[0]:
            errors.append(f"{path.name} includes {key}, whose story is not READY")
    return errors


def sign_off_errors(path, stage, allow_not_needed=True):
    errors, rows = [], {}
    for _, row in tables(sections(path).get("Sign-offs", [])):
        role = row.get("role", "").lower()
        if not role:
            errors.append(f"{path.name} sign-off row has no role")
            continue
        if role in rows:
            errors.append(f"{path.name} sign-off {row['role']} is listed twice")
        rows[role] = row
    for role in ROLES[stage]:
        if role.lower() not in rows:
            errors.append(f"{path.name} has no {role} sign-off")
    allowed = ("accepted", "not needed") if allow_not_needed else ("accepted",)
    for row in rows.values():
        where = f"{path.name} sign-off {row.get('role')}"
        decision = row.get("decision", "").lower()
        if decision not in allowed:
            errors.append(f"{where} is '{decision or 'empty'}', not accepted")
            continue
        if not row.get("name"):
            errors.append(f"{where} has no name")
        if not DATE.fullmatch(row.get("date", "")):
            errors.append(f"{where} has no YYYY-MM-DD date")
        if decision == "accepted" and not re.search(r"https?://\S+", row.get("evidence", "")):
            errors.append(f"{where} has no link to the person's approval")
        if decision == "not needed" and not row.get("evidence"):
            errors.append(f"{where} is not needed, with no reason under Evidence")
    return errors


def result_errors(path):
    """Before production, every staging test has a real result."""
    errors, found = [], sections(path)
    known = " ".join(row.get("jira", "") for _, row in tables(found.get("Known issues", [])))
    known = set(re.findall(rf"\b{JIRA_KEY}\b", known))
    for name in ("Regression tests", "Edge cases"):
        for _, row in tables(found.get(name, [])):
            result = row.get("result", "")
            if re.match(r"passed\b", result, re.I):
                continue
            if re.match(r"failed\b", result, re.I) and known & set(
                re.findall(rf"\b{JIRA_KEY}\b", result)
            ):
                continue
            errors.append(
                f"{path.name} '{name}' {row.get('test')} must be passed, "
                "or failed with a Jira key listed under Known issues"
            )
    return errors


def ticket_keys(path):
    return set(re.findall(rf"\b{JIRA_KEY}\b", " ".join(tickets(path))))


def check_release(folder, name, stage, required):
    staging = folder / "releases" / f"{name}-staging.md"
    if not staging.exists():
        return [f"missing releases/{staging.name}"]
    errors = plan_errors(staging, "staging", folder, required)
    if stage == "staging":
        return errors
    production = folder / "releases" / f"{name}-production.md"
    if not production.exists():
        return errors + [f"missing releases/{production.name}"]
    errors += result_errors(staging) + sign_off_errors(staging, "staging")
    errors += plan_errors(production, "production", folder, required)
    errors += sign_off_errors(production, "production")
    if one_line(prose_text(staging), "Build") != one_line(prose_text(production), "Build"):
        errors.append(f"{production.name} has a different Build from the one tested in staging")
    extra = ticket_keys(production) - ticket_keys(staging)
    if extra:
        errors.append(f"{production.name} has tickets not in staging: {', '.join(sorted(extra))}")
    return errors


def parse_args(args):
    options = {"--story": None, "--release": None, "--to": None}
    i = 0
    while i < len(args):
        if args[i] not in options:
            return None, f"unknown option: {args[i]}"
        if i + 1 >= len(args):
            return None, f"{args[i]} requires a value"
        options[args[i]] = args[i + 1]
        i += 2
    story, release, stage = options["--story"], options["--release"], options["--to"]
    if story is not None and not re.fullmatch(JIRA_KEY, story):
        return None, f"not a Jira key: {story}"
    if (release is None) != (stage is None):
        return None, "--release and --to go together"
    if release is not None and not RELEASE_NAME.fullmatch(release):
        return None, f"not a valid release name: {release}"
    if stage is not None and stage not in SECTIONS:
        return None, f"--to must be one of: {', '.join(SECTIONS)}"
    return (story, release, stage), None


def main(argv=None, folder=FOLDER, required_folder=requirements.FOLDER):
    parsed, err = parse_args(sys.argv[1:] if argv is None else argv)
    if err:
        print(err, file=sys.stderr)
        return 2
    story, release, stage = parsed
    if not folder.exists() and not story and not release:
        print("OK: no delivery files (the Jira and Confluence steps are optional)")
        return 0
    required = requirements.structure(required_folder)[0]
    problems, ready, stories = [], set(), sorted(folder.glob("stories/*.md"))
    for path in stories:
        is_ready, errors = check_story(path, required)
        problems += errors
        if is_ready:
            ready.add(path.stem)
    releases = sorted(folder.glob("releases/*.md"))
    for path in releases:
        problems += personal_data(path)
        if not re.fullmatch(rf"{RELEASE_NAME.pattern}-(staging|production)", path.stem):
            problems.append(f"{path.name} must end in -staging.md or -production.md")
    if story and story not in ready:
        problems.append(f"{story} is not READY" if folder.joinpath(
            "stories", f"{story}.md").exists() else f"missing stories/{story}.md")
    if release:
        problems += check_release(folder, release, stage, required)
    problems = list(dict.fromkeys(problems))
    print("\n".join(problems) if problems else (
        f"OK: {len(ready)} of {len(stories)} stories ready, {len(releases)} release files"))
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
