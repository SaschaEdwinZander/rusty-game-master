#!/usr/bin/env python3
"""Enforces a production-line ceiling per Rust source file to prevent god classes.

Counts lines before the first top-level `#[cfg(test)]` attribute.

Ratchet rule: LEGACY_LIMITS may only shrink or lose entries as files are
decomposed. Do not raise existing ceilings or add new files here.
"""

from __future__ import annotations

import pathlib
import sys

DEFAULT_LIMIT = 450

LEGACY_LIMITS: dict[str, int] = {
    # "src/legacy_module.rs": 520,
}


def count_production_lines(path: pathlib.Path) -> int:
    count = 0
    with path.open(encoding="utf-8") as handle:
        for line in handle:
            if line.startswith("#[cfg(test)]"):
                break
            count += 1
    return count


def main() -> int:
    cwd = pathlib.Path.cwd()
    roots = [cwd / name for name in ("src", "crates") if (cwd / name).is_dir()]
    if not roots:
        return 0

    rs_files = sorted(
        (path for root in roots for path in root.rglob("*.rs") if path.is_file()),
        key=lambda p: p.relative_to(cwd).as_posix(),
    )

    status = 0
    for rs_file in rs_files:
        rel = rs_file.relative_to(cwd).as_posix()
        lines = count_production_lines(rs_file)
        limit = LEGACY_LIMITS.get(rel, DEFAULT_LIMIT)

        if lines > limit:
            if rel in LEGACY_LIMITS:
                print(
                    f"ERROR: {rel} has {lines} production lines (legacy ratchet ceiling: {limit}).",
                    file=sys.stderr,
                )
                print(
                    "       Decompose new functionality into a focused submodule instead of growing this file.",
                    file=sys.stderr,
                )
            else:
                print(
                    f"ERROR: {rel} has {lines} production lines (limit: {limit}).",
                    file=sys.stderr,
                )
                print(
                    "       Split this module by cohesive responsibility.",
                    file=sys.stderr,
                )
            status = 1

    return status


if __name__ == "__main__":
    raise SystemExit(main())
