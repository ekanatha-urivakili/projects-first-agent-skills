#!/usr/bin/env python3
"""Check the operations files, and whether a release is ready for a person to deploy.

No option:              safety rules in whatever exists under ops/.
--gate --release NAME:  the requirements and design gates, the operations files the confirmed
                        profile needs, and the release record ops/releases/NAME.md. Teams
                        using Jira keep delivery/releases/NAME-production.md instead.
--min-profile P:        require the confirmed profile to be at least P.
--no-design-needed      a person decided this release only restores agreed behaviour.

lite needs only the release record: test evidence, rollback and an approver.

It reads local files. It can't tell whether an approval is genuine, and it never deploys:
a person opens the linked evidence and decides.
"""
import datetime
import pathlib
import re
import sys

import check_delivery as delivery
import check_design as design
import check_requirements as requirements

FOLDER = pathlib.Path(__file__).resolve().parent.parent / "ops"
PROFILE_FILES = {
    "lite": (),
    "standard": ("environments", "supply-chain"),
    "strict": (
        "environments",
        "supply-chain",
        "infrastructure",
        "slo",
        "incident-plan",
        "resilience",
    ),
}
# Section -> columns its table needs. An empty tuple means text is enough.
FILES = {
    "environments": {
        "Environments": (
            "environment", "data", "how a build gets here", "who can change it",
            "agent access", "credentials", "drift check",
        ),
        "Differences": (),
        "Emergency access": (),
    },
    "supply-chain": {
        "Checks": ("check", "tool or command", "runs on", "blocks a release", "owner"),
        "Handling a finding": (),
    },
    "infrastructure": {
        "Controls": ("control", "how it is done", "owner"),
        "Scaling and limits": (),
    },
    "slo": {
        "Targets": (
            "target", "requirement", "objective", "window", "alert", "owner", "runbook",
        ),
        "Error budget": (),
        "On-call": (),
    },
    "incident-plan": {
        "Severity levels": ("level", "meaning", "respond within", "who is told"),
        "Roles": ("role", "does", "filled by"),
        "Communications": (),
    },
    "resilience": {
        "Drills": (
            "drill", "requirement", "target", "last run", "result",
            "repeat every (days)", "evidence",
        ),
        "When a dependency fails": (),
    },
}
# Rows a table must have, or an "N/A name: reason" line, unless the row always applies.
ROWS = {
    "Environments": ("staging", "production"),
    "Checks": (
        "code scan", "dependency scan", "secret scan", "container scan", "sbom", "signed build",
    ),
    "Controls": (
        "plan before apply", "least privilege", "policy check", "cost change", "state protection",
    ),
    "Drills": ("restore", "failover", "load"),
}
ALWAYS = ("production", "dependency scan", "secret scan", "plan before apply", "least privilege")
RECORD = {
    "Test evidence": ("phase", "result", "evidence"),
    "Rollback": (),
}
FULL_RECORD = {
    **RECORD,
    "Changes": ("change", "requirement", "pull request"),
    "Rollout": ("stage", "who gets it", "continue when", "stop when"),
    "Monitoring": (),
}
REVIEW = {
    "Impact": (),
    "Timeline": (),
    "Causes": (),
    "Actions": ("action", "requirement", "owner", "due", "status"),
}
AGENT_ACCESS = ("none", "read-only", "write")
NOT_APPLICABLE = re.compile(r"^N/A ([^:]+): *(\S.*)?$")
# "pre-production" and "non-prod" are other environments.
PRODUCTION = re.compile(r"(?<!pre[-_])(?<!non[-_])(?<![a-z])prod(?:uction)?(?![a-z])", re.I)
LINK = re.compile(r"https?://\S+")


def a_date(text):
    try:
        return datetime.date.fromisoformat(text) if delivery.DATE.fullmatch(text) else None
    except ValueError:
        return None


def rows(path, section):
    return [row for _, row in delivery.tables(delivery.sections(path).get(section, []))]


def table_errors(path, spec):
    """Every section is there, with filled cells and the rows it must have."""
    errors, found = [], delivery.sections(path)
    for name, columns in spec.items():
        where = f"{path.name} '{name}'"
        lines = [line for line in found.get(name, []) if line.strip(" -")]
        if not lines:
            errors.append(f"{where} is missing or empty")
            continue
        if not columns:
            continue
        table = delivery.tables(lines)
        if not table:
            errors.append(f"{where} has no table row")
            continue
        errors += [f"{where} has no {c} column" for c in columns if c not in table[0][0]]
        names = [row.get(columns[0], "").lower() for _, row in table]
        for _, row in table:
            label = row.get(columns[0]) or "row"
            errors += [f"{where} {label} has an empty {c}" for c in columns if not row.get(c)]
        skipped = {}
        for line in lines:
            match = NOT_APPLICABLE.match(line.strip())
            if match:
                skipped[match[1].strip().lower()] = match[2]
        for wanted in ROWS.get(name, ()):
            if wanted in names:
                continue
            if wanted in ALWAYS or wanted not in skipped:
                errors.append(f"{where} has no {wanted} row")
            elif not skipped[wanted]:
                errors.append(f"{where} N/A {wanted} has no reason")
    return errors


