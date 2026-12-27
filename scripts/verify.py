#!/usr/bin/env python3
"""Cross-platform self-verification suite for rusty-game-master (Python 3 stdlib)."""

from __future__ import annotations

import os
import pathlib
import shutil
import subprocess
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent


def find_shell_scripts() -> list[pathlib.Path]:
    return sorted(
        path
        for path in REPO_ROOT.rglob("*.sh")
        if ".git" not in path.parts and path.is_file()
    )


def check_shell_scripts() -> int:
    if os.name == "nt":
        return 0

    sh_files = find_shell_scripts()
    if not sh_files:
        return 0

    bash = shutil.which("bash")
    if bash:
        for script in sh_files:
            result = subprocess.run([bash, "-n", str(script)], check=False)
            if result.returncode != 0:
                return result.returncode
    else:
        print("WARNING: bash not installed; skipping bash -n check.", file=sys.stderr)

    shellcheck = shutil.which("shellcheck")
    if shellcheck:
        result = subprocess.run([shellcheck, *(str(s) for s in sh_files)], check=False)
        if result.returncode != 0:
            return result.returncode
    elif os.environ.get("CI"):
        print("ERROR: shellcheck is required in CI but not installed.", file=sys.stderr)
        return 1
    else:
        print(
            "WARNING: shellcheck not installed; skipping shell lint locally (bash -n passed).",
            file=sys.stderr,
        )

    return 0


def main() -> int:
    status = check_shell_scripts()
    if status != 0:
        return status

    for script_name in ("validate-repo.py", "test-scripts.py"):
        script_path = REPO_ROOT / "scripts" / script_name
        result = subprocess.run([sys.executable, str(script_path)], cwd=REPO_ROOT, check=False)
        if result.returncode != 0:
            return result.returncode

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
