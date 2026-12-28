#!/usr/bin/env python3
"""Copy .agents/skills to .claude/skills and validate skill frontmatter.

With --check, only report differences and frontmatter errors without modifying files.
"""
import pathlib
import re
import shutil
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE, TARGET = ROOT / ".agents/skills", ROOT / ".claude/skills"
FRONTMATTER_RE = re.compile(r"\A---\n(.*?)\n---\n", re.S)


def files(folder):
    if not folder.exists():
        return {}
    return {
        p.relative_to(folder).as_posix(): p.read_bytes().replace(b"\r\n", b"\n")
        for p in folder.rglob("*")
        if p.is_file() and p.name != ".DS_Store"
    }


def validate_skills(folder=SOURCE):
    errors = []
    if not folder.exists():
        return [f"missing skills folder: {folder}"]
    for skill_dir in sorted(p for p in folder.iterdir() if p.is_dir()):
        skill_md = skill_dir / "SKILL.md"
        if not skill_md.exists():
            errors.append(f"{skill_dir.name}: missing SKILL.md")
            continue
        text = skill_md.read_text(encoding="utf-8").replace("\r\n", "\n")
        match = FRONTMATTER_RE.match(text)
        if not match:
            errors.append(f"{skill_dir.name}/SKILL.md: missing YAML frontmatter")
            continue
        fields = {}
        for line in match.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                fields[k.strip()] = v.strip()
        if fields.get("name") != skill_dir.name:
            errors.append(
                f"{skill_dir.name}/SKILL.md: frontmatter name {fields.get('name')!r} "
                f"does not match directory {skill_dir.name!r}"
            )
        if not fields.get("description"):
            errors.append(f"{skill_dir.name}/SKILL.md: missing description")
    return errors


def main(argv=None, source=SOURCE, target=TARGET):
    args = sys.argv[1:] if argv is None else argv
    frontmatter_errors = validate_skills(source)
    if "--check" in args:
        a, b = files(source), files(target)
        different = sorted(k for k in a.keys() | b.keys() if a.get(k) != b.get(k))
        problems = frontmatter_errors + [f"differs: {k}" for k in different]
        print("\n".join(problems) if problems else f"OK: {len(a)} files match")
        return 1 if problems else 0

    if frontmatter_errors:
        print("\n".join(frontmatter_errors), file=sys.stderr)
        return 1

    shutil.rmtree(target, ignore_errors=True)
    shutil.copytree(source, target, ignore=shutil.ignore_patterns(".DS_Store"))
    print(f"Copied {len(files(target))} files to .claude/skills")
    return 0


if __name__ == "__main__":
    sys.exit(main())
