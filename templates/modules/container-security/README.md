# Module: `container-security` (Opt-In)

Adds a minimal multi-stage `Dockerfile` (non-root runtime user) and a scheduled Trivy CVE workflow kept **off** the pull-request path.

## Files

- `Dockerfile` — Multi-stage build using a minimal runtime image and dedicated non-root system user.
- `.github/workflows/security.yml` — Trivy filesystem and container CVE scans with Shields.io badge JSON output, running only on `schedule`, `push` to `main`, and `workflow_dispatch` (never duplicating `cargo-audit` from `ci.yml`).

## Adaptation Checklist

1. Replace `{{PROJECT_NAME}}`, `{{DESCRIPTION}}`, `{{REPO_URL}}`, `{{LICENSE}}`, and `{{APP_ENV_PREFIX}}`.
2. Pin base image digests in `Dockerfile` (e.g., via `docker buildx imagetools inspect <image>`).
3. Resolve and replace `{{TRIVY_ACTION_SHA}}` and `{{UPLOAD_SARIF_ACTION_SHA}}` in `security.yml` with verified full commit SHAs (e.g., via `git ls-remote`).
4. Add a grouped `docker` entry to `.github/dependabot.yml`:

   ```yaml
   - package-ecosystem: "docker"
     directory: "/"
     schedule:
       interval: "monthly"
     open-pull-requests-limit: 3
     groups:
       docker:
         patterns:
           - "*"
   ```

5. If adding a `docker-compose.yml`, default to `cap_drop: [ALL]`, `no-new-privileges:true`, and loopback binding (`127.0.0.1`) for exposed HTTP services.
6. In `ci.yml`, consider adding Docker build-layer caching (`cache-from`/`cache-to: type=gha`) so PR image builds stay fast.
