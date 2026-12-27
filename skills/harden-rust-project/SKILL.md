---
name: harden-rust-project
description: Retrofit solo-OSS guardrails, module-size ratchet, architecture check, lean CI, Dependabot grouping, and slim agent docs onto an existing Rust repo.
disable-model-invocation: true
---

# Harden Rust Project

Add deterministic guardrails and solo-OSS hygiene to an existing Rust repository without breaking behavior or forcing large rewrites.

Resolve the kit root relative to this file: `KIT_ROOT` = `../..` (following symlinks via `realpath`).

## Steps

### 1. Inspect Current State

Read the repository before proposing changes:

- `Cargo.toml` and `crates/*/Cargo.toml` (single-crate vs workspace, edition, `rust-version`, license, optional features)
- Existing scripts (`scripts/`), `.pre-commit-config.yaml`, `deny.toml`, `cliff.toml`, `clippy.toml`
- `.github/workflows/*`, `.github/dependabot.yml`, `.github/ISSUE_TEMPLATE/*`, `.github/PULL_REQUEST_TEMPLATE.md` (or `.gitlab-ci.yml`, `renovate.json`, `.gitlab/merge_request_templates/*` for GitLab repos)
- `AGENTS.md`, `CLAUDE.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md`, `SECURITY.md`, `docs/adr/`
- Current production line counts of every `.rs` file before the first top-level `#[cfg(test)]`

Completion criterion: every existing guardrail, workflow, and oversized `.rs` file (> 450 production lines) is cataloged.

### 2. Confirm Scope

Present a concise diff plan showing:

- Which Core files from `$KIT_ROOT/templates/core/` will be **added** vs **merged in place** vs **skipped** (never blindly overwrite existing tailored content).
- The exact `LEGACY_LIMITS` entries to seed in `scripts/check-module-size.py` (current production line count for every existing file > 450 lines).
- Whether to install `scripts/check-architecture.py` (recommended for every multi-crate workspace; read `$KIT_ROOT/playbook/01-architecture-and-modularity.md`).
- Which CI/dependency cleanups apply (read `$KIT_ROOT/playbook/02-guardrails-and-ci.md`): SHA pinning, deduplicating `cargo-audit`, moving heavy Trivy builds off `pull_request`, grouping Dependabot updates — or applying `$KIT_ROOT/templates/modules/gitlab-ci/` (`.gitlab-ci.yml` + grouped `renovate.json`) for GitLab repos.
- Any Opt-In Module add-on worth appending (`daemon-adapters/CODING_STANDARDS_ADDON.md`, `linux-packaging`, `container-security`, `windows-ci`).

Wait for the user's confirmation before editing.

### 3. Apply Guardrails

1. Install or update `scripts/verify.py` as the single verification entrypoint (update `CONTRIBUTING.md`, `PULL_REQUEST_TEMPLATE.md`, and `AGENTS.md` to reference `python3 scripts/verify.py`).
2. Seed `scripts/check-module-size.py` with the measured `LEGACY_LIMITS` baseline and ensure all executable scripts (`scripts/*.py`, `scripts/*.sh`) have executable bits on POSIX.
3. For multi-crate workspaces, add `scripts/check-architecture.py` populated with the actual workspace crate dependency matrix from `cargo metadata --no-deps`.
4. Add or tighten `clippy.toml`, `deny.toml` (matching the repo's actual license), `.pre-commit-config.yaml`, `cliff.toml`, `.github/dependabot.yml` (grouped), and `.github/workflows/ci.yml` (single `cargo-audit`, SHA-pinned actions).
5. Slim `AGENTS.md` to `<= 40` lines of navigation pointers and non-obvious conventions; move judgement calls into `CODING_STANDARDS.md` and remove rules now enforced mechanically. Never add vendor-specific instruction files.

Do **not** refactor application code beyond what the user explicitly approved.

### 4. Verify

Run `python3 scripts/verify.py` (Windows: `python scripts/verify.py`) in the target repository (and check `git diff` to ensure no stray `{{...}}` placeholders or unintended overwrites).

Completion criterion: `scripts/verify.py` exits `0` and every newly added ratchet ceiling matches the actual line count of its legacy file.
