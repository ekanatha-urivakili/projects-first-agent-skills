#!/usr/bin/env python3
"""Safely install or update Projects First Agent Skills in an existing repository.

Usage:
  python3 scripts/install.py --target /path/to/repo [--dry-run]

Safety guarantees:
  - Never overwrites existing AGENTS.md, CLAUDE.md, or .github/copilot-instructions.md;
    merges using idempotent sentinel markers instead.
  - Deep-merges .claude/settings.json permissions.deny without dropping existing rules.
  - Never modifies or deletes existing user files in requirements/ or design/.
  - Supports --dry-run to preview every change before touching disk.
"""
import json
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
START_MARKER = "<!-- projects-first-agent-skills:start -->"
END_MARKER = "<!-- projects-first-agent-skills:end -->"
MARKER_RE = re.compile(
    re.escape(START_MARKER) + r".*?" + re.escape(END_MARKER),
    re.S,
)

COPY_DIRS = (
    ".agents/skills",
    ".claude/skills",
    ".cursor/rules",
    ".github/instructions",
    ".github/prompts",
    "policies",
    "domains",
    "scripts",
)
MERGE_MD_FILES = (
    "AGENTS.md",
    "CLAUDE.md",
    ".github/copilot-instructions.md",
)
WORKFLOW_FILE = ".github/workflows/requirements.yml"
CLAUDE_SETTINGS = ".claude/settings.json"


def _iter_files(folder):
    for path in sorted(folder.rglob("*")):
        if not path.is_file():
            continue
        if path.name == ".DS_Store" or "__pycache__" in path.parts or path.suffix == ".pyc":
            continue
        yield path


def merge_markdown(existing_text, kit_text):
    """Idempotently merge kit markdown into an existing file using sentinel markers."""
    kit_stripped = kit_text.strip()
    if existing_text.strip() == kit_stripped:
        return existing_text, "SKIP"
    # Special case: CLAUDE.md only imports @AGENTS.md
    if kit_stripped == "@AGENTS.md" and any(
        line.strip() == "@AGENTS.md" for line in existing_text.splitlines()
    ):
        return existing_text, "SKIP"
    block = f"{START_MARKER}\n{kit_stripped}\n{END_MARKER}"
    if MARKER_RE.search(existing_text):
        updated = MARKER_RE.sub(lambda _: block, existing_text, count=1)
        return updated, ("SKIP" if updated == existing_text else "MERGE")
    if not existing_text.strip():
        return block + "\n", "MERGE"
    return existing_text.rstrip() + "\n\n" + block + "\n", "MERGE"


def merge_claude_settings(existing_text, kit_text):
    """Merge kit permissions.deny entries into existing .claude/settings.json."""
    try:
        existing = json.loads(existing_text)
        kit = json.loads(kit_text)
    except ValueError as exc:
        raise ValueError(f"invalid JSON in {CLAUDE_SETTINGS}: {exc}") from exc
    if not isinstance(existing, dict) or not isinstance(kit, dict):
        raise ValueError(f"{CLAUDE_SETTINGS} must contain a JSON object")

    perms = existing.get("permissions")
    if perms is None:
        perms = {}
        existing["permissions"] = perms
    if not isinstance(perms, dict):
        raise ValueError(f"{CLAUDE_SETTINGS}: 'permissions' must be a JSON object")

    deny = perms.get("deny")
    if deny is None:
        deny = []
        perms["deny"] = deny
    if not isinstance(deny, list):
        raise ValueError(f"{CLAUDE_SETTINGS}: 'permissions.deny' must be a list")

    added = False
    for rule in kit.get("permissions", {}).get("deny", []):
        if rule not in deny:
            deny.append(rule)
            added = True
    if not added:
        return existing_text, "SKIP"
    return json.dumps(existing, indent=2) + "\n", "MERGE"


