#!/usr/bin/env python3
"""Decide which gates a pull request needs, and run them.

  --base SHA           commit the pull request is compared with (required)
  --head SHA           commit to check (default: HEAD, which must be checked out)
  --min-profile P      lowest governance profile allowed (an empty value is ignored)
  --no-design-needed   a person labelled this as a fix that restores agreed behaviour
  --kit-repository     this is the kit itself, so new kit scripts and workflows are allowed

CI runs this file and the gates from the base commit, so a pull request can't edit the
check that judges it. Requirement and design files are read from the current directory.
"""
import os
import pathlib
import re
import subprocess
import sys

import check_design as design
import check_requirements as requirements

SCRIPTS = (
    "check_changes",
    "check_delivery",
    "check_design",
    "check_evidence",
    "check_release",
    "check_requirements",
    "confirm_design",
    "confirm_requirements",
    "install",
    "make_gifs",
    "report_status",
    "sync_skills",
)
KIT_FILES = {
    "AGENTS.md",
    "CLAUDE.md",
    "README.md",
    "DISCLAIMER.md",
    "CONTRIBUTING.md",
    "CODE_OF_CONDUCT.md",
    "SECURITY.md",
    "CHANGELOG.md",
    "LICENSE",
    ".gitattributes",
    ".gitignore",
    ".agents/kit-manifest.json",
    ".claude/settings.json",
    ".github/CODEOWNERS",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/copilot-instructions.md",
    ".github/dependabot.yml",
    ".github/workflows/requirements.yml",
    "requirements/confirmation.json",
    *(f"scripts/{name}.py" for name in SCRIPTS),
    *(f"scripts/tests/test_{name}.py" for name in SCRIPTS),
}
# Only documents, pictures and agent skills. Everything else, such as a deployment script, is
# product code.
KIT_PATTERNS = re.compile(
    r"\.(?:agents|claude)/skills/(?:.+\.md|dev-e2e-playwright/(?:example\.spec|evidence|playwright\.config)\.ts)"
    r"|\.cursor/rules/.+\.mdc"
    r"|\.github/(?:instructions|prompts)/.+\.md"
    r"|\.github/ISSUE_TEMPLATE/.+\.(?:md|yml)"
    r"|docs/.+\.(?:md|pdf|png|jpe?g|gif|mp4)"
    r"|(?:policies|domains|requirements|delivery|ops)/.+\.md",
    re.S,
)
DESIGN_FILES = re.compile(r"design/(?:.+\.md|confirmation\.json)", re.S)
CONFIRMATIONS = ("requirements/confirmation.json", "design/confirmation.json")
# A person should look closely at any change to these.
SENSITIVE = {
    *CONFIRMATIONS,
    ".claude/settings.json",
    ".github/CODEOWNERS",
    ".github/workflows/requirements.yml",
    *(f"scripts/{name}.py" for name in SCRIPTS),
}


def classify(path, kit_repository=False):
    if DESIGN_FILES.fullmatch(path):
        return "design"
    if path in KIT_FILES or KIT_PATTERNS.fullmatch(path):
        return "kit"
    if kit_repository and re.fullmatch(r"scripts/.+\.py|\.github/workflows/.+\.yml", path, re.S):
        return "kit"
    return "product"


def changed_paths(base, head="HEAD", root="."):
    # Three dots: only what the pull request adds since it left the base branch.
    out = subprocess.run(
        ["git", "diff", "--name-only", "--no-renames", "-z", f"{base}...{head}", "--"],
        cwd=root,
        check=True,
        capture_output=True,
    ).stdout
    return [os.fsdecode(name) for name in out.split(b"\0") if name]


def gates(paths, root, min_profile=None, no_design=False, kit_repository=False):
    for name in sorted(SENSITIVE.intersection(paths)):
        print(f"REVIEW {name}: this file controls the gates or records an approval")
    kinds = {classify(path, kit_repository) for path in paths}
    if not kinds - {"kit"}:
        print("OK: no design or product change")
        return 0
    args = ["--gate"] + (["--min-profile", min_profile] if min_profile else [])
    failed = requirements.main(args, root / "requirements")
    if "product" in kinds:
        together = [name for name in CONFIRMATIONS if name in paths]
        if together:
            failed = 1
            print(
                f"{', '.join(together)} changed together with product code: merge the "
                "confirmation in its own pull request first, so a person approves it"
            )
        if no_design and "design" not in kinds:
            print("Design gate skipped: a person added the no-design-needed label")
        else:
            failed = design.main(args, root / "design", root / "requirements") or failed
    return 1 if failed else 0


def parse_args(args):
    options = {"--base": None, "--head": "HEAD", "--min-profile": None}
    flags = {"--no-design-needed": False, "--kit-repository": False}
    i = 0
    while i < len(args):
        if args[i] in flags:
            flags[args[i]] = True
            i += 1
        elif args[i] in options:
            if i + 1 >= len(args):
                return None, f"{args[i]} requires a value"
            options[args[i]] = args[i + 1]
            i += 2
        else:
            return None, f"unknown option: {args[i]}"
    if not options["--base"]:
        return None, "missing required option: --base SHA"
    for name in ("--base", "--head"):
        if ".." in options[name] or not re.fullmatch(r"[A-Za-z0-9][\w./-]*", options[name]):
            return None, f"{name} is not a commit"
    profile = options["--min-profile"] or None
    if profile and profile not in requirements.PROFILES:
        return None, f"unknown profile: {profile}"
    options["--min-profile"] = profile
    return {**options, **flags}, None


def main(argv=None, root=None):
    options, err = parse_args(sys.argv[1:] if argv is None else argv)
    if err:
        print(err, file=sys.stderr)
        return 2
    root = pathlib.Path(root or ".")
    try:
        paths = changed_paths(options["--base"], options["--head"], root)
    except (OSError, subprocess.CalledProcessError):
        print("could not compare the commits: fetch the full history first", file=sys.stderr)
        return 1
    return gates(
        paths,
        root,
        min_profile=options["--min-profile"],
        no_design=options["--no-design-needed"],
        kit_repository=options["--kit-repository"],
    )


if __name__ == "__main__":
    sys.exit(main())
