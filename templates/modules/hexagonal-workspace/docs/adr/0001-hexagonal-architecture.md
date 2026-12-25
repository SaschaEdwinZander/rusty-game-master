# ADR 0001: Hexagonal Architecture (Ports & Adapters)

- **Status:** Accepted
- **Date:** {{DATE}}

## Context

`{{PROJECT_NAME}}` separates domain logic from external I/O and entrypoints so new adapters or infrastructure swaps do not collapse into the composition root (`src/`) or create tangled adapter-to-adapter dependencies.

## Decision

This repository uses a **workspace-crate variant of Hexagonal Architecture**, enforced by Cargo crate boundaries and `scripts/check-architecture.sh`:

- **Domain & Ports (`crates/{{CRATE_PREFIX}}-api`):** domain models, DTOs, error types, inbound service traits, and outbound port traits. No dependency on concrete I/O crates or other workspace crates.
- **Application Core (`crates/{{CRATE_PREFIX}}-impl`):** implements inbound service traits against `{{CRATE_PREFIX}}-api` ports. Production dependencies restricted to `{{CRATE_PREFIX}}-api`.
- **Driven Adapters (outbound, e.g., HTTP/DB/storage):** implement outbound port traits only.
- **Driving Adapters (inbound, e.g., CLI/HTTP/MCP/WebDAV):** translate external protocols into calls on `{{CRATE_PREFIX}}-api` ports. Optional adapters are Cargo feature-gated.
- **Composition Root (`src/`):** CLI parsing, dispatch, lifecycle management, and dependency wiring only. No service trait implementations or business orchestration.

```mermaid
flowchart LR
    CR["src/ (Composition Root)"]
    DRV["Driving Adapters"]
    IMPL["{{CRATE_PREFIX}}-impl (Core)"]
    API["{{CRATE_PREFIX}}-api (Domain & Ports)"]
    DRN["Driven Adapters"]

    CR --> DRV
    CR --> IMPL
    CR --> DRN
    CR --> API

    DRV --> API
    IMPL --> API
    DRN --> API
```

Sibling adapters may appear in `[dev-dependencies]` only (for integration tests).

## Consequences

- Adding a new adapter requires only a new crate depending on `{{CRATE_PREFIX}}-api` plus minimal wiring in `src/`.
- Core business logic stays testable with lightweight mocks or in-memory adapters.
- `scripts/check-architecture.sh` rejects disallowed production edges and misaligned shared dependency versions automatically.
