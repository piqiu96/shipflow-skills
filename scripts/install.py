#!/usr/bin/env python3
"""Install, check, or uninstall shipflow-skills for AI coding agents.

Uses Python standard library only. Supports symlink (default) and copy modes,
tracks managed skills via .shipflow-manifest.json, and never overwrites or
removes unrelated user skills without --force.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
MANIFEST_NAME = ".shipflow-manifest.json"

DEFAULT_TARGETS: dict[str, Path] = {
    "claude": Path.home() / ".claude" / "skills",
    "codex": Path.home() / ".codex" / "skills",
    "agents": Path.home() / ".agents" / "skills",
}


def discover_skills(root: Path = ROOT) -> list[Path]:
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return []
    return sorted(p.parent for p in skills_dir.glob("*/SKILL.md"))


def extract_description(skill_md: Path) -> str:
    lines = skill_md.read_text(encoding="utf-8").splitlines()
    if not lines or lines[0].strip() != "---":
        return ""
    for line in lines[1:]:
        if line.strip() == "---":
            break
        if line.startswith("description:"):
            return line.split(":", 1)[1].strip().strip('"').strip("'")
    return ""


def directory_digest(directory: Path) -> dict[str, str]:
    digests: dict[str, str] = {}
    for file_path in sorted(directory.rglob("*")):
        if not file_path.is_file():
            continue
        rel = file_path.relative_to(directory).as_posix()
        digests[rel] = hashlib.sha256(file_path.read_bytes()).hexdigest()
    return digests


def read_manifest(dest: Path) -> dict[str, object]:
    manifest_path = dest / MANIFEST_NAME
    if not manifest_path.is_file():
        return {}
    try:
        return json.loads(manifest_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return {}


def write_manifest(dest: Path, root: Path, mode: str, skill_names: list[str]) -> None:
    payload = {
        "package": "shipflow-skills",
        "schema_version": 1,
        "source_root": str(root.resolve()),
        "mode": mode,
        "skills": sorted(skill_names),
    }
    (dest / MANIFEST_NAME).write_text(
        json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def resolve_destinations(target: str | None, dest: Path | None) -> list[tuple[str, Path]]:
    if dest is not None:
        return [("custom", dest.expanduser().resolve())]
    chosen = target or "all"
    if chosen == "all":
        return [(name, path) for name, path in DEFAULT_TARGETS.items()]
    if chosen not in DEFAULT_TARGETS:
        raise ValueError(f"unsupported target {chosen!r}; choose from {sorted(DEFAULT_TARGETS)} or 'all'")
    return [(chosen, DEFAULT_TARGETS[chosen])]


def is_managed_entry(entry: Path, root: Path, managed_names: set[str]) -> bool:
    if entry.name in managed_names:
        return True
    if entry.is_symlink():
        try:
            target = entry.resolve(strict=False)
            return target.is_relative_to((root / "skills").resolve())
        except OSError:
            return False
    return False


def remove_entry(entry: Path) -> None:
    if entry.is_symlink() or entry.is_file():
        entry.unlink()
    elif entry.is_dir():
        shutil.rmtree(entry)


def install_to_dest(
    root: Path,
    dest: Path,
    mode: str,
    force: bool,
    prune: bool,
    dry_run: bool,
) -> list[str]:
    errors: list[str] = []
    skills = discover_skills(root)
    if not skills:
        return [f"no skills found under {root / 'skills'}"]

    manifest = read_manifest(dest)
    managed_names = set(manifest.get("skills", [])) if isinstance(manifest.get("skills"), list) else set()
    current_names = {s.name for s in skills}

    if not dry_run:
        dest.mkdir(parents=True, exist_ok=True)

    for skill_src in skills:
        target_path = dest / skill_src.name
        exists = target_path.exists() or target_path.is_symlink()
        if exists and not is_managed_entry(target_path, root, managed_names) and not force:
            errors.append(
                f"{target_path}: already exists and is not managed by shipflow-skills (re-run with --force to overwrite)"
            )
            continue

        if dry_run:
            print(f"[dry-run] {mode} {skill_src.name} -> {target_path}")
            continue

        if exists:
            remove_entry(target_path)

        if mode == "symlink":
            os.symlink(skill_src.resolve(), target_path, target_is_directory=True)
        elif mode == "copy":
            shutil.copytree(skill_src, target_path)
        else:
            errors.append(f"unsupported mode: {mode}")

    if prune:
        stale = sorted(managed_names - current_names)
        for name in stale:
            stale_path = dest / name
            if stale_path.exists() or stale_path.is_symlink():
                if dry_run:
                    print(f"[dry-run] prune {stale_path}")
                else:
                    remove_entry(stale_path)

    if not errors and not dry_run:
        write_manifest(dest, root, mode, sorted(current_names))
    return errors


def check_dest(root: Path, dest: Path) -> list[str]:
    errors: list[str] = []
    skills = discover_skills(root)
    manifest = read_manifest(dest)
    mode = manifest.get("mode", "symlink")

    if not dest.is_dir():
        return [f"{dest}: destination directory does not exist"]

    for skill_src in skills:
        target_path = dest / skill_src.name
        if not target_path.exists() and not target_path.is_symlink():
            errors.append(f"{target_path}: missing installed skill")
            continue
        if target_path.is_symlink():
            if not target_path.exists():
                errors.append(f"{target_path}: broken symlink")
            elif target_path.resolve() != skill_src.resolve():
                errors.append(
                    f"{target_path}: symlink points to {target_path.resolve()} instead of {skill_src.resolve()}"
                )
        elif mode == "copy" or target_path.is_dir():
            if directory_digest(target_path) != directory_digest(skill_src):
                errors.append(f"{target_path}: copied files drifted from {skill_src}")
        else:
            errors.append(f"{target_path}: unexpected file type")
    return errors


def uninstall_from_dest(root: Path, dest: Path, dry_run: bool) -> int:
    if not dest.is_dir():
        return 0
    manifest = read_manifest(dest)
    managed_names = set(manifest.get("skills", [])) if isinstance(manifest.get("skills"), list) else set()
    known_names = managed_names | {s.name for s in discover_skills(root)}

    removed = 0
    for name in sorted(known_names):
        entry = dest / name
        if not (entry.exists() or entry.is_symlink()):
            continue
        if not is_managed_entry(entry, root, managed_names):
            continue
        if dry_run:
            print(f"[dry-run] remove {entry}")
        else:
            remove_entry(entry)
        removed += 1

    manifest_path = dest / MANIFEST_NAME
    if manifest_path.is_file():
        if dry_run:
            print(f"[dry-run] remove {manifest_path}")
        else:
            manifest_path.unlink()
    return removed


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Manage shipflow-skills installation.")
    parser.add_argument("--root", type=Path, default=ROOT, help="Path to shipflow-skills repository root.")
    subparsers = parser.add_subparsers(dest="command", required=True)

    subparsers.add_parser("list", help="List available skills in shipflow-skills.")

    for action in ("install", "check", "uninstall"):
        sub = subparsers.add_parser(action, help=f"{action.capitalize()} shipflow-skills.")
        group = sub.add_mutually_exclusive_group()
        group.add_argument(
            "--target",
            choices=[*sorted(DEFAULT_TARGETS), "all"],
            default="all",
            help="Target client directory preset (default: all).",
        )
        group.add_argument("--dest", type=Path, help="Explicit destination skills directory.")
        if action == "install":
            sub.add_argument("--mode", choices=["symlink", "copy"], default="symlink", help="Install mode.")
            sub.add_argument("--force", action="store_true", help="Overwrite unmanaged existing directories.")
            sub.add_argument("--prune", action="store_true", help="Remove stale skills previously installed.")
        if action in ("install", "uninstall"):
            sub.add_argument("--dry-run", action="store_true", help="Preview changes without touching disk.")

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    root = args.root.resolve()

    if args.command == "list":
        skills = discover_skills(root)
        for skill in skills:
            desc = extract_description(skill / "SKILL.md")
            print(f"- {skill.name}: {desc}")
        print(f"\nTotal: {len(skills)} skill(s)")
        return 0

    destinations = resolve_destinations(args.target, args.dest)
    all_errors: list[str] = []

    if args.command == "install":
        for label, dest in destinations:
            errs = install_to_dest(
                root=root,
                dest=dest,
                mode=args.mode,
                force=args.force,
                prune=args.prune,
                dry_run=args.dry_run,
            )
            if errs:
                all_errors.extend(errs)
            elif not args.dry_run:
                print(f"installed shipflow-skills ({args.mode}) -> [{label}] {dest}")
    elif args.command == "check":
        for label, dest in destinations:
            errs = check_dest(root, dest)
            if errs:
                all_errors.extend(errs)
            else:
                print(f"ok [{label}] {dest}")
    elif args.command == "uninstall":
        for label, dest in destinations:
            count = uninstall_from_dest(root, dest, dry_run=args.dry_run)
            if not args.dry_run:
                print(f"uninstalled {count} skill(s) from [{label}] {dest}")

    if all_errors:
        for err in all_errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
