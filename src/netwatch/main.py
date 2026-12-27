import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

from .config import load_hosts
from .monitor import ping_host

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


def main():
    hosts = load_hosts()
    print(f"NetWatch monitoring {len(hosts)} hosts every {INTERVAL}s. Ctrl+C to stop.\n")

    try:
        with ThreadPoolExecutor(max_workers=len(hosts)) as pool:
            while True:
                started = time.monotonic()
                now = datetime.now().strftime("%H:%M:%S")
                for host, online, latency in pool.map(check_host, hosts):
                    print(format_line(now, host["name"], online, latency))
                print()
                elapsed = time.monotonic() - started
                time.sleep(max(0, INTERVAL - elapsed))
    except KeyboardInterrupt:
        print("\nNetWatch stopped. Goodbye.")


if __name__ == "__main__":
    main()
