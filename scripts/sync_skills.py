#!/usr/bin/env python3
"""Copy .agents/skills to .claude/skills. With --check, only report differences."""
import pathlib, shutil, sys

root = pathlib.Path(__file__).resolve().parent.parent
source, target = root / ".agents/skills", root / ".claude/skills"


def files(folder):
    return {p.relative_to(folder).as_posix(): p.read_bytes().replace(b"\r\n", b"\n")
            for p in folder.rglob("*") if p.is_file() and p.name != ".DS_Store"}


if "--check" in sys.argv:
    a, b = files(source), files(target)
    different = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
    print("\n".join(f"differs: {k}" for k in different) or f"OK: {len(a)} files match")
    sys.exit(1 if different else 0)

shutil.rmtree(target, ignore_errors=True)
shutil.copytree(source, target)
print(f"Copied {len(files(target))} files to .claude/skills")
