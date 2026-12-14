# Change log

## Version 22.9.0 (2026-12-14)

- Enable AWS pod identity to map the default service account to an IAM role.

## Version 22.8.0 (2026-12-10)

- Make Caddy LMS/CMS upstream retry count, interval, and matched HTTP methods configurable with `K8S_CADDY_ASSET_RETRIES`.

## Version 22.7.0 (2026-11-24)

- LMS/CMS KEDA now uses a 2-minute Prometheus average and raises the default target from 1 to the configured uWSGI process count with a minimum of 4. Before upgrading, configure Prometheus to scrape Caddy endpoints and verify the query URL and namespace label.
- LMS/CMS KEDA scale-up stabilization increases from 0 to 60 seconds with a one-pod-per-minute cap. Scale-down stabilization increases from 120 to 900 seconds with one removal per 300 seconds (previously 60). Use the new KEDA web behavior settings to override these defaults.

## Version 22.6.1 (2026-11-23)

- Enable Python OpenTelemetry instrumentation

## Version 22.5.0 (2026-11-18)

- Set Caddy HTTP keepalive for LMS and CMS upstreams to 10 seconds by default. Set `K8S_CADDY_LMS_KEEPALIVE` to `0`, `None`, or an empty value to omit the patch.

## Version 22.4.0 (2026-11-16)

- Restore the LMS and CMS startup probes to /heartbeat.
- Make the LMS, CMS, and worker termination grace periods and pre-stop delays configurable (90 and 15 seconds by default).

## Version 22.3.0 (2026-11-12)

- Improve startup probes for lms and cms.

## Version 22.2.0 (2026-10-30)
- Update LMS, CMS, and worker CPU and memory resource defaults.
- Shorten HPA scale-down stabilization to 120 seconds for LMS, CMS, MFE, and Caddy, and 300 seconds for workers; set the percentage policy to 100%. The existing one-pod-per-60-seconds policy and `Min` selection continue to limit the rate.
- Disable LMS and CMS worker PDBs by default. If you rely on them, set `K8S_LMS_WORKER_PDB_ENABLE` and `K8S_CMS_WORKER_PDB_ENABLE` to `true` in your configuration.

## Version 22.1.0 (2026-10-28)
- feat: add optional configurable LMS and CMS Ingress request body size annotations
- fix: initialize and verify per-host KEDA metrics on every Caddy container startup before admitting the pod to metrics Service endpoints

## Version 22.0.0 (2026-09-25)
- feat: target Open edX Verawood with Tutor 22.x
- feat: add opt-in KEDA autoscaling based on Caddy in-flight requests and Celery Redis queue depth
- fix: match Tutor 22 Caddy routes using the emitted `handler="subroute"` metric label
- build: resolve Tutor runtime and development dependencies together, with Tutor 22.0.2 as the minimum runtime dependency

## Version 21.1.1 (2026-08-26)
- fix: stop the readiness probe from depending on `/heartbeat`. That endpoint checks MySQL and the modulestore, which every replica shares, so a database stall failed readiness on all pods at once, emptied the Service endpoints and took the site down while every pod stayed healthy and idle. Readiness now uses a TCP check, matching liveness. The startup probe still calls `/heartbeat`, so pods continue to join their Service only once Open edX can genuinely serve.
- feat: add `K8S_OPENEDX_READINESS_PROBE_USE_HEARTBEAT` (default `false`) to opt back in to dependency-aware readiness where replicas have independent dependencies.

## Version 21.1.0 (2026-08-25)
- feat: Implement readiness and liveness probes to avoid sending traffic to not-ready pods.

## Version 21.0.0 (2026-04-21)
- feat: add local development automation with a branding-aligned `Makefile` and dev requirements files
- feat: replace the legacy CI setup with branding-aligned GitHub Actions test and publish workflows
- ref: remove the legacy `setup.py` in favor of `pyproject.toml`
- breaking: require Python 3.11 or newer
- chore: ignore generated Tutor `config.yml` and `env/` artifacts from local test runs
- feat: target Open edX Ulmo with Tutor 21.x

## Version 20.0.0 (2026-03-17)
- feat: target Open edX Teak with Tutor 20.x
- fix: prevent invalid HPA manifests when both CPU and memory metrics are disabled
- doc: sync documentation defaults with the current plugin configuration values

## Version 19.1.0 (2026-01-26)
- feat: add PDB templates for core services with per-service enable toggles
- doc: document PDB enable flags and min-available defaults in settings
- doc: sync memory request defaults to current plugin values
- feat: add VPA templates with per-service enable flags, min/max resource bounds, controlled resources, and update mode settings

## Version 19.0.0 (Initial Release)
- feat: initial release of the Tutor K8s plugin
- feat: add Kubernetes patches for deployments, HPAs, and resource tuning
- feat: expose `K8S_*` settings to configure replicas, autoscaling, and resources
