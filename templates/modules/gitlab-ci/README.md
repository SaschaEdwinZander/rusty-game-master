# Module: `gitlab-ci` (Opt-In)

Provides GitLab CI/CD pipelines, grouped Renovate dependency updates, and a Merge Request template for Rust projects hosted on GitLab instead of GitHub.

## Files

- `.gitlab-ci.yml` — Runs `python3 scripts/verify.py`, MSRV check, single `cargo-audit` + `cargo-deny` supply-chain checks, and tag-driven `git-cliff` releases.
- `renovate.json` — Monthly, grouped dependency updates for `cargo`, `dockerfile`, and `gitlabci`.
- `.gitlab/merge_request_templates/Default.md` — Minimal MR checklist pointing to `python3 scripts/verify.py`.

## Adaptation Checklist

1. Copy these files into the target repository root **instead of** `templates/core/.github/`.
2. Replace `{{PROJECT_NAME}}`, `{{APP_ENV_PREFIX}}`, and `{{MSRV}}` in `.gitlab-ci.yml`.
3. Update `AGENTS.md`: replace `gh pr merge --rebase` with `glab mr merge --rebase` (or GitLab's fast-forward merge setting).
4. Update `SECURITY.md`: direct reporters to GitLab **confidential issues** instead of GitHub Security Advisories.
5. In GitLab project settings (`Settings -> Merge requests`), select **Fast-forward merge** to keep history linear for `git-cliff`.
6. Optionally pin base container image tags in `.gitlab-ci.yml` to digests (Renovate's `gitlabci` manager will keep them updated).
