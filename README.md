# NetWatch: Network Monitoring Tool

A Python network monitoring tool for Linux that tracks host availability, latency, packet loss and uptime, with historical CSV logging, outage alerts, graphs and a live web dashboard.

![Dashboard](docs/screenshots/dashboard.png)

![Dashboard charts and history](docs/screenshots/dashboard-charts.png)

## Features

- Monitors multiple hosts in parallel (thread pool) every 5 seconds
- Reachability and latency checks using the system `ping` (ICMP) through `subprocess`
- Per-host statistics: min / avg / max latency, packet loss, successful and failed checks
- Persistent history in `data/monitoring.csv`, preserved across restarts
- Alerting with a consecutive-failure threshold and a cooldown, so a single dropped packet never triggers an alarm and an outage produces one alert and one recovery notice
- Matplotlib graphs: latency over time, packet loss per minute, availability
- Streamlit dashboard with host status, host and time-range filters, charts and a history table
- Hosts defined in a JSON file, so adding one needs no code change
- 39 unit tests (pytest), with the network mocked

## Architecture

```mermaid
flowchart LR
    CFG[config/hosts.json] --> MON[Monitoring engine<br/>monitor.py + thread pool]
    MON --> STAT[Statistics<br/>statistics.py]
    MON --> LOG[CSV logger<br/>logger.py]
    MON --> ALERT[Alert manager<br/>alerts.py]
    LOG --> CSV[(data/monitoring.csv)]
    ALERT --> ALOG[logs/alerts.log]
    CSV --> GRAPHS[Graphs<br/>graphs.py]
    CSV --> DASH[Dashboard<br/>dashboard.py]
```

The monitor and the dashboard are separate processes that share only the CSV file. The dashboard keeps working if the monitor stops, and several dashboards can read the same data.

## Screenshots

| Latency | Packet loss | Availability |
|---|---|---|
| ![Latency](docs/screenshots/latency.png) | ![Packet loss](docs/screenshots/packet_loss.png) | ![Availability](docs/screenshots/availability.png) |

## Installation

Requires Linux with `ping` (the `iputils` package) and Python 3.10 or newer.

```bash
git clone https://github.com/elaoudamine27/netwatch-network-monitor.git
cd netwatch-network-monitor
python3 -m venv .venv
source .venv/bin/activate        # fish shell: source .venv/bin/activate.fish
pip install -r requirements.txt
cp config/hosts.example.json config/hosts.json
```

Edit `config/hosts.json` to list the hosts you want to monitor. Only monitor devices and systems you own or are authorized to check.

## Usage

Start the monitor (Ctrl+C stops it cleanly and prints a summary table):

```bash
python3 -m src.netwatch.main
```

Open the dashboard in a second terminal:

```bash
streamlit run src/netwatch/dashboard.py
```

Generate static graphs from the collected data:

```bash
python3 -m src.netwatch.graphs
```

## Configuration

`config/hosts.json`:

```json
{
    "hosts": [
        {"name": "Cloudflare DNS", "address": "1.1.1.1"},
        {"name": "Local Router", "address": "192.168.1.1"}
    ]
}
```

If `config/hosts.json` does not exist, NetWatch falls back to `config/hosts.example.json`. The check interval (5 s), failure threshold (3) and alert cooldown (60 s) are constants in `src/netwatch/main.py`.

## Data format

```
timestamp,host,address,status,latency_ms
2026-12-28T04:30:00,Cloudflare DNS,1.1.1.1,ONLINE,24.5
2026-12-28T04:30:05,Cloudflare DNS,1.1.1.1,OFFLINE,
```

Packet loss is `failed checks / total checks x 100`, computed per host, either over a session or per one-minute window for the graphs.

## Alert logic

```
ONLINE -> fail -> fail -> fail (3rd in a row) -> ALERT: host offline
                                                  (silent while it stays down)
OFFLINE -> first successful check -> ALERT: host recovered (with downtime)
```

A 60-second cooldown stops a flapping host from sending a new outage alert on every cycle. Alerts are printed to the terminal and appended to `logs/alerts.log`.

## Testing

```bash
python -m pytest -v
```

The suite covers reachable, unreachable, timed-out and unparseable ping results (with `subprocess` mocked), invalid and missing configuration, empty latency data, packet loss calculations, CSV writing and restart persistence, alert behaviour (threshold, single alert, recovery, cooldown, independent hosts), and gap handling in charts.

## Lessons learned

- **A reply does not prove the target answered.** With a TUN-mode proxy running (Clash), an address that can never respond (`192.0.2.1`) appeared ONLINE with a 1 ms latency, most likely because the local proxy answered the ICMP packets itself. Monitoring through a VPN or proxy can measure the proxy rather than the target.
- **Compare hosts to locate a fault.** During a test outage, the internet hosts failed for about 35 seconds while the local router failed once. That suggests the problem was upstream of the router (the exact cause was not confirmed).
- **Configuration goes stale.** The gateway address saved in the config was from a different network, so the router check reported 100% loss. It was correct, because that address no longer existed.
- **Charts must not invent data.** Joining the last point before a gap to the first point after it draws a latency trend that was never measured, so gaps are broken explicitly.

## Limitations and roadmap

- Linux only (relies on the iputils `ping` output format)
- ICMP checks only. Planned: TCP port checks, DNS resolution checks, email alerts, SQLite storage, Docker, Prometheus/Grafana export
- Alert settings are constants rather than configuration options

## License

MIT, see [LICENSE](LICENSE).
