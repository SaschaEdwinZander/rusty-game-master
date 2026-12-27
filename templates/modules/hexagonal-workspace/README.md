# Module: `hexagonal-workspace` (Opt-Out Default)

Enforces a workspace-crate variant of Hexagonal Architecture (Ports & Adapters) at compile time and via `scripts/check-architecture.py`.

Enabled by default during `/start-rust-project`. Decline only for small, single-purpose CLI utilities or libraries that stay cohesive inside a single crate.

## Files

- `docs/adr/0001-hexagonal-architecture.md` — Boundary rules and dependency diagram template.
- `scripts/check-architecture.py` — Verifies allowed production workspace dependencies and aligned major versions for shared direct dependencies.

## Adaptation Checklist

1. Replace `{{PROJECT_NAME}}`, `{{CRATE_PREFIX}}`, and `{{DATE}}`.
2. Update `ALLOWED_WORKSPACE_DEPS` in `scripts/check-architecture.py` to match the actual crate names in `Cargo.toml` and `crates/*`.
3. Add a brief crate table to the target repository's `AGENTS.md` under `Navigation`.
4. Run `python3 scripts/verify.py` (Windows: `python scripts/verify.py`).
