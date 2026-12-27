#!/usr/bin/env python3
"""Enforces hexagonal crate boundaries and aligned shared dependency versions.

See docs/adr/0001-hexagonal-architecture.md for the boundary rules.
"""

from __future__ import annotations

import json
import subprocess
import sys

ALLOWED_WORKSPACE_DEPS: dict[str, set[str] | None] = {
    "{{CRATE_PREFIX}}-api": set(),
    "{{CRATE_PREFIX}}-impl": {"{{CRATE_PREFIX}}-api"},
    # Add driven and driving adapter crates here, e.g.:
    # "{{CRATE_PREFIX}}-http-impl": {"{{CRATE_PREFIX}}-api"},
    # "{{CRATE_PREFIX}}-sqlite-impl": {"{{CRATE_PREFIX}}-api"},
    "{{PROJECT_NAME}}": None,  # composition root may depend on all workspace crates
}

SHARED_CRATES = {
    "base64",
    "sha2",
    "tokio",
    "axum",
    "reqwest",
    "serde",
    "chrono",
    "tempfile",
}


def main() -> int:
    proc = subprocess.run(
        ["cargo", "metadata", "--no-deps", "--format-version", "1"],
        capture_output=True,
        text=True,
        check=True,
    )
    metadata = json.loads(proc.stdout)
    packages = metadata["packages"]
    workspace_names = {pkg["name"] for pkg in packages}
    errors: list[str] = []
    shared_reqs: dict[str, dict[str, list[str]]] = {}

    for pkg in sorted(packages, key=lambda p: p["name"]):
        name = pkg["name"]
        if name not in ALLOWED_WORKSPACE_DEPS:
            errors.append(
                f"Unknown workspace crate {name!r}; add it to ALLOWED_WORKSPACE_DEPS in scripts/check-architecture.py"
            )
            continue

        allowed = ALLOWED_WORKSPACE_DEPS[name]
        for dep in pkg["dependencies"]:
            if dep.get("kind") is not None:
                continue
            dep_name = dep["name"]
            if dep_name in workspace_names and allowed is not None and dep_name not in allowed:
                allowed_desc = sorted(allowed) or "none"
                errors.append(
                    f"Disallowed production dependency: {name} -> {dep_name} "
                    f"(allowed: {allowed_desc}; see docs/adr/0001-hexagonal-architecture.md)"
                )
            if dep_name in SHARED_CRATES:
                shared_reqs.setdefault(dep_name, {}).setdefault(dep["req"], []).append(name)

    for crate, reqs in sorted(shared_reqs.items()):
        if len(reqs) > 1:
            details = ", ".join(
                f"{req} ({sorted(owners)})" for req, owners in sorted(reqs.items())
            )
            errors.append(
                f"Misaligned production version requirements for {crate}: {details}"
            )

    if errors:
        for err in errors:
            print(f"ERROR: {err}", file=sys.stderr)
        return 1

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
