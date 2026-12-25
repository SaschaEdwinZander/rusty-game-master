# Plain-Text Templates Over Scaffold Engine

We store starter files as plain text with `{{PLACEHOLDER}}` markers and let the invoking agent (or a human) render them directly, rather than adopting a template engine such as `cargo-generate` or `copier`.

## Considered Options

- **Plain-text templates + agent rendering:** Zero extra CLI dependencies, readable as-is, and directly testable by `shellcheck`, TOML parsers, and linters in this repository's CI.
- **`cargo-generate` / `copier`:** Better suited to deterministic unattended scaffolding, but introduces an external tool dependency, custom template control syntax that breaks naive static checks, and extra maintenance overhead for a solo maintainer.

## Consequences

- Every template stays human-readable and statically inspectable without rendering it first.
- Skills carry the branching logic (opt-out/opt-in selection, filling dynamic crate lists, and verifying the resulting project with `./scripts/verify.sh`).
