# rusty-game-master

[![Release](https://img.shields.io/github/v/release/SaschaEdwinZander/rusty-game-master)](https://github.com/SaschaEdwinZander/rusty-game-master/releases)

> **Opinionated Solo-OSS Rust Playbook, Guardrails & Agent Skills — not a game engine.**

`rusty-game-master` is a portable kit for setting up, hardening, and auditing solo-maintained Rust open-source projects with deterministic guardrails and low maintenance overhead.

## What's Inside

1. **[Playbook](playbook/)** — Concise engineering rules for architecture, guardrails, CI, solo-OSS maintenance, and agent workflows:
   - [01 — Architecture & Modularity](playbook/01-architecture-and-modularity.md)
   - [02 — Guardrails & CI](playbook/02-guardrails-and-ci.md)
   - [03 — Solo-OSS Operations](playbook/03-solo-oss-operations.md)
   - [04 — Agent Workflow](playbook/04-agent-workflow.md)
   - [Maintenance Recipes](playbook/recipes/README.md) (repeatable checklists without extra skills)
2. **[Templates](templates/)** — Plain-text files with `{{PLACEHOLDER}}` markers (no external scaffold engine required):
   - `templates/core/` — Always-included Rust, CI, Dependabot, release, docs, and agent-steering baseline
   - `templates/modules/hexagonal-workspace/` — **Opt-Out** default (`*-api` / `*-impl` / adapters + `check-architecture.py`)
   - `templates/modules/linux-packaging/` — Opt-In (`nfpm` `.deb`/`.rpm`/Arch + systemd/AppImage notes)
   - `templates/modules/container-security/` — Opt-In (minimal `Dockerfile` + `security.yml` off the PR path)
   - `templates/modules/daemon-adapters/` — Opt-In (lock, credential lifecycle, staging quota, feature-gated adapter rules)
   - `templates/modules/gitlab-ci/` — Opt-In (`.gitlab-ci.yml`, grouped `renovate.json`, and GitLab MR template)
   - `templates/modules/windows-ci/` — Opt-In (cross-platform GitHub Actions CI + Linux/Windows `.exe` release matrix)
3. **[Skills](skills/)** — Three user-invoked skills in open `SKILL.md` format:
   - `/start-rust-project` — Interactive bootstrap (Core + Hexagonal opt-out + optional modules + `scripts/verify.py`)
   - `/harden-rust-project` — Retrofit guardrails, ratchets, CI, Dependabot grouping, and slim agent docs onto an existing repo
   - `/audit-rust-project` — Read-only solo-OSS maintainability and guardrail-drift audit ranked by severity

## Quick Start

### Install the Skills Locally

```bash
./scripts/install-skills.sh        # Linux / macOS
python scripts/install-skills.py   # Windows (falls back to NTFS junctions if symlinks require elevation)
```

By default, links are created in `~/.gemini/config/skills/` (`antigravity`). Pass `--agent claude`, `--agent opencode`, `--agent agents`, or `--target <dir>` for other tools. Use `--dry-run` to preview or `--uninstall` to remove.

### Verify This Repository

```bash
./scripts/verify.sh        # Linux / macOS
python scripts/verify.py   # Windows
```

Runs `bash -n` on all shell scripts and `shellcheck` (on POSIX; required in CI, optional locally if not installed), `scripts/validate-repo.py` (validates skill frontmatter, relative Markdown links, Python/TOML/JSON/YAML syntax, and personal-path leaks), and `scripts/test-scripts.py`.

## Optional Workflow Interop

`rusty-game-master` bundles **no** external skill packs. When external planning/review skills such as Matt Pocock's (`setup-matt-pocock-skills`, `grill-with-docs`, `to-spec`, `to-tickets`, `implement`, `code-review`, `retro`) are installed, `/start-rust-project` hands off to them automatically. When they are absent, the standalone fallback in [playbook/04-agent-workflow.md](playbook/04-agent-workflow.md) keeps the workflow self-contained.

## Domain Docs & Decisions

- [GLOSSARY.md](GLOSSARY.md) — Canonical vocabulary for this repository
- [docs/adr/](docs/adr/) — Key design trade-offs

## Inspirations

Several concepts — the simplification posture, quiet pass/fail verification output, multi-agent install presets, structured audit findings, encoded verification, and lightweight maintenance recipes — are conceptually inspired by [`cuioss/plan-marshall`](https://github.com/cuioss/plan-marshall). `rusty-game-master` is implemented independently under the MIT license with zero copied code or text, intentionally keeping a dependency-free, plain-text footprint for solo-OSS Rust maintenance.

## License

[MIT](LICENSE)
