## Concurrency, Locking & Resource Discipline

- **Narrow lock scopes:** Hold process and scope locks only around local state transitions and metadata commits — never across long-running network I/O (uploads, downloads, or recursive transfers).
- **Bounded lock acquisition:** Centralize lock-acquisition helpers and enforce timeouts or cancellation instead of duplicating unbounded `loop { try_lock; sleep }` polls across crates.
- **Shared credential/token lifecycle:** Long-lived adapters must share `Arc<RwLock<Credentials>>` with the refresher rather than cloning static credential snapshots.
- **Staging discipline:** Route buffered transfers and file copies through a quota-bounded staging abstraction instead of unbounded tempfiles in `/tmp`.
- **Fail-closed network services:** Require authentication by default for HTTP adapters, bind to `127.0.0.1` unless explicitly configured otherwise, and keep write/destructive operations opt-in.
