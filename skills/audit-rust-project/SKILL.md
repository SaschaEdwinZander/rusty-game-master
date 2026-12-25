---
name: audit-rust-project
description: Run a read-only solo-OSS maintainability, guardrail-drift, CI-economy, and agent-steering audit against the rusty-game-master playbook.
disable-model-invocation: true
---

# Audit Rust Project

Perform a **read-only** audit of an existing Rust repository against the standards in `$KIT_ROOT/playbook/` (`KIT_ROOT` = `../..` relative to this file, following symlinks). Do **not** edit files unless the user explicitly asks after reviewing the report.

## Steps

### 1. Gather Evidence

Read in parallel:

- `$KIT_ROOT/playbook/01-architecture-and-modularity.md`
- `$KIT_ROOT/playbook/02-guardrails-and-ci.md`
- `$KIT_ROOT/playbook/03-solo-oss-operations.md`
- `$KIT_ROOT/playbook/04-agent-workflow.md`
- Target repo: `Cargo.toml`, `crates/*/Cargo.toml`, `scripts/*`, `.pre-commit-config.yaml`, `deny.toml`, `cliff.toml`, `clippy.toml`, `.github/workflows/*`, `.github/dependabot.yml`, `.github/ISSUE_TEMPLATE/*`, `.github/PULL_REQUEST_TEMPLATE.md` (or `.gitlab-ci.yml`, `renovate.json`, `.gitlab/merge_request_templates/*` for GitLab repos), `AGENTS.md`, `CODING_STANDARDS.md`, `CONTRIBUTING.md`, `SECURITY.md`, `README.md`, `docs/adr/`, and recent `git log -n 20 --oneline`.
- Measure production line counts per `.rs` file (lines before the first top-level `#[cfg(test)]`) and compare against any existing `scripts/check-module-size.sh` ceilings.

Completion criterion: every playbook area has concrete evidence from the repo (file path and line numbers where applicable).

### 2. Evaluate Against the Playbook

Check every category and classify findings as **HIGH**, **MEDIUM**, or **LOW** (skip categories that genuinely pass with no drift):

1. **Dependabot / Renovate & PR/MR noise:** missing `groups:`, aggressive schedules, high open-PR limits, ungrouped multi-directory Dockerfiles.
2. **CI economy & supply-chain:** duplicate `cargo-audit`, redundant container rebuilds without layer cache, heavy scans running on `pull_request`, unpinned GitHub Action tags instead of commit SHAs, missing MSRV or `cargo-deny` check.
3. **Single source of truth for verification:** mismatch between `scripts/verify.sh`, `.pre-commit-config.yaml`, `CONTRIBUTING.md`, `PULL_REQUEST_TEMPLATE.md`, and CI (e.g., `shellcheck` or architecture check missing in one surface).
4. **Architecture & modularity:** missing `check-architecture.sh` in multi-crate workspaces, oversized files (> 450 production lines) without ratchet ceilings, stale ratchet ceilings higher than current file sizes, duplicated major dependency versions, missing `--no-default-features` check for optional adapters.
5. **Solo-OSS operations & expectation management:** missing `build.rs` tag version injection or stale fallback version, manual changelog drift, missing maintenance/best-effort note in `README.md` or `feature_request.yml`, blank issues enabled, missing private security advisory link, heavy packaging matrix with upstream-bitrot risk.
6. **Agent steering, simplification & docs drift:** bloated `AGENTS.md` (> 40 lines), prose rules in `CODING_STANDARDS.md` that are already checked mechanically, stale docs/ADRs contradicting recent commits, speculative single-impl traits/wrappers or unused config flags, missing regression tests for recent bug fixes.

### 3. Present Report

Return a concise, severity-ranked report:

- Overall solo-OSS readiness summary (2–3 sentences, highlighting what already works well).
- Findings ordered **HIGH -> MEDIUM -> LOW**, each using this uniform schema:
  - **Severity:** `HIGH` | `MEDIUM` | `LOW`
  - **Area:** category name
  - **Evidence:** clickable file/line link(s)
  - **Impact:** maintenance or token/CI cost
  - **Action:** `fix` | `ratchet` | `accept-risk` | `needs-decision` — plus the minimal recommended change (prefer deterministic checks over prose rules)
- Offer to run `/harden-rust-project` or apply selected `fix` items.
