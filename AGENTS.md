# AGENTS.md

## Navigation

- **Canonical terminology** → read [GLOSSARY.md](./GLOSSARY.md) before naming new concepts or docs.
- **Design decisions & trade-offs** → read [docs/adr/](./docs/adr/) before changing template strategy, module defaults, or skill invocation mode.
- **Engineering standards encoded by this kit** → read [playbook/](./playbook/) when editing templates or skills.
- **Repository layout:**
  - `playbook/`: reference rules and `recipes/` checklists for human and agent
  - `templates/core/`: always-included starter templates (`{{PLACEHOLDER}}` syntax)
  - `templates/modules/`: opt-out (`hexagonal-workspace`) and opt-in modules
  - `skills/`: user-invoked `SKILL.md` workflows (`disable-model-invocation: true`)
  - `scripts/`: self-verification and symlink installer

## Conventions

- Keep this repository portable and English-only: never commit absolute home paths or fabricated commit SHAs.
- Keep `AGENTS.md` and `templates/core/AGENTS.md` compact (≤ 40 lines); put judgement rules in `CODING_STANDARDS.md` and deterministic checks in scripts.
- Skills resolve the kit root relative to their own `SKILL.md` directory (`../../playbook/`, `../../templates/`) so symlinks work from any repo.
- Use Conventional Commits and prefer rebase fast-forward merges on `main`.

## Verification

Run before finishing any change:

```bash
./scripts/verify.sh        # or: python3 scripts/verify.py (Windows: python scripts/verify.py)
```
