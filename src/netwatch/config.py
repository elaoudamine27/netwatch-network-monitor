import json
from pathlib import Path

DEFAULT_CONFIG = Path(__file__).resolve().parents[2] / "config" / "hosts.json"


def load_hosts(path=DEFAULT_CONFIG):
    """Load and validate the host list from a JSON file."""
    try:
        with open(path) as f:
            data = json.load(f)
    except FileNotFoundError:
        raise SystemExit(f"Config file not found: {path}")
    except json.JSONDecodeError as e:
        raise SystemExit(f"Invalid JSON in {path}: {e}")

    hosts = data.get("hosts")
    if not isinstance(hosts, list) or not hosts:
        raise SystemExit("Config must contain a non-empty 'hosts' list")

    for host in hosts:
        if "name" not in host or "address" not in host:
            raise SystemExit(f"Each host needs 'name' and 'address': {host}")

    return hosts
