# Module: `linux-packaging` (Opt-In)

Adds Linux system packaging via `nfpm` (`.deb`, `.rpm`, Arch `.pkg.tar.zst`) and optional `systemd` unit guidance.

## Files

- `nfpm.yaml` — Minimal starter configuration using `${PACKAGE_VERSION}` and `${BINARY_PATH}`.

## Guidance & Upstream-Bitrot Caveats

- **Systemd units:** Ship hardened unit templates under `packaging/systemd/` and `config|noreplace` environment files under `packaging/config/`.
- **Smoke tests:** Test every emitted package format inside clean containers (`debian:bookworm-slim`, `rockylinux:9`, `archlinux:latest`) in CI — verify binary execution (`-V`), user/group creation, unit file paths, and clean uninstall.
- **Keep the matrix lean:** Rolling-release images (`archlinux:latest`) and external AppImage tooling carry recurring upstream-bitrot risk. Only add targets you actually use, and prune broken targets pragmatically if upstream churn outweighs value.
- **Parity checklist:** Whenever adding a new user-facing adapter/service, update `systemd/`, `packaging/`, `.env.example`, `docker-compose.yml`, `Dockerfile`, and CI smoke tests in the same PR.
- **Dependabot:** If you add a `packaging/appimage.Dockerfile`, add a matching `docker` entry for `/packaging` (with `groups:`) in `.github/dependabot.yml`.
