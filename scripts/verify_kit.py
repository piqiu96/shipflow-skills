#!/usr/bin/env python3
"""Static verification gate for shipflow-skills.

Uses Python standard library only. Checks:
1. Every skills/*/SKILL.md has valid frontmatter and matches its directory name.
2. Every referenced references/* or templates/* file exists inside its skill package.
3. Skills and examples contain no hardcoded local user paths.
4. Example .ai/flow-profile.yaml files declare valid schema_version and preset values.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path
from urllib.parse import unquote


ROOT = Path(__file__).resolve().parents[1]
SKILL_NAME_RE = re.compile(r"^[a-z][a-z0-9-]*$")
PACKAGE_REF_RE = re.compile(
    r'\]\(\s*(?:<([^>]+)>|([^\s)]+))(?:\s+"[^"]*")?\s*\)'
    r'|`([^`\n]+)`'
    r'|(?<![\w./-])((?:\./)?(?:references|templates)/[^\s`，。；、,;)]+)'
)
EXAMPLE_PREFIX_RE = re.compile(r"(?:\bexamples?|\bfor example|\be\.g\.|示例|例如)\s*[:,：，]?\s*$", re.I)
LOCAL_PATH_RE = re.compile(r"(?:/Users/[A-Za-z0-9._-]+/|[A-Za-z]:\\Users\\[A-Za-z0-9._-]+\\)")
VALID_PRESETS = frozenset({"single-web", "single-agent", "multi-repo"})


def parse_frontmatter(path: Path) -> dict[str, str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        raise ValueError("missing frontmatter start")
    try:
        end = lines[1:].index("---") + 1
    except ValueError as exc:
        raise ValueError("missing frontmatter end") from exc

    data: dict[str, str] = {}
    for line in lines[1:end]:
        if not line.strip():
            continue
        if ":" not in line:
            raise ValueError(f"invalid frontmatter line: {line}")
        key, value = line.split(":", 1)
        data[key.strip()] = value.strip().strip('"').strip("'")
    return data


def check_package_refs(path: Path, rel: Path) -> list[str]:
    errors: list[str] = []
    fence = ""
    for lineno, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        marker = re.match(r"^\s*(`{3,}|~{3,})", line)
        if marker:
            if not fence:
                fence = marker.group(1)
            elif marker.group(1).startswith(fence):
                fence = ""
            continue
        if fence:
            continue

        for match in PACKAGE_REF_RE.finditer(line):
            if (match.group(3) or match.group(4)) and EXAMPLE_PREFIX_RE.search(line[: match.start()]):
                continue
            target = next(value for value in match.groups() if value is not None)
            if match.group(4):
                target = target.rstrip(".")
            target = unquote(target.partition("#")[0]).removeprefix("./")
            if not target.startswith(("references/", "templates/")):
                continue
            if any(char in target for char in "<>*?[]{}") or target.endswith("/"):
                continue
            resolved = path.parent / target
            if not resolved.resolve().is_relative_to(path.parent.resolve()) or not resolved.is_file():
                errors.append(f"{rel}:{lineno}: missing skill package resource {target!r}")
    return errors


def check_local_path_leaks(root: Path) -> list[str]:
    errors: list[str] = []
    scan_roots = [root / "skills", root / "examples"]
    for scan_root in scan_roots:
        if not scan_root.is_dir():
            continue
        for file_path in sorted(scan_root.rglob("*")):
            if not file_path.is_file():
                continue
            rel = file_path.relative_to(root)
            for lineno, line in enumerate(file_path.read_text(encoding="utf-8").splitlines(), 1):
                if LOCAL_PATH_RE.search(line):
                    errors.append(f"{rel}:{lineno}: hardcoded local user path detected")
    return errors


def check_examples(root: Path) -> list[str]:
    errors: list[str] = []
    examples_dir = root / "examples"
    if not examples_dir.is_dir():
        return errors
    profiles = sorted(examples_dir.glob("*/.ai/flow-profile.yaml"))
    if not profiles:
        return ["examples/ contains no */.ai/flow-profile.yaml samples"]
    for profile in profiles:
        rel = profile.relative_to(root)
        text = profile.read_text(encoding="utf-8")
        if "schema_version: 1" not in text:
            errors.append(f"{rel}: missing 'schema_version: 1'")
        preset_match = re.search(r"^preset:\s*([a-z0-9-]+)\s*$", text, re.MULTILINE)
        if not preset_match:
            errors.append(f"{rel}: missing preset field")
        elif preset_match.group(1) not in VALID_PRESETS:
            errors.append(f"{rel}: invalid preset {preset_match.group(1)!r}")
    return errors


def verify_repository(root: Path = ROOT) -> tuple[list[str], int]:
    errors: list[str] = []
    skills_dir = root / "skills"
    skill_files = sorted(skills_dir.glob("*/SKILL.md")) if skills_dir.is_dir() else []
    if not skill_files:
        errors.append("no skills/*/SKILL.md files found")

    names: set[str] = set()
    for path in skill_files:
        rel = path.relative_to(root)
        errors.extend(check_package_refs(path, rel))
        try:
            meta = parse_frontmatter(path)
        except ValueError as exc:
            errors.append(f"{rel}: {exc}")
            continue

        name = meta.get("name", "")
        description = meta.get("description", "")
        if not name:
            errors.append(f"{rel}: missing name")
        elif not SKILL_NAME_RE.match(name):
            errors.append(f"{rel}: invalid name {name!r}")
        elif name in names:
            errors.append(f"{rel}: duplicate name {name!r}")
        else:
            names.add(name)

        if not description:
            errors.append(f"{rel}: missing description")

        expected_dir = path.parent.name
        if name and name != expected_dir:
            errors.append(f"{rel}: frontmatter name {name!r} does not match directory {expected_dir!r}")

    errors.extend(check_local_path_leaks(root))
    errors.extend(check_examples(root))
    return errors, len(skill_files)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify shipflow-skills repository integrity.")
    parser.add_argument("--root", type=Path, default=ROOT, help="Repository root to verify.")
    args = parser.parse_args(argv)

    errors, count = verify_repository(args.root.resolve())
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"shipflow-skills verified: {count} skill(s), examples & anti-leak checks passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