def requirement_errors(path, section, required, prefixes=None):
    errors = []
    for row in rows(path, section):
        text = row.get("requirement", "")
        label, ids = next(iter(row.values()), "row"), design.ID_RE.findall(text)
        if not ids:
            errors.append(f"{path.name} '{section}' {label} names no requirement id")
        for key in ids:
            if key not in required:
                errors.append(f"{path.name} '{section}' {label} names {key}, "
                              "which is not in requirements/")
            elif prefixes and not key.startswith(prefixes):
                errors.append(f"{path.name} '{section}' {label} needs one of "
                              f"{', '.join(prefixes)}, found {key}")
    return errors


def access_errors(path):
    """An agent must never be able to change production. Checked in every profile."""
    errors = []
    for row in rows(path, "Environments"):
        name, access = row.get("environment", ""), row.get("agent access", "").lower()
        if access not in AGENT_ACCESS:
            errors.append(f"{path.name} {name}: Agent access must be one of: "
                          f"{', '.join(AGENT_ACCESS)}")
        elif access == "write" and PRODUCTION.search(name):
            errors.append(f"{path.name} {name}: an agent must never have write access "
                          "to production")
    return errors


def drill_errors(path, today):
    errors = []
    for row in rows(path, "Drills"):
        where = f"{path.name} drill {row.get('drill')}"
        run, every = a_date(row.get("last run", "")), row.get("repeat every (days)", "")
        if row.get("result", "").lower() != "passed":
            errors.append(f"{where} has not passed")
        if not LINK.search(row.get("evidence", "")):
            errors.append(f"{where} has no link to evidence")
        if not run or run > today:
            errors.append(f"{where} has no past YYYY-MM-DD date under Last run")
        elif not re.fullmatch(r"[1-9]\d{0,3}", every):
            errors.append(f"{where} needs a number of days under Repeat every (days)")
        elif (today - run).days > int(every):
            errors.append(f"{where} is overdue: last run {run}, repeat every {every} days")
    return errors


def file_errors(folder, name, required, today):
    path = folder / f"{name}.md"
    if not path.exists():
        return [f"missing ops/{path.name}"]
    errors = delivery.leftovers(path) + table_errors(path, FILES[name])
    if name == "supply-chain":
        for row in rows(path, "Checks"):
            blocks, check = row.get("blocks a release", "").lower(), row.get("check", "").lower()
            if blocks not in ("yes", "no"):
                errors.append(f"{path.name} {check} must say yes or no under Blocks a release")
            elif blocks == "no" and check in ALWAYS:
                errors.append(f"{path.name} {check} must block a release")
    if name == "slo":
        errors += requirement_errors(path, "Targets", required, ("NF-",))
    if name == "resilience":
        errors += requirement_errors(path, "Drills", required) + drill_errors(path, today)
    return errors


def review_errors(path, required):
    """An incident review. One still being written has a <fill: ...> and is left alone."""
    errors = delivery.personal_data(path)
    if not a_date(path.stem[:10]) or not path.stem[10:].startswith("-"):
        errors.append(f"{path.name} must be named YYYY-MM-DD-name.md")
    if "<fill:" in path.read_text(encoding="utf-8"):
        return errors
    errors += delivery.leftovers(path)
    text = delivery.prose_text(path)
    errors += [f"{path.name} needs one line: {name}: ..."
               for name in ("Severity", "Started", "Resolved")
               if len(delivery.one_line(text, name)) != 1]
    errors += table_errors(path, REVIEW)
    errors += requirement_errors(path, "Actions", required)
    for row in rows(path, "Actions"):
        if row.get("status", "").lower() not in ("open", "done"):
            errors.append(f"{path.name} action {row.get('action')} status must be open or done")
        if not a_date(row.get("due", "")):
            errors.append(f"{path.name} action {row.get('action')} has no YYYY-MM-DD date under Due")
    return errors


def _lite_leftovers(path, text):
    """Check only the fields lite requires for leftover placeholders or UNVERIFIED facts."""
    errors = []
    for value in delivery.one_line(text, "Build"):
        if "UNVERIFIED" in value:
            errors.append(f"{path.name} 'Build' has an UNVERIFIED fact")
    found = delivery.sections(path)
    for name in (*RECORD, "Sign-offs"):
        lines = found.get(name, [])
        if name == "Rollback":
            lines = [line for line in lines if not re.match(r"^Rehearsed on:", line)]
        block = "\n".join(lines)
        if "<fill:" in block:
            errors.append(f"{path.name} '{name}' still has a <fill: ...> to replace")
        if "UNVERIFIED" in block:
            errors.append(f"{path.name} '{name}' has an UNVERIFIED fact")
    return errors


