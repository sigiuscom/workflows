# sigiuscom/workflows

Reusable GitHub Actions workflows for all `sigiuscom/*` repos.

## How to consume

Add a caller workflow in your repo (e.g. `.github/workflows/ci.yml`):

```yaml
name: CI
on:
  push:
    branches: [main, master]
  pull_request:

concurrency:
  group: ${{ github.workflow }}-${{ github.ref }}
  cancel-in-progress: true

jobs:
  gitleaks:
    uses: sigiuscom/workflows/.github/workflows/gitleaks.yml@main

  opengrep:
    uses: sigiuscom/workflows/.github/workflows/opengrep.yml@main
    with:
      config: |
        p/python
        p/typescript
        p/owasp-top-ten

  yamllint:
    uses: sigiuscom/workflows/.github/workflows/yamllint.yml@main
    with:
      paths: 'charts'

  helm:
    uses: sigiuscom/workflows/.github/workflows/helm-lint.yml@main
    with:
      charts-dir: 'charts'
```

`nuclei` scans **live** HTTP endpoints (DAST), so it is not wired into the
default push CI. Invoke it deliberately, e.g. on a schedule or manually:

```yaml
name: DAST
on:
  schedule:
    - cron: '0 3 * * 1'
  workflow_dispatch:

jobs:
  nuclei:
    uses: sigiuscom/workflows/.github/workflows/nuclei.yml@main
    with:
      target: 'https://staging.example.com'
      severity: 'critical,high'
```

## Catalog

| Workflow | Purpose |
|---|---|
| `gitleaks.yml` | Secret scanning across full git history |
| `opengrep.yml` | SAST code scanning (Opengrep, Semgrep-rule compatible) with SARIF output |
| `nuclei.yml` | DAST scanning of live HTTP targets (Nuclei) with SARIF/JSONL output |
| `yamllint.yml` | YAML lint with GitHub annotations |
| `helm-lint.yml` | `helm lint` + `helm template` + `kubeconform` for every chart |
| `terraform.yml` | `terraform fmt -check`, `init`, `validate`, optional `plan` |
| `node-app.yml` | bun/npm/pnpm install + lint + typecheck + test + build |
| `python-app.yml` | pip install + ruff + optional mypy + pytest |
| `docker-build.yml` | Kaniko image builds on AKS runners with optional push, Trivy scan, registry mirrors, and retry controls |

`python-app.yml` pins Ruff to `0.15.22` by default for reproducible lint results.
Callers can set `ruff-version` when deliberately upgrading their lint toolchain.

For pull-request secret scans, pass `untrusted-runner: true` to `gitleaks.yml`.
That option runs the scan on `aks-untrusted` with a read-only GitHub token.

`docker-build.yml` keeps Kaniko Jobs at `backoffLimit: 0`, but starts a fresh
Job up to three total times when build logs contain an allowlisted transient
registry or network failure such as `BLOB_UNKNOWN` or a transport timeout.
Permanent build errors fail immediately. Retries preserve the immutable source,
destinations, registry routing, and build-only credential boundary.

## Conventions

Artifact uploads are temporarily off while the Actions storage quota is exhausted.
Scanners still run and fail on findings. Reports remain in job logs where emitted.
After quota recovery, set the **calling repository's** Actions variable
`ACTIONS_ARTIFACTS_ENABLED=true` to restore uploads. An unset or false value keeps
uploads off; GitHub Free private repositories cannot rely on organization variables.
Pinned callers must use a revision containing this guard; rerunning an older
revision does not apply it.

- All actions are pinned by commit SHA.
- All jobs set `FORCE_JAVASCRIPT_ACTIONS_TO_NODE24=true` (Node 20 deprecation in June 2026).
- All jobs run on `ubuntu-24.04`.
- Default permissions are `contents: read` (least privilege). Override per caller if needed.

## Adding a new reusable workflow

1. Create `.github/workflows/<name>.yml` with `on: workflow_call:`.
2. Pin every third-party action by SHA.
3. Document in the catalog above.

## Org settings prerequisite

GitHub org must allow reusable workflows from private repos:
`Settings -> Actions -> General -> Access` -> "Accessible from repositories in the 'sigiuscom' organization".
