# User-Invoked Skills With Shared Reference

The three skills (`start-rust-project`, `harden-rust-project`, `audit-rust-project`) set `disable-model-invocation: true` and share reference material via plain files in `playbook/` and `templates/` rather than duplicating rules or registering model-invoked descriptions.

## Considered Options

- **User-invoked skills + shared repo files (chosen):** Zero always-loaded context cost during everyday coding sessions, clear single responsibility per lifecycle task, and a single source of truth for rules and templates.
- **Single mega-skill:** Forces every lifecycle flow (bootstrap, retrofit, read-only audit) into one sprawling prompt.
- **Model-invoked skills:** Adds permanent context load on every conversation even though these workflows only run deliberately when starting, hardening, or auditing a repo.

## Consequences

- Users invoke skills explicitly (`/start-rust-project`, `/harden-rust-project`, `/audit-rust-project`).
- Skills resolve `../../playbook/` and `../../templates/` relative to their own `SKILL.md` path, so link installation via `scripts/install-skills.py` (or `./scripts/install-skills.sh`) keeps one live source of truth.
