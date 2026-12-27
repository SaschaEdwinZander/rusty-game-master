# Module: `windows-ci` (Opt-In)

Adds native Windows (`windows-latest`) verification to GitHub Actions CI and builds both Linux `x86_64` and Windows `x86_64` (`.exe`) release binaries with SHA-256 checksums.

## Files

- `.github/workflows/ci.yml` — Runs `scripts/verify.py` on both `ubuntu-latest` and `windows-latest`; keeps `msrv`, `audit`, and `deny` on `ubuntu-latest` to avoid duplicate supply-chain scans.
- `.github/workflows/release.yml` — Builds, checksums, and attaches both `linux-x86_64` and `windows-x86_64.exe` binaries to the `git-cliff` GitHub Release.

## Adaptation Checklist

1. Copy these files into the target repository **instead of** `templates/core/.github/workflows/ci.yml` and `release.yml`.
2. Replace `{{PROJECT_NAME}}` and `{{APP_ENV_PREFIX}}` in `.github/workflows/release.yml`.
3. Keep any platform-specific code gated behind `#[cfg(unix)]` / `#[cfg(windows)]` so `scripts/verify.py` stays green on both runners.
4. For crates or optional adapters that are Unix-only, keep them feature-gated and run CI with the supported feature set on Windows.
