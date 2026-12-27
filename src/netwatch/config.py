import json
from pathlib import Path

CONFIG_DIR = Path(__file__).resolve().parents[2] / "config"


def default_config_path():
    """Use config/hosts.json if present, else the bundled example."""
    local = CONFIG_DIR / "hosts.json"
    return local if local.exists() else CONFIG_DIR / "hosts.example.json"


def load_hosts(path=None):
    """Load and validate the host list from a JSON file."""
    path = Path(path) if path else default_config_path()
    try:
        with open(path) as f:
            data = json.load(f)
    except FileNotFoundError:
        raise SystemExit(f"Config file not found: {path}")
    except json.JSONDecodeError as e:
        raise SystemExit(f"Invalid JSON in {path}: {e}")

    hosts = data.get("hosts") if isinstance(data, dict) else None
    if not isinstance(hosts, list) or not hosts:
        raise SystemExit("Config must contain a non-empty 'hosts' list")

    for host in hosts:
        if not isinstance(host, dict) or "name" not in host or "address" not in host:
            raise SystemExit(f"Each host needs 'name' and 'address': {host}")

    return hosts
