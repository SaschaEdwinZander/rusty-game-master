#!/usr/bin/env python3
"""Installs rusty-game-master skills as symlinks (or junctions on Windows)."""

from __future__ import annotations

import argparse
import os
import pathlib
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
SKILLS_SRC = REPO_ROOT / "skills"

AGENT_PRESETS = {
    "antigravity": (".gemini", "config", "skills"),
    "claude": (".claude", "skills"),
    "opencode": (".config", "opencode", "skills"),
    "agents": (".agents", "skills"),
}


def resolve_agent_dir(agent: str) -> pathlib.Path:
    parts = AGENT_PRESETS[agent]
    return pathlib.Path.home().joinpath(*parts)


def is_link(path: pathlib.Path) -> bool:
    return path.is_symlink() or (
        hasattr(os.path, "isjunction") and os.path.isjunction(path)
    )


def remove_link(dest: pathlib.Path) -> None:
    try:
        dest.unlink()
    except PermissionError:
        if os.name == "nt":
            dest.rmdir()
        else:
            raise


def create_link(skill_dir: pathlib.Path, dest: pathlib.Path) -> None:
    try:
        os.symlink(skill_dir, dest, target_is_directory=True)
    except OSError:
        if os.name != "nt":
            raise
        subprocess.run(
            ["cmd", "/c", "mklink", "/J", str(dest), str(skill_dir)],
            check=True,
            capture_output=True,
            text=True,
        )


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description=(
            "Installs rusty-game-master skills as symlinks "
            "(falling back to NTFS junctions on Windows) into an agent skills directory."
        )
    )
    parser.add_argument(
        "--agent",
        choices=tuple(AGENT_PRESETS),
        default="antigravity",
        help="Preset target directory (default: antigravity)",
    )
    parser.add_argument(
        "--target",
        type=pathlib.Path,
        help="Explicit destination skills directory (overrides --agent)",
    )
    parser.add_argument(
        "--uninstall",
        action="store_true",
        help="Remove links pointing into this repository",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Print actions without modifying the filesystem",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    target_dir = args.target if args.target is not None else resolve_agent_dir(args.agent)

    if not args.uninstall:
        if args.dry_run:
            print(f"[dry-run] mkdir -p {target_dir}")
        else:
            target_dir.mkdir(parents=True, exist_ok=True)

    status = 0
    for skill_dir in sorted(p for p in SKILLS_SRC.iterdir() if p.is_dir() and (p / "SKILL.md").is_file()):
        skill_dir_resolved = skill_dir.resolve()
        dest = target_dir / skill_dir.name

        if args.uninstall:
            if is_link(dest):
                resolved = dest.resolve()
                if resolved == skill_dir_resolved:
                    print(f"Removing link: {dest}")
                    if args.dry_run:
                        print(f"[dry-run] remove {dest}")
                    else:
                        remove_link(dest)
                else:
                    print(f"Skipping {dest} (points elsewhere: {resolved})", file=sys.stderr)
            continue

        if dest.exists() and not is_link(dest):
            print(
                f"ERROR: {dest} already exists and is not a link. Refusing to overwrite.",
                file=sys.stderr,
            )
            status = 1
            continue

        if is_link(dest):
            resolved = dest.resolve()
            if resolved == skill_dir_resolved:
                print(f"Already linked: {dest} -> {skill_dir_resolved}")
                continue
            print(
                f"ERROR: {dest} is a link pointing elsewhere ({resolved}). Refusing to overwrite.",
                file=sys.stderr,
            )
            status = 1
            continue

        print(f"Linking: {dest} -> {skill_dir_resolved}")
        if args.dry_run:
            print(f"[dry-run] link {dest} -> {skill_dir_resolved}")
        else:
            create_link(skill_dir_resolved, dest)

    return status


if __name__ == "__main__":
    raise SystemExit(main())
