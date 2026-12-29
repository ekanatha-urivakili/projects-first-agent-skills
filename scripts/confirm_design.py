#!/usr/bin/env python3
"""A person runs this to agree to the design as it is now. AI tools must not."""
import datetime
import json
import sys

import check_design as design
import check_requirements as requirements


def main(folder=design.FOLDER, required_folder=requirements.FOLDER, argv=()):
    args = list(argv)
    if args:
        print(f"unknown option: {args[0]}", file=sys.stderr)
        return 2
    items, problems = design.gate_problems(folder, required_folder)
    if problems:
        print("Not ready to agree:\n" + "\n".join(problems))
        return 1
    if not sys.stdin.isatty():
        print(
            "Run this yourself in a terminal: it asks you to type your name.",
            file=sys.stderr,
        )
        return 1
    for key, item in items.items():
        if key.startswith("IM-") and item["kind"] == "High":
            print(f"[{key}] {item['text']}")
    for key, item in items.items():
        if key.startswith("PH-"):
            print(f"[{key}] {item['text']}\n  Rollback: {item['details']['Rollback']}")
    files = design.agreed_digests(folder)
    print(f"{len(items)} design items in {len(files)} files.")
    name = input(
        "I have read the design and want it built. Type your name to agree: "
    ).strip()
    if not name:
        print("Not agreed.", file=sys.stderr)
        return 1
    (folder / "confirmation.json").write_text(
        json.dumps(
            {
                "agreed_by": name,
                "date": datetime.date.today().isoformat(),
                "files": files,
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print("Agreed. Any later change to the design, except recorded results, needs this again.")
    return 0


if __name__ == "__main__":
    sys.exit(main(argv=sys.argv[1:]))
