# Module: `daemon-adapters` (Opt-In)

Judgement rules for long-running Rust daemons and multi-adapter services (e.g., FUSE, WebDAV, HTTP/MCP servers).

## Adaptation Checklist

1. Append the contents of `CODING_STANDARDS_ADDON.md` to the target repository's `CODING_STANDARDS.md`.
2. Ensure optional driving adapters are gated behind Cargo features (default-enabled only when appropriate) and tested with `--no-default-features --locked`.
3. Write credential/session files atomically (`temp` + `fsync` + `rename` with mode `0600`) and warn when existing Unix files expose group/other permissions (`mode & 0o077 != 0`).
