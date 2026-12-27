import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from .config import load_hosts
from .logger import CsvLogger
from .monitor import ping_host
from .statistics import HostStats

INTERVAL = 5  # seconds between check rounds


def check_host(host):
    """Check one host. Never raises, so one failure can't stop the loop."""
    try:
        online, latency = ping_host(host["address"])
    except Exception as e:
        print(f"  ! error checking {host['name']}: {e}")
        online, latency = False, None
    return host, online, latency


def format_line(timestamp, name, online, latency):
    status = "ONLINE" if online else "OFFLINE"
    lat = f"{latency:.0f} ms" if latency is not None else ""
    return f"[{timestamp}] {name:<20}{status:<9}{lat:>8}"


def fmt(value):
    return f"{value:.1f}" if value is not None else "-"


def print_summary(hosts, stats):
    print("\n" + "=" * 78)
    print(f"{'Host':<20}{'Checks':>7}{'OK':>6}{'Fail':>6}{'Loss':>8}{'Min':>9}{'Avg':>9}{'Max':>9}")
    print("-" * 78)
    for host in hosts:
        st = stats[host["name"]]
        print(
            f"{host['name']:<20}{st.total:>7}{st.successful:>6}{st.failed:>6}"
            f"{st.packet_loss:>7.1f}%{fmt(st.min_latency):>9}"
            f"{fmt(st.avg_latency):>9}{fmt(st.max_latency):>9}"
        )
    print("=" * 78)


def main():
    hosts = load_hosts()
    stats = {h["name"]: HostStats() for h in hosts}
    logger = CsvLogger()
    print(f"NetWatch monitoring {len(hosts)} hosts every {INTERVAL}s. Ctrl+C to stop.")
    print(f"Logging to {logger.path}\n")

    try:
        with ThreadPoolExecutor(max_workers=len(hosts)) as pool:
            while True:
                started = time.monotonic()
                now = datetime.now()
                label = now.strftime("%H:%M:%S")
                for host, online, latency in pool.map(check_host, hosts):
                    stats[host["name"]].record(online, latency)
                    logger.log(now, host["name"], host["address"], online, latency)
                    print(format_line(label, host["name"], online, latency))
                print()
                elapsed = time.monotonic() - started
                time.sleep(max(0, INTERVAL - elapsed))
    except KeyboardInterrupt:
        print("\nNetWatch stopped. Goodbye.")
        print_summary(hosts, stats)


if __name__ == "__main__":
    main()
