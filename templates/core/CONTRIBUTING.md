# Contributing to `{{PROJECT_NAME}}`

Thank you for your interest in contributing! This project is maintained on a best-effort basis.

## Development Setup

- **Rust MSRV:** {{MSRV}}+ (Edition 2024)

## Verification

Before submitting changes, run the single verification entrypoint:

```bash
python3 scripts/verify.py  # Windows: python scripts/verify.py
```

Optionally, install the local pre-commit hooks (`.pre-commit-config.yaml`) to run formatting, Clippy, ShellCheck, guardrails, and YAML/TOML checks automatically before each commit:

```bash
pre-commit install
```

## Guidelines

- **Small, focused PRs:** Keep pull requests focused on changes you have personally reviewed, tested, and understand. For larger changes or new features, open an issue first to discuss scope before implementing.
- Include tests for behavioral changes.
- Keep [README.md](./README.md) up to date for user-facing changes.
- Never commit real credentials, tokens, or personal data.

## License

By contributing to `{{PROJECT_NAME}}`, you agree that your contributions will be licensed under **`{{LICENSE}}`**.
