#!/usr/bin/env bash
set -euo pipefail

cargo fmt --all -- --check
./scripts/check-module-size.sh

if [[ -x ./scripts/check-architecture.sh ]]; then
    ./scripts/check-architecture.sh
fi

cargo clippy --all-targets --locked -- -D warnings
cargo check --no-default-features --locked
cargo test --locked

mapfile -d '' sh_files < <(find . -name '*.sh' -not -path './target/*' -not -path './.git/*' -print0)
if [[ ${#sh_files[@]} -gt 0 ]]; then
    if command -v shellcheck >/dev/null 2>&1; then
        shellcheck "${sh_files[@]}"
    elif [[ -n "${CI:-}" ]]; then
        echo "ERROR: shellcheck is required in CI but not installed." >&2
        exit 1
    else
        echo "WARNING: shellcheck not installed; skipping shell lint locally." >&2
    fi
fi
