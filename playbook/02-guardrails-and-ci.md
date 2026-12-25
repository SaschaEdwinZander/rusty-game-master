# 02 — Guardrails & CI

Every rule that can be checked mechanically belongs in a deterministic script, not in prose. Reserve `CODING_STANDARDS.md` for genuine judgement calls.

## Single Source of Truth: `./scripts/verify.sh`

Local checks, `CONTRIBUTING.md`, `.github/PULL_REQUEST_TEMPLATE.md`, and the release workflow must all point to `./scripts/verify.sh`:

1. `cargo fmt --all -- --check`
2. `./scripts/check-module-size.sh`
3. `./scripts/check-architecture.sh` (when `hexagonal-workspace` is enabled)
4. `cargo clippy --all-targets --locked -- -D warnings`
5. `cargo check --no-default-features --locked` (when optional features exist)
6. `cargo test --locked`
7. `shellcheck` on all `*.sh` scripts (mandatory when `CI` is set; printed as a warning if missing locally)

## Pre-Commit Hooks

Mirror the fast local guardrails in `.pre-commit-config.yaml` (formatting, Clippy, ShellCheck, YAML/TOML syntax, `check-module-size.sh`, and `check-architecture.sh` when present). Keep hooks opt-in via `pre-commit install`.

## Lean, SHA-Pinned CI

Solo-OSS CI must stay fast, trustworthy, and low-noise:

- **Pin every third-party GitHub Action to a full commit SHA** with a version comment (never leave unpinned tags like `@v4` in workflows).
- **Never duplicate `cargo-audit`:** run it once (blocking in `ci.yml` on push/PR). If you also enable the optional `security.yml` workflow, keep Trivy scanning on `schedule`, `push` to `main`, and `workflow_dispatch` — not on every PR.
- **Avoid redundant container rebuilds:** when building Docker images or multi-distro packages in CI, enable layer caching (`cache-from`/`cache-to: type=gha`) and use `paths-ignore` for pure docs PRs if builds are heavy.
- **Verify MSRV** automatically by reading `rust-version` from `Cargo.toml` and running `cargo check --workspace --all-targets --locked`.
- **Enforce supply-chain & license policy** with `cargo-deny` (`licenses`, `bans`, `sources`), denying wildcards and unknown registries/git sources.

## Dependabot Grouping

Group updates per ecosystem and use a monthly (or bi-weekly) schedule with tight PR limits to eliminate PR storms during maintenance mode:

- `cargo` — group minor/patch updates together (major updates stay individually reviewable if desired)
- `github-actions` — single group for all actions
- `docker` — single group per Dockerfile directory
