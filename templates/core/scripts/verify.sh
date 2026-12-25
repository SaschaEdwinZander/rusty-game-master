#!/usr/bin/env bash
set -euo pipefail

QUIET=0

usage() {
    cat <<EOF
Usage: $(basename "$0") [OPTIONS]

Runs the repository's single verification suite.

Options:
  -q, --quiet   Print one PASS line per check; dump full logs only on failure
  -h, --help    Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        -q|--quiet)
            QUIET=1
            shift
            ;;
        -h|--help)
            usage
            exit 0
            ;;
        *)
            echo "Unknown option: $1" >&2
            usage >&2
            exit 1
            ;;
    esac
done

LOG_FILE=""
if [[ "$QUIET" -eq 1 ]]; then
    LOG_FILE="$(mktemp)"
    trap 'rm -f "$LOG_FILE"' EXIT
fi

run_step() {
    local label="$1"
    shift
    if [[ "$QUIET" -eq 1 ]]; then
        if "$@" >"$LOG_FILE" 2>&1; then
            echo "PASS: $label"
        else
            echo "FAIL: $label" >&2
            cat "$LOG_FILE" >&2
            exit 1
        fi
    else
        "$@"
    fi
}

run_step "fmt" cargo fmt --all -- --check
run_step "module-size" ./scripts/check-module-size.sh

if [[ -x ./scripts/check-architecture.sh ]]; then
    run_step "architecture" ./scripts/check-architecture.sh
fi

run_step "clippy" cargo clippy --all-targets --locked -- -D warnings
run_step "no-default-features" cargo check --no-default-features --locked
run_step "test" cargo test --locked

mapfile -d '' sh_files < <(find . -name '*.sh' -not -path './target/*' -not -path './.git/*' -print0)
if [[ ${#sh_files[@]} -gt 0 ]]; then
    if command -v shellcheck >/dev/null 2>&1; then
        run_step "shellcheck" shellcheck "${sh_files[@]}"
    elif [[ -n "${CI:-}" ]]; then
        echo "ERROR: shellcheck is required in CI but not installed." >&2
        exit 1
    else
        echo "WARNING: shellcheck not installed; skipping shell lint locally." >&2
    fi
fi
