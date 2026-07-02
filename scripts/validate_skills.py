#!/usr/bin/env python3
"""Validate the skill catalogue without third-party dependencies."""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKILLS = ROOT / "skills"
README = ROOT / "README.md"
REQUIRED_FIELDS = ("name", "description", "version", "author")
FIELD_PATTERN = re.compile(r"^([a-z][a-z0-9_-]*):\s*(.*)$")


def parse_frontmatter(path: Path) -> tuple[dict[str, str], list[str]]:
    lines = path.read_text(encoding="utf-8").splitlines()
    errors: list[str] = []
    if not lines or lines[0] != "---":
        return {}, [f"{path.relative_to(ROOT)}: missing opening frontmatter delimiter"]

    try:
        closing_index = lines.index("---", 1)
    except ValueError:
        return {}, [f"{path.relative_to(ROOT)}: missing closing frontmatter delimiter"]

    fields: dict[str, str] = {}
    for line in lines[1:closing_index]:
        match = FIELD_PATTERN.match(line)
        if match is None:
            continue
        key, value = match.groups()
        fields[key] = value.strip().strip("\"'")

    for field in REQUIRED_FIELDS:
        if not fields.get(field):
            errors.append(f"{path.relative_to(ROOT)}: missing {field}")
    return fields, errors


def validate() -> list[str]:
    errors: list[str] = []
    names: dict[str, Path] = {}
    readme = README.read_text(encoding="utf-8")
    skill_files = sorted(SKILLS.glob("*/*/SKILL.md"))

    if not skill_files:
        return ["skills: no SKILL.md files found"]

    for skill_file in skill_files:
        fields, frontmatter_errors = parse_frontmatter(skill_file)
        errors.extend(frontmatter_errors)
        name = fields.get("name")
        if name is None:
            continue

        directory_name = skill_file.parent.name
        if name != directory_name:
            errors.append(
                f"{skill_file.relative_to(ROOT)}: name {name!r} does not match "
                f"directory {directory_name!r}"
            )

        normalized_name = name.casefold()
        previous = names.get(normalized_name)
        if previous is not None:
            errors.append(
                f"{skill_file.relative_to(ROOT)}: duplicate name {name!r}; "
                f"first used by {previous.relative_to(ROOT)}"
            )
        else:
            names[normalized_name] = skill_file

        relative_directory = skill_file.parent.relative_to(ROOT).as_posix()
        if f"]({relative_directory}/)" not in readme:
            errors.append(
                f"{skill_file.relative_to(ROOT)}: missing README catalogue link"
            )

    return errors


def main() -> int:
    errors = validate()
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1

    skill_count = len(list(SKILLS.glob("*/*/SKILL.md")))
    print(f"Validated {skill_count} skills.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
