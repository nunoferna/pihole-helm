# Repository guidance

## Scope and sources

This repository ships the Pi-hole v6 Helm chart and its policy, validation,
recovery and release tooling. Keep changes focused on the requested task.

- `charts/pihole/`: chart metadata, defaults, schema, templates and bundled files.
- `scripts/validation/test_*.py`: local chart and release contract regressions.
- `scripts/validation/*-runtime.py`: integration harnesses; inspect before running.
- `examples/`: portable configuration examples; `deploy/staging/`: environment-specific manifests and runbooks.
- `docs/`: architecture, policy lifecycle, recovery, security and release procedures.
- `.github/workflows/` and `.github/configs/`: authoritative CI commands and configuration.

Read `CONTRIBUTING.md` and the relevant runbook before changing behavior. Some
contributor examples predate the current chart; confirm values and commands
against the chart, regression tests and workflows. Read versions from
`Chart.yaml` and compatibility data rather than copying historical prose.

## Chart changes

- Keep `values.yaml`, `values.schema.json`, documentation and affected examples
  consistent. Follow existing `--`, `@schema` and `@section` comment conventions.
- Edit `README.md.gotmpl` and values annotations for the generated chart README.
  Regenerate with `helm-docs --chart-search-root charts/`. The `helm-schema`
  pre-commit hook generates the schema; review generated diffs for lost constraints.
- Use helpers in `templates/_helpers.tpl` for names and labels, gate optional
  resources, and extend functional checks for new Services.
- Add meaningful contract regressions for behavior changes in
  `scripts/validation/test_chart.py` or `test_release.py`, as appropriate.
- Follow the chart version policy in `CONTRIBUTING.md` for chart changes. Keep
  `appVersion` tied to the Pi-hole image; image upgrades must also reconcile
  digest pins and `files/compatibility.json` with validation evidence.

## Contracts to preserve

- DNS uses StatefulSets with stable identities and independent retained PVCs.
  Keep claim templates stable across chart/app version changes and selectors
  isolated from exporter, test and probe pods.
- Keep native `pihole.ftl` settings separate from Kubernetes `services.*` settings.
  Omit null native values; preserve explicit false, zero and empty values.
- Listener changes must remain consistent across FTL configuration, Services,
  probes, discovery, NetworkPolicy and exporter targets.
- Credentials must be explicit or externally supplied. Preserve deterministic
  rendering and credential-rollout behavior; never print real credentials.
- Preserve policy ownership journals, unmanaged-record protection, immutable
  revision artifacts, rollback retention and readiness checks. Consult
  `docs/policy-lifecycle.md` before changing reconciliation.
- Keep security exceptions narrowly scoped as documented in `docs/security.md`.
  Stock-image non-root/Restricted compatibility and production HA require
  evidence; do not infer them from successful template rendering.

## Local validation

Run from the repository root. Helm and Python with PyYAML are needed for chart
regressions; release regressions also exercise GPG and packaging. Use the
disposable credential fixture for lint/render commands because defaults require
an explicit credential source.

```sh
helm lint charts/pihole -f charts/pihole/ci/default-values.yaml
helm template test charts/pihole -f charts/pihole/ci/default-values.yaml
python3 -m unittest discover -s scripts/validation -p 'test_*.py' -v
ct lint --config .github/configs/ct.yaml --charts charts/pihole
pre-commit run --all-files
```

Choose checks appropriate to the change; documentation-only edits need diff and
link review. Hooks can rewrite files, so inspect their output. Report checks
actually run and any missing tools. Local checks do not replace the CI runtime,
security and HA/recovery gates.

## Runtime and release work

Read each harness and its runbook before execution. Select the intended context,
namespace and disposable fixture explicitly. A local validation request does
not imply changes to homelab staging, credentials, retained storage or client
DNS settings; run those operations only within the user's authorized scope.

Keep generated packages and scratch reports in temporary directories or ignored
`dist/`. Preserve historical reports in `docs/validation/`; record new evidence
with the exact tested source/package and environment, distinguishing failures
and coverage limits from passing checks.

Follow `docs/releasing.md`: publication promotes the exact archive from a
successful main-push CI run through the manual release workflow. Do not rebuild
or tag around that gate, overwrite conflicting releases, or claim publication
from a version bump or local report. Publishing requires user authorization.
