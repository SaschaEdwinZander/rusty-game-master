# Recipe: Add a Hexagonal Adapter

Use when adding a new inbound (driving) or outbound (driven) adapter to a `hexagonal-workspace` project.

## Steps

1. **Confirm the port:** verify the needed inbound service trait or outbound port trait exists in `crates/<prefix>-api` (extend `<prefix>-api` minimally if required — do not add adapter-specific types there).
2. **Create the crate:** add `crates/<prefix>-<adapter>-impl` depending on `<prefix>-api` only (put sibling adapters in `[dev-dependencies]` only).
3. **Feature-gate optional adapters:** add an optional dependency and Cargo feature flag in root `Cargo.toml`.
4. **Update architecture guardrail:** add `<prefix>-<adapter>-impl` to `ALLOWED_WORKSPACE_DEPS` in `scripts/check-architecture.py`.
5. **Wire in composition root:** hook up construction and CLI/runtime dispatch in `src/` without placing domain logic there.
6. **Align distribution surfaces (if user-facing):** update `README.md`, `systemd/`, `packaging/`, `.env.example`, `docker-compose.yml`, `Dockerfile`, and CI smoke tests in the same PR.
7. **Verify:** run `python3 scripts/verify.py --quiet` (Windows: `python scripts/verify.py --quiet`) to confirm both default features and `--no-default-features --locked`.
