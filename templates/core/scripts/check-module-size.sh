#!/usr/bin/env bash
set -euo pipefail

# Enforces a production-line ceiling per Rust source file (lines before the
# first top-level `#[cfg(test)]` attribute) to prevent god classes.
#
# Ratchet rule: LEGACY_LIMITS may only shrink or lose entries as files are
# decomposed. Do not raise existing ceilings or add new files here.

DEFAULT_LIMIT=450

declare -A LEGACY_LIMITS=(
    # ["src/legacy_module.rs"]=520
)

count_production_lines() {
    awk '
        /^#\[cfg\(test\)\]/ { exit }
        { count++ }
        END { print count + 0 }
    ' "$1"
}

roots=()
for dir in src crates; do
    if [[ -d "$dir" ]]; then
        roots+=("$dir")
    fi
done

if [[ ${#roots[@]} -eq 0 ]]; then
    exit 0
fi

status=0

while IFS= read -r -d '' file; do
    rel="${file#./}"
    lines="$(count_production_lines "$rel")"
    limit="${LEGACY_LIMITS[$rel]:-$DEFAULT_LIMIT}"

    if (( lines > limit )); then
        if [[ -v "LEGACY_LIMITS[$rel]" ]]; then
            echo "ERROR: $rel has $lines production lines (legacy ratchet ceiling: $limit)." >&2
            echo "       Decompose new functionality into a focused submodule instead of growing this file." >&2
        else
            echo "ERROR: $rel has $lines production lines (limit: $limit)." >&2
            echo "       Split this module by cohesive responsibility." >&2
        fi
        status=1
    fi
done < <(find "${roots[@]}" -type f -name '*.rs' -print0 | sort -z)

exit "$status"
