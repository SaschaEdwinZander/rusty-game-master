# Coding Standards

Review checklist for pull requests and diff reviews in `{{PROJECT_NAME}}`. Mechanical checks (`cargo fmt`, `cargo clippy`, `scripts/check-module-size.py`, `cargo deny`, `shellcheck`, and `scripts/check-architecture.py` when present) run automatically; this document covers the judgement calls reviewers enforce.

## 1. Modularity & Anti-God-Class Rules

- Keep each module, type, and function focused on a single responsibility (SRP), even well below the 450-line ceiling.
- Never append new multi-step use cases to a file that is already near or above 450 production lines. Extract a focused submodule grouped by cohesive responsibility.
- Do not raise ceilings in `scripts/check-module-size.py` or add new legacy exceptions; lower ceilings when refactoring existing large files.
- Prefer standard Rust module declarations (`mod foo;` in `lib.rs` / `mod.rs`) over `#[path = "..."]` indirection.
- Keep test modules focused and split very large test suites into submodule files when readability drops.
- Target function length `<= 80` lines and cognitive complexity `<= 25` (`clippy.toml` holds these advisory thresholds; check on demand with `cargo clippy --lib --bins --locked -- -W clippy::too_many_lines -W clippy::cognitive_complexity`).

## 2. Error Handling & Encoded Verification

- Avoid panicking helpers (`unwrap()`, `expect()`) in production paths unless the invariant is documented and structurally guaranteed.
- Encode verification in committed tests: every bug fix includes a regression test and every protocol/CLI contract assumption has an automated test executed by `python3 scripts/verify.py`.
- Keep public errors actionable without leaking secrets, tokens, or raw sensitive payloads.

## 3. Feature Flags & Changes Across Surfaces

- Keep optional features compiling cleanly with both default features and `--no-default-features --locked`.
- When adding a user-facing command, adapter, or configuration option, update `README.md` (and any enabled packaging/container surfaces) in the same PR.

## 4. Simplification, YAGNI & Comments

- Avoid speculative abstractions: no single-implementation traits outside hexagonal ports, no pass-through wrappers, and no unused config flags or dead branches.
- Before requesting review, inspect the diff for anything that can be deleted or simplified without changing behavior.
- Reserve inline comments for non-obvious invariants, trade-offs, and why-context; express the what through clear names and small functions. Remove commented-out code instead of leaving it behind.
