#!/usr/bin/env python3
"""A person runs this to confirm the requirements as they are now. AI tools must not.

Options:
  --profile lite|standard|strict   Choose governance profile (default: strict, or the
                                   previously confirmed profile when using --delta).
  --delta                          Review and re-confirm only what changed since the
                                   last confirmation.json.
"""
import datetime
import json
import sys

from check_requirements import (
    DEFAULT_PROFILE,
    FOLDER,
    PROFILES,
    before_confirmation,
    diff_confirmation,
    digest,
    item_digests,
    load_confirmation,
    structure,
    tracked_files,
)


def parse_args(args):
    profile = None
    delta = False
    i = 0
    while i < len(args):
        arg = args[i]
        if arg == "--delta":
            delta = True
        elif arg == "--profile":
            if i + 1 >= len(args):
                return None, f"--profile requires one of: {', '.join(PROFILES)}"
            value = args[i + 1]
            if value not in PROFILES:
                return None, f"unknown profile: {value} (choose from {', '.join(PROFILES)})"
            profile = value
            i += 1
        else:
            return None, f"unknown option: {arg}"
        i += 1
    return (profile, delta), None


def format_delta(items, changed_files, added, changed, removed, old_profile, new_profile):
    lines = []
    if old_profile != new_profile:
        lines.append(f"Profile change: {old_profile} -> {new_profile}")
    if changed_files:
        lines.append("Changed files: " + ", ".join(changed_files))
    for label, ids in (("Added", added), ("Changed", changed)):
        if ids:
            lines.append(f"{label} requirements:")
            for req_id in ids:
                item = items[req_id]
                lines.append(f"  - [{req_id}] {item['text']}")
                for _, criterion in item["ac"]:
                    lines.append(f"    AC: {criterion}")
    if removed:
        lines.append("Removed requirements: " + ", ".join(removed))
    if not added and not changed and not removed and changed_files:
        lines.append("Non-ID prose changed in the listed files.")
    return "\n".join(lines)


def main(folder=FOLDER, argv=()):
    args = list(argv)
    parsed, err = parse_args(args)
    if err:
        print(err, file=sys.stderr)
        return 2
    cli_profile, delta = parsed

    previous = None
    old_profile = DEFAULT_PROFILE
    if delta:
        previous, prev_errors = load_confirmation(folder)
        if prev_errors or previous is None:
            print(
                "Cannot run --delta without an existing valid confirmation.json:\n"
                + "\n".join(prev_errors),
                file=sys.stderr,
            )
            return 1
        old_profile = previous.get("profile", DEFAULT_PROFILE)
        profile = cli_profile or old_profile
    else:
        profile = cli_profile or DEFAULT_PROFILE

    items, errors = structure(folder)
    errors += before_confirmation(items, folder, profile=profile)
    if errors:
        print("Not ready to confirm:\n" + "\n".join(errors))
        return 1
    if not sys.stdin.isatty():
        print(
            "Run this yourself in a terminal: it asks you to type your name.",
            file=sys.stderr,
        )
        return 1

    files_to_confirm = tracked_files(folder, profile)
    if delta:
        saved_files = previous["files"]
        changed_files = [
            name
            for name in files_to_confirm
            if saved_files.get(name) != digest(folder / name)
        ]
        for name in sorted(saved_files):
            if name not in files_to_confirm and not (folder / name).exists():
                changed_files.append(name)
        saved_items = previous.get("items") or {}
        added, changed, removed = diff_confirmation(items, saved_items)
        if not changed_files and old_profile == profile:
            print("No changes since last confirmation.")
            return 0
        print(
            format_delta(
                items, changed_files, added, changed, removed, old_profile, profile
            )
        )
        prompt = (
            "I have read these changes and want them built. "
            "Type your name to confirm: "
        )
    else:
        print(f"{len(items)} requirements in {len(files_to_confirm)} files (profile: {profile}).")
        prompt = (
            "I have read them and they are what I want built. "
            "Type your name to confirm: "
        )

    name = input(prompt).strip()
    if not name:
        print("Not confirmed.", file=sys.stderr)
        return 1
    (folder / "confirmation.json").write_text(
        json.dumps(
            {
                "profile": profile,
                "confirmed_by": name,
                "date": datetime.date.today().isoformat(),
                "files": {n: digest(folder / n) for n in files_to_confirm},
                "items": item_digests(items),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print("Confirmed. Any later change to these files needs a new confirmation.")
    return 0


if __name__ == "__main__":
    sys.exit(main(argv=sys.argv[1:]))