def record_errors(path, profile, required, today):
    """The release record of a team that doesn't use Jira."""
    full = profile != "lite"
    text = delivery.prose_text(path)
    errors = delivery.leftovers(path) if full else _lite_leftovers(path, text)
    build = delivery.one_line(text, "Build")
    if len(build) != 1 or "<fill:" in build[0]:
        errors.append(f"{path.name} needs one line: Build: <image digest or commit>")
    errors += table_errors(path, FULL_RECORD if full else RECORD)
    for row in rows(path, "Test evidence"):
        where = f"{path.name} test evidence {row.get('phase')}"
        if row.get("result", "").lower() != "passed":
            errors.append(f"{where} has not passed")
        if not LINK.search(row.get("evidence", "")):
            errors.append(f"{where} has no link to the test run")
    rollback = "\n".join(delivery.sections(path).get("Rollback", []))
    errors += [f"{path.name} 'Rollback' needs one line: {name}: ..."
               for name in ("Trigger", "Steps", "Decided by")
               if len(delivery.one_line(rollback, name)) != 1]
    if full:
        rehearsed_lines = delivery.one_line(rollback, "Rehearsed on")
        match = (
            re.match(r"^(\d{4}-\d{2}-\d{2})(?:$|[ ,;()])", rehearsed_lines[0])
            if len(rehearsed_lines) == 1
            else None
        )
        rehearsed = a_date(match[1]) if match else None
        if not rehearsed or rehearsed > today:
            errors.append(f"{path.name} 'Rollback' needs one line: Rehearsed on: YYYY-MM-DD")
        errors += requirement_errors(path, "Changes", required)
    return errors + delivery.sign_off_errors(path, "record", allow_not_needed=False)


def always_errors(folder, required):
    """Rules that hold for unfinished files too."""
    errors = []
    for path in sorted(folder.glob("**/*.md")):
        if path.parent.name == "incidents":
            errors += review_errors(path, required)
        else:
            errors += delivery.personal_data(path)
    environments = folder / "environments.md"
    return errors + (access_errors(environments) if environments.exists() else [])


def gate_errors(folder, name, required_folder, design_folder, delivery_folder,
                min_profile, no_design, today):
    required, errors = requirements.structure(required_folder)
    profile = requirements.active_profile(required_folder)
    if no_design:
        errors += requirements.before_confirmation(required, required_folder, profile=profile)
        errors += requirements.confirmation(
            required_folder, items=required, min_profile=min_profile)
    else:
        errors = design.gate_problems(design_folder, required_folder, min_profile)[1]
        errors += design.agreement(design_folder)
    for wanted in PROFILE_FILES[profile]:
        errors += file_errors(folder, wanted, required, today)
    record = folder / "releases" / f"{name}.md"
    jira = delivery_folder / "releases" / f"{name}-production.md"
    if record.exists() and jira.exists():
        errors.append(f"keep one record for {name}: ops/releases/ or delivery/releases/, not both")
    elif jira.exists():
        errors += delivery.check_release(delivery_folder, name, "production", required)
    elif record.exists():
        errors += record_errors(record, profile, required, today)
    else:
        errors.append(f"missing ops/releases/{record.name}")
    return errors


def parse_args(args):
    options = {"--release": None, "--min-profile": None}
    flags = {"--gate": False, "--no-design-needed": False}
    i = 0
    while i < len(args):
        if args[i] in flags:
            flags[args[i]] = True
            i += 1
        elif args[i] in options and i + 1 < len(args):
            options[args[i]] = args[i + 1]
            i += 2
        else:
            return None, f"unknown or incomplete option: {args[i]}"
    name, profile = options["--release"], options["--min-profile"] or None
    if flags["--gate"] != (name is not None):
        return None, "--gate and --release NAME go together"
    if name is not None and not delivery.RELEASE_NAME.fullmatch(name):
        return None, f"not a valid release name: {name}"
    if profile and profile not in requirements.PROFILES:
        return None, f"unknown profile: {profile}"
    if (profile or flags["--no-design-needed"]) and not flags["--gate"]:
        return None, "--min-profile and --no-design-needed need --gate"
    return (name, profile, flags["--no-design-needed"]), None


def main(argv=None, folder=FOLDER, required_folder=requirements.FOLDER,
         design_folder=design.FOLDER, delivery_folder=delivery.FOLDER, today=None):
    parsed, err = parse_args(sys.argv[1:] if argv is None else argv)
    if err:
        print(err, file=sys.stderr)
        return 2
    name, min_profile, no_design = parsed
    if name is None and not folder.exists():
        print("OK: no operations files yet")
        return 0
    problems = always_errors(folder, requirements.structure(required_folder)[0])
    if name is not None:
        problems += gate_errors(folder, name, required_folder, design_folder, delivery_folder,
                                min_profile, no_design, today or datetime.date.today())
    problems = list(dict.fromkeys(problems))
    if problems:
        print("\n".join(problems))
        return 1
    print(f"OK: {name} is ready for a person to decide" if name else "OK: operations files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
