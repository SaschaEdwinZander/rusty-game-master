# 02 — Guardrails & CI

Every rule that can be checked mechanically belongs in a deterministic script, not in prose. Reserve `CODING_STANDARDS.md` for genuine judgement calls.

## Single Source of Truth: `scripts/verify.py`

Local checks, `CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`, and the release workflow must all point to `python3 scripts/verify.py` (`python scripts/verify.py` on Windows):

1. `cargo fmt --all -- --check`
2. `scripts/check-module-size.py`
3. `scripts/check-architecture.py` (when `hexagonal-workspace` is enabled)
4. `cargo clippy --all-targets --locked -- -D warnings`
5. `cargo check --no-default-features --locked` (when optional features exist)
6. `cargo test --locked`
7. `shellcheck` on all `*.sh` scripts (mandatory when `CI` is set on POSIX; printed as a warning if missing locally)

For agent runs in large workspaces, invoke `python3 scripts/verify.py --quiet` (`-q`). It prints one `PASS: <step>` line per passing check and dumps the full captured log only for a failing step — preserving context tokens without losing diagnostics.

## Encoded Verification

Verification belongs in committed, deterministic checks rather than one-off manual runs:

- Every bug fix should ship with a regression test executed by `scripts/verify.py`.
- Every protocol, serialization, or CLI-contract assumption should be pinned by an automated unit or integration test.
- Keep interactive/manual checks as final sanity checks only; never rely on them as the sole guard against regressions after months away from the repo.

## Pre-Commit Hooks

Mirror the fast local guardrails in `.pre-commit-config.yaml` (formatting, Clippy, ShellCheck, YAML/TOML syntax, `check-module-size.py`, and `check-architecture.py` when present). Keep hooks opt-in via `pre-commit install`.

## Lean, SHA-Pinned CI

Solo-OSS CI must stay fast, trustworthy, and low-noise:

- **Pin every third-party GitHub Action to a full commit SHA** with a version comment (never leave unpinned tags like `@v4` in workflows).
- **Never duplicate `cargo-audit`:** run it once (blocking in `ci.yml` on push/PR). If you also enable the optional `security.yml` workflow, keep Trivy scanning on `schedule`, `push` to `main`, and `workflow_dispatch` — not on every PR.
- **Avoid redundant container rebuilds:** when building Docker images or multi-distro packages in CI, enable layer caching (`cache-from`/`cache-to: type=gha`) and use `paths-ignore` for pure docs PRs if builds are heavy.
- **Verify MSRV** automatically by reading `rust-version` from `Cargo.toml` and running `cargo check --workspace --all-targets --locked`.
- **Enforce supply-chain & license policy** with `cargo-deny` (`licenses`, `bans`, `sources`), denying wildcards and unknown registries/git sources.

## Dependabot / Renovate Grouping

Group updates per ecosystem and use a monthly (or bi-weekly) schedule with tight PR/MR limits to eliminate update storms during maintenance mode:

- `cargo` — group minor/patch updates together (major updates stay individually reviewable if desired)
- `github-actions` / `gitlabci` — single group for CI actions/images
- `docker` / `dockerfile` — single group per Dockerfile directory

For GitLab-hosted repositories, use `templates/modules/gitlab-ci/` (`.gitlab-ci.yml` + grouped `renovate.json`). It preserves the same single-source `scripts/verify.py` entrypoint, MSRV check, single `cargo-audit`, and tag-driven `git-cliff` release flow.

For cross-platform GitHub-hosted projects targeting Windows as well as Linux, opt into `templates/modules/windows-ci/`. It runs `scripts/verify.py` on both `ubuntu-latest` and `windows-latest`, builds and checksums Linux and Windows (`.exe`) release binaries, and keeps `msrv`, `audit`, and `deny` single-run on `ubuntu-latest`.
