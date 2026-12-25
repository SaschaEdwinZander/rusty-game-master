# Hexagonal Workspace as Opt-Out Default

`hexagonal-workspace` is an **Opt-Out Module** rather than an opt-in module: `/start-rust-project` defaults to a multi-crate hexagonal layout (`*-api`, `*-impl`, driven/driving adapters, composition root) unless the maintainer explicitly declines it.

## Considered Options

- **Opt-out default (chosen):** Protects growing Rust applications from collapsing into tightly coupled monoliths and enforces dependency direction at compile time via Cargo crate boundaries from commit one.
- **Opt-in module:** Keeps trivial single-file CLI prototypes slightly lighter up front, but makes it far more likely that real projects skip crate boundaries and pay a painful refactor later.

## Consequences

- Small scripts and single-purpose CLI utilities can still opt out cleanly and use **Core** alone (`src/` + `check-module-size.sh`).
- Multi-crate projects immediately receive `scripts/check-architecture.sh` and `docs/adr/0001-hexagonal-architecture.md`.
