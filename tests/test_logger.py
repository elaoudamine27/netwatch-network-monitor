import csv
from datetime import datetime

from src.netwatch.logger import CsvLogger, FIELDS


def read_rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def test_creates_file_with_header(tmp_path):
    path = tmp_path / "monitoring.csv"
    CsvLogger(path)
    with open(path) as f:
        assert f.readline().strip() == ",".join(FIELDS)


def test_online_and_offline_rows(tmp_path):
    path = tmp_path / "monitoring.csv"
    logger = CsvLogger(path)
    now = datetime(2026, 12, 28, 4, 30, 0)
    logger.log(now, "Google DNS", "8.8.8.8", True, 24.54)
    logger.log(now, "Google DNS", "8.8.8.8", False, None)
    rows = read_rows(path)
    assert rows[0]["status"] == "ONLINE"
    assert rows[0]["latency_ms"] == "24.5"
    assert rows[1]["status"] == "OFFLINE"
    assert rows[1]["latency_ms"] == ""


def test_history_survives_restart(tmp_path):
    path = tmp_path / "monitoring.csv"
    now = datetime(2026, 12, 28, 4, 30, 0)
    CsvLogger(path).log(now, "A", "1.1.1.1", True, 10.0)
    CsvLogger(path).log(now, "B", "2.2.2.2", True, 20.0)  # simulated restart
    rows = read_rows(path)
    assert [r["host"] for r in rows] == ["A", "B"]
