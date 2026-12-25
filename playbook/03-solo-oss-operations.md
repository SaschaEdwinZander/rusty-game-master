# 03 — Solo-OSS Operations

Optimize for a single maintainer working part-time without sacrificing release rigor or user clarity.

## Versioning & Zero-Touch Releases

- Inject release versions at build time via `build.rs` reading `<APP_ENV_PREFIX>_VERSION`, `CI_COMMIT_TAG`, `GITHUB_REF_NAME`, or `git describe --tags --exact-match HEAD`, falling back to `CARGO_PKG_VERSION`.
- Keep the fallback version in `Cargo.toml` reasonably current (or update it on major milestones) so local un-tagged builds report a sensible `-V` output.
- Enforce **Conventional Commits** and generate release notes automatically with `git-cliff` (`cliff.toml`). Archive or omit manual `CHANGELOG.md` files.
- Merge PRs using **rebase fast-forward** (`gh pr merge --rebase`) to preserve a linear, `git-cliff`-friendly history.
- Trigger full releases by pushing a SemVer tag (`vX.Y.Z`).

## License Presets

Pick one preset intentionally at project start and align `Cargo.toml`, `LICENSE`, and `deny.toml`:

- **`MIT OR Apache-2.0`** (`templates/core/deny-permissive.toml`) — default for libraries, SDKs, and general-purpose CLI tools.
- **`AGPL-3.0-or-later`** (`templates/core/deny-agpl.toml`) — recommended for self-hosted services, daemons, and user-facing apps where copyleft matters.

## Expectation Management & Maintenance Mode

- Maintain **English-only documentation** in one `README.md` (avoid duplicated translated READMEs that drift).
- State project scope, non-goals, and best-effort maintenance status plainly near the top of `README.md`.
- When a project becomes feature-complete, state that explicitly in both `README.md` and `.github/ISSUE_TEMPLATE/feature_request.yml` (focusing on bug fixes, upstream API compatibility, and security/dependency updates).
- Disable blank issues (`blank_issues_enabled: false`) and route vulnerability reports privately to GitHub Security Advisories (`SECURITY.md` + `ISSUE_TEMPLATE/config.yml`).

## Packaging Discipline (Opt-In)

Add `linux-packaging` or `container-security` only when users genuinely need them. Every additional distro target adds upstream-bitrot risk (especially rolling-release base images like `archlinux:latest` and external AppImage tools). Drop targets pragmatically if upstream churn outweighs user value.

## Parity Checklist When Adding an Adapter or Service

If a project ships multiple distribution surfaces, keep all of them aligned in the same PR: `systemd/`, `packaging/` (`nfpm.yaml`, unit files, config templates, scripts), `.env.example`, `docker-compose.yml`, `Dockerfile`, and smoke tests in `.github/workflows/ci.yml`.
