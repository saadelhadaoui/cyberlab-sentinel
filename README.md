# CyberLab Sentinel

CyberLab Sentinel is a defensive web platform for authorized computer labs. It centralizes machine inventory, SSH log analysis, web and Linux security audits, alerts, recommendations, and reports.

## Stack

- Backend: Python, FastAPI, SQLAlchemy
- Database: PostgreSQL
- Frontend: React, TanStack Start, Vite
- Authentication: JWT access and refresh tokens
- Deployment: Docker Compose

## Run with Docker

1. Create the deployment environment file:

   ```sh
   cp .env.example .env
   ```

2. Replace every placeholder password and secret in `.env`. Generate the JWT signing key with a password manager or a cryptographically secure random generator. On Linux, generate independent signing and collector keys with two runs of:

   ```sh
   openssl rand -hex 32
   ```

3. Build and start the services:

   ```sh
   docker compose up --build
   ```

The default example configuration exposes:

- Frontend: `http://localhost:8080`
- Backend API: `http://localhost:8000`
- Backend documentation: `http://localhost:8000/docs`
- PostgreSQL: `localhost:5432`

Ports, database credentials, browser origins, the public API URL, API prefix, and bootstrap administrator are all controlled by `.env`. PostgreSQL records and generated HTML reports are stored in named Docker volumes.

## Sign in

On its first successful startup, the backend creates the administrator defined by the three `BOOTSTRAP_ADMIN_*` variables. It does not create an account when those variables are empty. After the account exists, the bootstrap password can be removed from `.env` and the containers restarted.

## Monitor a Linux VM

CyberLab Sentinel includes a standard-library Python collector in `collector/`. It sends an authenticated heartbeat every ten seconds, tails new SSH authentication log entries, submits normalized events, optionally imports CIS audit JSON, and polls for approved response actions. The Machines page reports a host offline when the backend has not received a heartbeat within 30 seconds; configure this grace period with `MACHINE_OFFLINE_AFTER_SECONDS`.

1. Register the VM in the Machines page. Its registered hostname must match `hostname` on the VM.
2. Set `COLLECTOR_API_KEY` in the server `.env` to a separate random secret and restart the backend.
3. Copy `collector/cyberlab_collector.py` to the monitored VM and configure:

   ```sh
   export SENTINEL_URL=http://SENTINEL_VM_IP:8000
   export SENTINEL_COLLECTOR_KEY='value from the server environment'
   export SENTINEL_MACHINE="$(hostname)"
   sudo -E python3 cyberlab_collector.py --once
   ```

The first run starts at the end of `/var/log/auth.log`; pass `--from-start` only when historical ingestion is intentional. For continuous operation, adapt the hardened example service at `collector/cyberlab-collector.service.example`. See `collector/README.md` for details.

## Import a CIS audit

The Linux Audit page accepts the JSON format emitted by the Linux CIS Hardening Auditor in the cloned `Cybersecurity-Projects` repository. On an authorized Debian or Ubuntu test VM:

```sh
sudo cisaudit -l 1 -f json -o report.json
python3 cyberlab_collector.py --once --cis-report report.json
```

The report hostname must already be registered in Sentinel. Its score, controls, evidence, and remediation guidance are stored with the machine audit history.

## External tool integrations

Any scanner or runtime tool that emits JSON can feed Sentinel through the
collector's generic `--tool-report NAME=PATH` flag. The collector walks common
shapes (SARIF `runs[].results`, or a top-level `findings` / `results` /
`issues` / `vulnerabilities` / `hits` / `matches` / `alerts` / `detections`
array), keeps only findings of `medium` severity or above, and posts them as
events on `/api/v1/events/ingest`. Each finding is tagged with an
`event_type` that already has a matching rule in `detection_rules.yml`, so an
alert fires the moment the report is uploaded.

| CarterPerez tool | `--tool-report NAME` | Event type / rule |
| --- | --- | --- |
| `linux-cis-hardening-auditor` | `--cis-report` (existing) | Linux Audit page |
| `secrets-scanner` | `secrets` | `secret_found` |
| `dlp-scanner` | `dlp` | `dlp_match` |
| `docker-security-audit` | `docker-audit` | `docker_finding` |
| `sbom-generator-vulnerability-matcher` | `sbom` | `sbom_vuln` |
| `systemd-persistence-scanner` | `systemd-persistence` | `systemd_persistence` |
| `credential-rotation-enforcer` | `credential-rotation` | `credential_stale` |
| `credential-enumeration` | `credential-enum` | `credential_exposure` |
| `firewall-rule-engine` | `firewall-rules` | `firewall_finding` |
| `honeypot-network` | `honeypot` | `honeypot_hit` |
| `linux-ebpf-security-tracer` | `ebpf` | `ebpf_alert` |
| `network-traffic-analyzer` | `nta` | `nta_anomaly` |
| `ja3-ja4-tls-fingerprinting` | `ja3-ja4` | `tls_fingerprint` |
| `ai-threat-detection` | `ai-threat` | `ai_threat` |
| `prompt-injection-firewall` | `prompt-injection` | `prompt_injection` |

Wire any of them by pointing the collector at the tool's JSON output. Repeat
the flag for multiple tools; the collector state file tracks each report's
mtime so re-runs don't re-ingest unchanged reports.

```sh
sudo -E python3 cyberlab_collector.py --once \
  --tool-report secrets=/var/log/scans/secrets.json \
  --tool-report docker-audit=/var/log/scans/docker.json \
  --tool-report sbom=/var/log/scans/sbom.json
```

Daemons that stream events (honeypot, eBPF tracer, NTA, JA3/JA4, AI threat
detection, prompt-injection firewall) can either write their findings to a
JSON file that the collector re-reads on interval, or `POST` directly to
`/api/v1/events/ingest` with the matching `event_type` above. To tune noise,
adjust the severity or add filters on the corresponding rule in
`backend/app/rules/detection_rules.yml`.

## Detection rules and live alerts

Collector events are normalized and evaluated against `backend/app/rules/detection_rules.yml`. Rules support individual events, text patterns, and thresholds over a time window. Editing the YAML changes detection behavior without modifying Python; keep changes under version control and validate them in a lab.

The Alerts page connects to an authenticated Server-Sent Events stream. The Events page provides recent normalized telemetry with source and event-type filters.

## Approval-gated response

An analyst can propose blocking an alert source IP, but only an administrator can approve it. Even after approval, execution occurs only when both controls are explicitly enabled:

```env
RESPONSE_ACTIONS_ENABLED=true
```

```sh
sudo -E python3 cyberlab_collector.py --execute-approved-actions
```

The collector only supports the allowlisted `block_ip` action through `ufw`; unsupported actions are rejected. Leave execution disabled until alert quality has been validated.

## Existing PostgreSQL volumes

Fresh databases receive the monitoring schema automatically. For a volume created by an older version, apply the idempotent migration once from the project directory:

```sh
set -a
. ./.env
set +a
docker compose exec -T postgres psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
  < database/migrations/001_monitoring_pipeline.sql

docker compose exec -T postgres psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
  < database/migrations/002_machine_heartbeat.sql
```

## Local backend

```sh
cd backend
cp .env.example .env
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload
```

Update `backend/.env` for the database and browser origin used by your local environment.

## Local frontend

```sh
cd frontend
npm ci
VITE_API_BASE_URL=http://localhost:8000 VITE_API_PREFIX=/api/v1 npm run dev
```

## Verification

```sh
scripts/run_tests.sh
cd frontend
npm run lint
npm run typecheck
npm run format:check
npm run build
```

The project contains no offensive exploitation features and is intended only for systems you are authorized to supervise.
