# Security release gate

Run `scripts/validation/security-gate.py --reports /tmp/pihole-security --output /tmp/pihole-security-summary.json` with Helm, PyYAML and Trivy 0.76.2. The gate renders real manifests with Helm, requires a nonempty Kubernetes scan, then scans the pinned Pi-hole and exporter images separately for amd64 and arm64. HIGH and CRITICAL vulnerabilities in the upstream Pi-hole and exporter images generate GitHub Actions warnings for each architecture. Chart releases can proceed with these findings. A passing image_scan records a completed scan. Its advisories field lists CVEs and affected package versions. Empty results, architecture mismatches, scanner errors and download failures block release. The raw reports remain in the chosen reports directory.

Trivy's embedded Helm renderer cannot evaluate this chart's compatibility file reliably and can report success after skipping the chart. This is why the gate scans Helm-rendered Kubernetes YAML and checks that resources were inspected.

GitHub Code Scanning receives the full Trivy manifest report on chart pushes to `main`, Monday scans and manual runs of **Security release gate** on `main`. The `trivy-scan` job renders each template separately so findings link to the source template. Line numbers refer to rendered YAML. Verify the latest `helm-misconfigurations` analysis commit when reviewing alerts. Release exceptions remain visible in that report.

The gate and Code Scanning verify the rendered images against the exact Docker Hub repositories, tags and digests in the security fixture. The fixture must include both Pi-hole and the exporter. Trivy receives `docker.io` as a trusted registry only after that check passes. A different repository, a lookalike registry, a tag-only reference or an unapproved digest fails validation.

The sole HIGH exception is KSV014 (`KSV-0014`) for the `pihole` container of the DNS StatefulSet. The stock image requires writable root files during startup, cron installation and privilege setup. The exporter (10001), scheduled DNS check (10002) and Helm test (10003) use separate non-root user and group IDs with read-only root filesystems. The test Pod uses the same group for its credential volume.

The chart declares UDP ports 67, 547 and 123 when the corresponding DHCP, DHCPv6 or NTP feature or Service is enabled. Container port declarations are metadata. Use NetworkPolicy to restrict traffic to active listeners.

The policy ConfigMap contains jq programs. KSV-01010 matches their record keys, including `key:$key`, which identify policy records. Authentication reads the CLI credential at runtime from the mounted Pi-hole volume. ConfigMap secret findings have no release exception.

The default image retains a root startup process and selected capabilities before running FTL as the Pi-hole user. This chart does not claim Kubernetes Restricted Pod Security compatibility. Keep administration private, use versioned external Secrets, restrict clients with NetworkPolicy and configure upstream/list-mirror egress for your CNI. No ServiceAccount token is mounted by default. Native and chart logs never intentionally print passwords.

The security result is time-sensitive. Repeat these scans at promotion and on a schedule; pinning an image does not freeze its vulnerability status. Review the security-evidence artifact for upstream fixes. New manifest violations require remediation or a separately reviewed, expiring exception before release.
