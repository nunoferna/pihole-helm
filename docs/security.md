# Security release gate

Run `scripts/validation/security-gate.py --reports /tmp/pihole-security --output /tmp/pihole-security-summary.json` with Helm, PyYAML and Trivy 0.76.2. The gate renders real manifests with Helm, requires a nonempty Kubernetes scan, then scans the pinned Pi-hole and exporter images separately for amd64 and arm64. HIGH and CRITICAL vulnerabilities in the upstream Pi-hole and exporter images generate GitHub Actions warnings for each architecture. Chart releases can proceed with these findings. A passing image_scan records a completed scan. Its advisories field lists CVEs and affected package versions. Empty results, architecture mismatches, scanner errors and download failures block release. The raw reports remain in the chosen reports directory.

Trivy's embedded Helm renderer cannot evaluate this chart's compatibility file reliably and can report success after skipping the chart. This is why the gate scans Helm-rendered Kubernetes YAML and checks that resources were inspected.

GitHub Code Scanning receives the full Trivy manifest report on chart pushes to `main`, Monday scans and manual runs of **Security release gate** on `main`. The `trivy-scan` job renders each template separately so findings link to the source template. Line numbers refer to rendered YAML. Verify the latest `helm-misconfigurations` analysis commit when reviewing alerts. Release exceptions remain visible in that report.

Two manifest findings have narrowly scoped exceptions in the gate. Trivy also reports KSV014 as `KSV-0014` and AVD-KSV-0109 as `KSV-0109`.

| Finding | Accepted scope and reason |
| --- | --- |
| KSV014 | Only the `pihole` container in the rendered DNS StatefulSet. The pinned stock image requires writable root files during startup, cron installation and privilege setup. Prior runtime experiments rejected read-only-root startup. Exporter, tests and scheduled DNS checks must retain read-only roots. |
| AVD-KSV-0109 | Only the exact policy ConfigMap containing the reviewed `import-lists.sh`, `policy.jq` and policy JSON. The flagged text is the shell runner's jq `{password:...}` expression, which reads the local CLI credential at runtime; it contains no credential. The gate checks both exact source files, allowed data keys, artifact identity and the complete scanner message. Extra secret keys or other findings fail. |

The default image retains a root startup process and selected capabilities before running FTL as the Pi-hole user. This chart does not claim Kubernetes Restricted Pod Security compatibility. Keep administration private, use versioned external Secrets, restrict clients with NetworkPolicy and configure upstream/list-mirror egress for your CNI. No ServiceAccount token is mounted by default. Native and chart logs never intentionally print passwords.

The security result is time-sensitive. Repeat these scans at promotion and on a schedule; pinning an image does not freeze its vulnerability status. Review the security-evidence artifact for upstream fixes. New manifest violations require remediation or a separately reviewed, expiring exception before release.
