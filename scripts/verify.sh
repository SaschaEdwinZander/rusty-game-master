#!/usr/bin/env bash
set -euo pipefail

mapfile -d '' sh_files < <(find . -name '*.sh' -not -path './.git/*' -print0 | sort -z)

if [[ ${#sh_files[@]} -gt 0 ]]; then
    for script in "${sh_files[@]}"; do
        bash -n "$script"
    done

    if command -v shellcheck >/dev/null 2>&1; then
        shellcheck "${sh_files[@]}"
    elif [[ -n "${CI:-}" ]]; then
        echo "ERROR: shellcheck is required in CI but not installed." >&2
        exit 1
    else
        echo "WARNING: shellcheck not installed; skipping shell lint locally (bash -n passed)." >&2
    fi
fi

python3 scripts/validate-repo.py
python3 scripts/test-scripts.py
