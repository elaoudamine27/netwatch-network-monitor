import re
import subprocess


def ping_host(address, timeout=2):
    """Ping a host once. Return (is_online, latency_ms or None)."""
    try:
        result = subprocess.run(
            ["ping", "-c", "1", "-W", str(timeout), address],
            capture_output=True,
            text=True,
            timeout=timeout + 2,
        )
    except subprocess.TimeoutExpired:
        return False, None

    if result.returncode != 0:
        return False, None

    match = re.search(r"time[=<]([\d.]+)\s*ms", result.stdout)
    latency = float(match.group(1)) if match else None
    return True, latency
