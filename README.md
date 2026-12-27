# NetWatch - Network Monitoring Tool

A Python-based network monitoring tool for Linux that tracks host availability, latency, packet loss, and uptime.

**Status:** in development (milestones 1-4 complete: ping monitoring, JSON config, continuous checks).

## Run

```bash
python3 -m venv .venv && source .venv/bin/activate
python3 -m src.netwatch.main
```

Edit `config/hosts.json` to choose which hosts to monitor. Only monitor hosts you are authorized to check.
