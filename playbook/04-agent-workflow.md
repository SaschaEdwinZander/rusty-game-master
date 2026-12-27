# 04 — Agent Workflow

Design repository steering files so every turn stays focused, cheap, and deterministic.

## File Roles & Context Budget

| File | Loaded When | Content | Target Size |
|---|---|---|---|
| `AGENTS.md` | Every agent turn | Navigation pointers, non-obvious conventions, single verification command | `<= 40` lines |
| `CODING_STANDARDS.md` | PR / diff review | Genuine judgement calls that no script can check | `<= 60` lines |
| `GLOSSARY.md` | Lazily on domain work | Canonical terms with `_Avoid_`, zero implementation details | Tight |
| `docs/adr/*.md` | Before architectural edits | Hard-to-reverse, surprising trade-offs (1–3 sentences + optional sections) | Concise |
| `scripts/verify.py` | Before finishing changes | All deterministic checks | Single script |

Never duplicate rules between `AGENTS.md`, `CODING_STANDARDS.md`, and automated scripts. If a rule is mechanical, build or update a check script and delete the prose rule. Keep generated target repos tool-agnostic (`AGENTS.md`, `CODING_STANDARDS.md` — no editor- or vendor-specific instruction files).

## Skill Invocation Discipline

The three skills in `rusty-game-master` are **user-invoked** (`disable-model-invocation: true`), costing zero always-loaded context during normal coding:

- `/start-rust-project` — scaffold a new solo-OSS Rust project
- `/harden-rust-project` — retrofit guardrails onto an existing Rust repo
- `/audit-rust-project` — run a read-only maintainability and guardrail-drift audit

## External Workflow Interop (Optional)

`rusty-game-master` bundles **no** external skill packs. At the end of `/start-rust-project`, detect whether optional planning/review skills (such as Matt Pocock's `setup-matt-pocock-skills` and `grill-with-docs`) are installed in the user's environment.

### Path A — External Engineering Skills Installed

Recommend this handoff sequence (the user invokes each manually since user-invoked skills cannot trigger one another):

1. `/setup-matt-pocock-skills` (configure issue tracker, triage labels, and `docs/agents/domain.md` — `AGENTS.md`, `docs/adr/`, and lazy `GLOSSARY.md` are already compatible)
2. `/grill-with-docs` (sharpen scope, vocabulary, and ADRs)
3. `/to-spec` → `/to-tickets`
4. `/implement` → `/code-review` → `/retro`

### Path B — Standalone Fallback (No External Skills Required)

The scaffolded repository is 100% self-contained without any third-party skills. Recommend this minimal loop:

1. **Clarify scope & terms:** add project-specific terms (1–2 sentences + `_Avoid_`) to `GLOSSARY.md` as they solidify.
2. **Record real trade-offs:** write a short `docs/adr/NNNN-slug.md` only when a decision is hard to reverse, surprising without context, and the result of a real trade-off.
3. **Implement in small vertical slices** following `AGENTS.md` and `CODING_STANDARDS.md`.
4. **Verify before every commit:** run `python3 scripts/verify.py` (Windows: `python scripts/verify.py`) and keep commits Conventional (`feat:`, `fix:`, `refactor:`, `chore:`, `docs:`).
5. **Periodic maintenance:** run `/audit-rust-project` when returning to the repo after a break or before cutting a release.

Users can always install Matt Pocock's (or similar) skills later without restructuring the repository.
