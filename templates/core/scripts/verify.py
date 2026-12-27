#!/usr/bin/env python3
"""Cross-platform single verification suite for the repository (Python 3 stdlib)."""

from __future__ import annotations

import argparse
import os
import pathlib
import shutil
import subprocess
import sys


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Runs the repository's single verification suite."
    )
    parser.add_argument(
        "-q",
        "--quiet",
        action="store_true",
        help="Print one PASS line per check; dump full logs only on failure",
    )
    return parser.parse_args()


def run_step(label: str, cmd: list[str], quiet: bool) -> None:
    if quiet:
        result = subprocess.run(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            check=False,
        )
        if result.returncode == 0:
            print(f"PASS: {label}")
            return
        print(f"FAIL: {label}", file=sys.stderr)
        if result.stdout:
            sys.stderr.write(result.stdout)
        raise SystemExit(result.returncode)

    result = subprocess.run(cmd, check=False)
    if result.returncode != 0:
        raise SystemExit(result.returncode)


def find_shell_scripts(root: pathlib.Path) -> list[str]:
    return sorted(
        path.relative_to(root).as_posix()
        for path in root.rglob("*.sh")
        if ".git" not in path.parts and "target" not in path.parts and path.is_file()
    )


def main() -> int:
    args = parse_args()
    quiet = args.quiet

    run_step("fmt", ["cargo", "fmt", "--all", "--", "--check"], quiet)
    run_step("module-size", [sys.executable, "scripts/check-module-size.py"], quiet)

    arch_script = pathlib.Path("scripts/check-architecture.py")
    if arch_script.is_file():
        run_step("architecture", [sys.executable, str(arch_script)], quiet)

    run_step(
        "clippy",
        ["cargo", "clippy", "--all-targets", "--locked", "--", "-D", "warnings"],
        quiet,
    )
    run_step(
        "no-default-features",
        ["cargo", "check", "--no-default-features", "--locked"],
        quiet,
    )
    run_step("test", ["cargo", "test", "--locked"], quiet)

    sh_files = find_shell_scripts(pathlib.Path.cwd())
    if sh_files:
        shellcheck = shutil.which("shellcheck")
        if shellcheck:
            run_step("shellcheck", [shellcheck, *sh_files], quiet)
        elif os.environ.get("CI") and os.name != "nt":
            print(
                "ERROR: shellcheck is required in CI but not installed.",
                file=sys.stderr,
            )
            return 1
        else:
            print(
                "WARNING: shellcheck not installed; skipping shell lint locally.",
                file=sys.stderr,
            )

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
