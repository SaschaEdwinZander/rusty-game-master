---
name: start-rust-project
description: Bootstrap a new solo-OSS Rust repository with Core guardrails, Hexagonal workspace (opt-out), optional modules, and a green verify run.
disable-model-invocation: true
---

# Start Rust Project

Interactively scaffold a new solo-OSS Rust project using the shared playbook and plain-text templates in this kit.

Resolve the kit root relative to this file: `KIT_ROOT` = `../..` (two levels above this `SKILL.md` directory, following symlinks via `realpath`).

## Steps

### 1. Gather Choices

Ask the user once for only the facts you cannot infer from the target directory:

1. **Project name & directory** (kebab-case crate name, short description, GitHub repo URL if known).
2. **License preset:** `MIT OR Apache-2.0` (default for libraries/CLIs) or `AGPL-3.0-or-later` (default for self-hosted services/apps).
3. **MSRV** (default: currently installed stable Rust `major.minor`, or `1.94`).
4. **Git host / CI:** `GitHub` (default — `.github/` workflows + Dependabot), `GitLab` (via `templates/modules/gitlab-ci/` — `.gitlab-ci.yml` + Renovate + MR template), or `none` (local guardrails only).
5. **Opt-Out Module — `hexagonal-workspace`** (default: **enabled**): confirm keeping the multi-crate hexagonal layout (`<prefix>-api`, `<prefix>-impl`, adapters, composition root), or explicitly opt out for a small single-crate CLI/library.
6. **Opt-In Modules** (default: **none**): ask whether to add any of `linux-packaging`, `container-security`, `daemon-adapters`, or `windows-ci`.

Do not skip Step 1 silently; wait for confirmation before writing files.

### 2. Render Core & Selected Modules

Read the relevant reference docs from `$KIT_ROOT/playbook/` (`01-architecture-and-modularity.md`, `02-guardrails-and-ci.md`, `03-solo-oss-operations.md`, `04-agent-workflow.md`) before writing.

1. Initialize `git init -b main` if the target directory is not already a git repository.
2. Copy `$KIT_ROOT/templates/core/` into the target directory:
   - Choose `deny-permissive.toml` for `MIT OR Apache-2.0` or `deny-agpl.toml` for `AGPL-3.0-or-later`, writing it as `deny.toml` (never copy both).
   - If **Git host / CI** is `GitLab`, skip `.github/` and copy `$KIT_ROOT/templates/modules/gitlab-ci/` instead (following its `README.md` checklist for `AGENTS.md` and `SECURITY.md`). If `none`, skip `.github/`.
   - Substitute every `{{...}}` placeholder (`{{PROJECT_NAME}}`, `{{DESCRIPTION}}`, `{{REPO_URL}}`, `{{MAINTAINER}}`, `{{LICENSE}}`, `{{APP_ENV_PREFIX}}`, `{{MSRV}}`).
   - If `*.sh` scripts are added (e.g., from optional modules), mark them executable (`chmod +x`) on POSIX.
3. Create `Cargo.toml` (Edition `2024`, explicit `rust-version`, matching license), `LICENSE`, `.gitignore`, `README.md` (with scope, non-goals, and best-effort maintenance status), and minimal compilable Rust source:
   - **If `hexagonal-workspace` is enabled (default):** create `crates/<prefix>-api`, `crates/<prefix>-impl`, and root composition root `src/main.rs` (wired to `build.rs` version env). Apply `$KIT_ROOT/templates/modules/hexagonal-workspace/`, populate `ALLOWED_WORKSPACE_DEPS` in `scripts/check-architecture.py` with the exact crate names, and list the crates in `AGENTS.md`.
   - **If opted out:** create a minimal single-crate `src/main.rs` (using `env!("{{APP_ENV_PREFIX}}_VERSION")` from `build.rs`).
4. For each selected Opt-In Module (`linux-packaging`, `container-security`, `daemon-adapters`, `windows-ci`), read its `README.md` in `$KIT_ROOT/templates/modules/<module>/` and follow its adaptation checklist:
   - Never fabricate container image digests or GitHub Action commit SHAs; resolve real SHAs with `git ls-remote` / `docker buildx imagetools inspect` or explicitly flag unresolved placeholders for the user.
5. Verify no stray `{{...}}` placeholders remain (except any explicitly flagged unresolved SHA/digest).

Completion criterion: every selected template file is rendered, `Cargo.toml` matches `deny.toml` and `LICENSE`, and `grep -rn '{{' .` (excluding `.github/workflows/` `${{` expressions) shows zero unintended placeholders.

### 3. Verify Green Baseline

Run `python3 scripts/verify.py` (Windows: `python scripts/verify.py`) in the target project (and `cargo build --locked` if not covered). Fix every failure before finishing.

Completion criterion: `scripts/verify.py` exits `0`.

### 4. Handoff (Matt-Pocock Detection + Standalone Fallback)

Check whether external planning skills (`setup-matt-pocock-skills`, `grill-with-docs`) exist in the user's installed skills (e.g., sibling folders of this skill symlink or your available skill list).

- **If installed:** tell the user the project is ready and compatible with them, and recommend running (manually, one by one):
  1. `/setup-matt-pocock-skills`
  2. `/grill-with-docs`
  3. `/to-spec` → `/to-tickets`
  4. `/implement` → `/code-review` → `/retro`
- **If not installed (Standalone Fallback):** reassure the user that the repo is 100% self-contained with zero external skill requirements, and give the minimal loop from `$KIT_ROOT/playbook/04-agent-workflow.md`:
  1. Capture project-specific terms in `GLOSSARY.md` lazily.
  2. Record hard-to-reverse trade-offs in `docs/adr/NNNN-slug.md`.
  3. Work in small vertical slices following `AGENTS.md` and `CODING_STANDARDS.md`.
  4. Run `python3 scripts/verify.py` (Windows: `python scripts/verify.py`) before every Conventional Commit.
  5. Run `/audit-rust-project` periodically for maintenance checks.
  Mention briefly that Matt Pocock's skills can optionally be installed later without changing the repo layout.
