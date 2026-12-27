# Recipe: Bump MSRV

Use when raising `rust-version` intentionally (for example, because a required dependency upgrade needs a newer compiler).

## Steps

1. **Verify the reason:** confirm no compatible patch release avoids the bump if minimizing MSRV churn matters.
2. **Update `Cargo.toml`:** bump `rust-version` in `[workspace.package]` (or `[package]`).
3. **Update docs:** update MSRV mentions in `AGENTS.md`, `CONTRIBUTING.md`, and `README.md` if listed there.
4. **Check CI:** confirm the `msrv` job reads `rust-version` dynamically from `Cargo.toml` (no hardcoded version left behind).
5. **Verify:** run `python3 scripts/verify.py --quiet` (Windows: `python scripts/verify.py --quiet`) locally and confirm the CI `msrv` job passes on the PR.
6. **Commit clearly:** use a Conventional Commit mentioning the new MSRV (e.g., `chore(deps): bump MSRV to 1.xx for <crate>`).
