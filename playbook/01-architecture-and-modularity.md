# 01 — Architecture & Modularity

Keep structure enforced by the compiler and scripts before relying on code review.

## Hexagonal Workspace (Opt-Out Default)

New Rust applications default to a workspace-crate variant of Hexagonal Architecture (`templates/modules/hexagonal-workspace/`):

- **`crates/<prefix>-api`** — Domain models, DTOs, error types, inbound service traits, and outbound port traits. Depends on **no** other workspace crate.
- **`crates/<prefix>-impl`** — Application core implementing inbound service traits against `<prefix>-api` ports. Production dependencies: `<prefix>-api` only.
- **Driven adapters (`crates/<prefix>-http-impl`, `-sqlite-impl`, `-storage-impl`, ...)** — Implement outbound port traits only.
- **Driving adapters (`crates/<prefix>-cli-impl`, `-mcp-impl`, `-webdav-impl`, `-fuse-impl`, ...)** — Translate external protocols into port calls. Optional adapters should be Cargo feature-gated.
- **`src/` (Composition Root)** — CLI parsing, dispatch, lifecycle management, and dependency wiring only. No service trait implementations or business orchestration.

Sibling adapters belong in `[dev-dependencies]` only (for integration tests). Enforce the matrix mechanically with `scripts/check-architecture.sh`.

### When to Opt Out

Decline `hexagonal-workspace` only for small, single-purpose CLI utilities or libraries where one crate stays genuinely cohesive. Even then, keep **Core** modularity guardrails (`check-module-size.sh`) active.

## Anti-God-Class Modularity & Ratchets

- **New `.rs` files:** maximum **450 production lines** (lines before the first top-level `#[cfg(test)]`).
- **Functions:** advisory targets of `<= 80` lines and cognitive complexity `<= 25` in `clippy.toml` (check on demand via `cargo clippy --lib --bins --locked -- -W clippy::too_many_lines -W clippy::cognitive_complexity`).
- **Decompose instead of appending:** when adding a multi-step use case to a module near or above 450 lines, extract a focused submodule by cohesive responsibility (e.g., `move_ops.rs`, `copy_ops.rs`, `read_path.rs`, `write_staging.rs`).
- **Module style:** prefer standard `mod foo;` declarations over `#[path = "..."]` indirection.
- **Ratchet rule for legacy repos:** seed `LEGACY_LIMITS` in `scripts/check-module-size.sh` with existing oversized files' current line counts. Ceilings may only **shrink** or disappear — never rise.

## Dependency Hygiene

- Explicitly set **Rust Edition 2024** and **MSRV** (`rust-version`) in `[workspace.package]` (or `[package]`).
- Align major versions of shared direct production dependencies across workspace crates (`scripts/check-architecture.sh` checks this automatically).
- Keep optional driving adapters compilable both with default features and with `--no-default-features --locked`.

## Simplification Posture (Minimum-Viable Code)

AI coding assistants tend to over-build abstractions. Push back actively so solo-OSS code stays small and readable:

- Keep traits strictly at genuine seams (hexagonal ports or multiple real implementations). Avoid speculative single-implementation traits, pass-through wrappers, and unused configuration flags.
- Prefer direct functions and simple structs over generic builders or layered indirection until a second concrete caller justifies the abstraction.
- Before finishing any change, run a quick **simplify pass**: delete dead helpers, collapse single-use indirection, and confirm every new line serves the requested task.
