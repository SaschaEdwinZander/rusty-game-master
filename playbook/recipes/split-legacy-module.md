# Recipe: Split a Legacy Module Under 450 Lines

Use when touching a Rust file listed in `LEGACY_LIMITS` in `scripts/check-module-size.py` or approaching the 450-production-line limit.

## Steps

1. **Identify cohesive seams:** group functions by responsibility (e.g., read path, write/staging path, path validation, metadata mapping, transfer ops).
2. **Extract one seam at a time:** move it into a focused submodule declared with standard `mod foo;` (avoid `#[path = "..."]`).
3. **Keep behavior unchanged:** do not mix feature changes into the structural move; rely on existing unit/integration tests.
4. **Lower the ratchet immediately:** update `LEGACY_LIMITS` in `scripts/check-module-size.py` to the file's new production line count, or delete the entry once it is `<= 450`.
5. **Simplify pass:** remove newly redundant `pub(crate)` shims or single-use wrappers left behind by the split.
6. **Verify:** run `python3 scripts/verify.py --quiet` (Windows: `python scripts/verify.py --quiet`).
