#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "$SCRIPT_DIR/.." && pwd)"
SKILLS_SRC="$REPO_ROOT/skills"

TARGET_DIR="$HOME/.gemini/config/skills"
UNINSTALL=0
DRY_RUN=0

usage() {
    cat <<EOF
Usage: $(basename "$0") [OPTIONS]

Installs rusty-game-master skills as symlinks into an agent skills directory.

Options:
  --target <DIR>  Destination skills directory (default: ~/.gemini/config/skills)
  --uninstall     Remove symlinks pointing into this repository
  --dry-run       Print actions without modifying the filesystem
  -h, --help      Show this help message
EOF
}

while [[ $# -gt 0 ]]; do
    case "$1" in
        --target)
            TARGET_DIR="$2"
            shift 2
            ;;
        --uninstall)
            UNINSTALL=1
            shift
            ;;
        --dry-run)
            DRY_RUN=1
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

run_cmd() {
    if [[ "$DRY_RUN" -eq 1 ]]; then
        echo "[dry-run] $*"
    else
        "$@"
    fi
}

if [[ "$UNINSTALL" -eq 0 ]]; then
    run_cmd mkdir -p "$TARGET_DIR"
fi

status=0

for skill_dir in "$SKILLS_SRC"/*; do
    [[ -d "$skill_dir" && -f "$skill_dir/SKILL.md" ]] || continue
    skill_name="$(basename "$skill_dir")"
    dest="$TARGET_DIR/$skill_name"

    if [[ "$UNINSTALL" -eq 1 ]]; then
        if [[ -L "$dest" ]]; then
            resolved="$(readlink -f "$dest" || true)"
            if [[ "$resolved" == "$skill_dir" ]]; then
                echo "Removing symlink: $dest"
                run_cmd rm "$dest"
            else
                echo "Skipping $dest (points elsewhere: $resolved)" >&2
            fi
        fi
        continue
    fi

    if [[ -e "$dest" && ! -L "$dest" ]]; then
        echo "ERROR: $dest already exists and is not a symlink. Refusing to overwrite." >&2
        status=1
        continue
    fi

    if [[ -L "$dest" ]]; then
        resolved="$(readlink -f "$dest" || true)"
        if [[ "$resolved" == "$skill_dir" ]]; then
            echo "Already linked: $dest -> $skill_dir"
            continue
        fi
        echo "ERROR: $dest is a symlink pointing elsewhere ($resolved). Refusing to overwrite." >&2
        status=1
        continue
    fi

    echo "Linking: $dest -> $skill_dir"
    run_cmd ln -s "$skill_dir" "$dest"
done

exit "$status"
