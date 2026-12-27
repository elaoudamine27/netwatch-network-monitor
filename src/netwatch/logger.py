import csv
from datetime import datetime
from pathlib import Path

FIELDS = ["timestamp", "host", "address", "status", "latency_ms"]
DEFAULT_CSV = Path(__file__).resolve().parents[2] / "data" / "monitoring.csv"


class CsvLogger:
    """Append monitoring results to a CSV file, keeping existing history."""

    def __init__(self, path=DEFAULT_CSV):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if not self.path.exists() or self.path.stat().st_size == 0:
            with open(self.path, "w", newline="") as f:
                csv.writer(f).writerow(FIELDS)

    def log(self, timestamp, name, address, online, latency):
        """Write one check result. Offline checks get an empty latency."""
        row = [
            timestamp.isoformat(timespec="seconds"),
            name,
            address,
            "ONLINE" if online else "OFFLINE",
            "" if latency is None else f"{latency:.1f}",
        ]
        with open(self.path, "a", newline="") as f:
            csv.writer(f).writerow(row)
