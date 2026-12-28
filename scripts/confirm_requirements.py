#!/usr/bin/env python3
"""A person runs this to confirm the requirements as they are now. AI tools must not."""
import datetime, json, sys

from check_requirements import CONFIRMED, FOLDER, before_confirmation, digest, structure

items, errors = structure()
errors += before_confirmation(items)
if errors:
    print("Not ready to confirm:\n" + "\n".join(errors))
    sys.exit(1)
if not sys.stdin.isatty():
    sys.exit("Run this yourself in a terminal: it asks you to type your name.")
print(f"{len(items)} requirements in {len(CONFIRMED)} files.")
name = input("I have read them and they are what I want built. Type your name to confirm: ").strip()
if not name:
    sys.exit("Not confirmed.")
(FOLDER / "confirmation.json").write_text(json.dumps({
    "confirmed_by": name,
    "date": datetime.date.today().isoformat(),
    "files": {n: digest(FOLDER / n) for n in CONFIRMED},
}, indent=2) + "\n", encoding="utf-8")
print("Confirmed. Any later change to these files needs a new confirmation.")