def install(target, source=ROOT, dry_run=False):
    target = pathlib.Path(target).resolve()
    source = pathlib.Path(source).resolve()
    if not target.exists() or not target.is_dir():
        raise ValueError(f"target directory does not exist: {target}")
    if target == source or source in target.parents:
        raise ValueError("target directory cannot be inside the kit repository")

    actions = []

    def record(action, rel_path):
        actions.append(f"{action} {rel_path}")

    # 1. Copy kit directories
    for rel_dir in COPY_DIRS:
        src_dir = source / rel_dir
        if not src_dir.exists():
            continue
        for src_file in _iter_files(src_dir):
            rel = src_file.relative_to(source).as_posix()
            dst_file = target / rel
            src_bytes = src_file.read_bytes()
            if dst_file.exists():
                if dst_file.read_bytes() == src_bytes:
                    continue
                record("UPDATE", rel)
            else:
                record("CREATE", rel)
            if not dry_run:
                dst_file.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_file, dst_file)

    # 2. Copy CI workflow without touching other workflows
    src_wf = source / WORKFLOW_FILE
    if src_wf.exists():
        dst_wf = target / WORKFLOW_FILE
        src_bytes = src_wf.read_bytes()
        if not dst_wf.exists():
            record("CREATE", WORKFLOW_FILE)
            if not dry_run:
                dst_wf.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src_wf, dst_wf)
        elif dst_wf.read_bytes() != src_bytes:
            record("UPDATE", WORKFLOW_FILE)
            if not dry_run:
                shutil.copy2(src_wf, dst_wf)

    # 3. Ensure requirements/open-questions.md starter exists (never overwrite existing files)
    req_starter = "requirements/open-questions.md"
    src_req_starter = source / req_starter
    dst_req_starter = target / req_starter
    if src_req_starter.exists() and not dst_req_starter.exists():
        record("CREATE", req_starter)
        if not dry_run:
            dst_req_starter.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src_req_starter, dst_req_starter)

    # 4. Merge markdown instruction files safely
    for rel_md in MERGE_MD_FILES:
        src_md = source / rel_md
        if not src_md.exists():
            continue
        dst_md = target / rel_md
        kit_text = src_md.read_text(encoding="utf-8")
        if not dst_md.exists():
            record("CREATE", rel_md)
            if not dry_run:
                dst_md.parent.mkdir(parents=True, exist_ok=True)
                dst_md.write_text(kit_text, encoding="utf-8")
        else:
            existing_text = dst_md.read_text(encoding="utf-8")
            merged, status = merge_markdown(existing_text, kit_text)
            record(status, rel_md)
            if status == "MERGE" and not dry_run:
                dst_md.write_text(merged, encoding="utf-8")

    # 5. Deep-merge .claude/settings.json permissions.deny
    src_settings = source / CLAUDE_SETTINGS
    if src_settings.exists():
        dst_settings = target / CLAUDE_SETTINGS
        kit_text = src_settings.read_text(encoding="utf-8")
        if not dst_settings.exists():
            record("CREATE", CLAUDE_SETTINGS)
            if not dry_run:
                dst_settings.parent.mkdir(parents=True, exist_ok=True)
                dst_settings.write_text(kit_text, encoding="utf-8")
        else:
            existing_text = dst_settings.read_text(encoding="utf-8")
            merged, status = merge_claude_settings(existing_text, kit_text)
            record(status, CLAUDE_SETTINGS)
            if status == "MERGE" and not dry_run:
                dst_settings.write_text(merged, encoding="utf-8")

    return actions


def parse_args(args):
    target = None
    dry_run = False
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--dry-run":
            dry_run = True
        elif arg == "--target":
            if i + 1 >= len(args):
                return None, "--target requires a directory path"
            target = args[i + 1]
            i += 1
        else:
            return None, f"unknown option: {arg}"
        i += 1
    if not target:
        return None, "missing required option: --target /path/to/repo"
    return (target, dry_run), None


def main(argv=None, source=ROOT):
    args = sys.argv[1:] if argv is None else argv
    parsed, err = parse_args(args)
    if err:
        print(err, file=sys.stderr)
        return 2
    target, dry_run = parsed
    try:
        actions = install(target, source=source, dry_run=dry_run)
    except (ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    prefix = "[dry-run] " if dry_run else ""
    if not actions:
        print(f"{prefix}Already up to date.")
    else:
        for line in actions:
            print(f"{prefix}{line}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
