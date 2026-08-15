# Linux VM collector

The collector sends an authenticated heartbeat, tails an authorized VM's authentication log,
sends new lines to the normalized event-ingestion API, optionally uploads a CIS JSON report, and
polls for approved response actions. It uses only the Python standard library. Sentinel reports
the machine offline after the collector stops checking in (30 seconds by default).

Register the VM hostname in Sentinel first. On the VM, configure:

```sh
export SENTINEL_URL=http://SENTINEL_VM_IP:8000
export SENTINEL_COLLECTOR_KEY='the same random key configured on the backend'
python3 cyberlab_collector.py --once --from-start
```

Use `--cis-report /path/to/report.json` to import output created by a compatible CIS auditor. The
auditor cloned in `Cybersecurity-Projects` can generate this format with:

```sh
sudo cisaudit -l 1 -f json -o report.json
```

Automatic firewall changes require all three controls: the analyst proposes the action, an
administrator approves it, `RESPONSE_ACTIONS_ENABLED=true` is set on the backend, and the collector
is explicitly started with `--execute-approved-actions`. Without that flag the collector only
reports events and audits.
