import pytest

from src.netwatch.graphs import host_summary, load_data

CSV = """timestamp,host,address,status,latency_ms
2026-12-28T04:30:00,A,1.1.1.1,ONLINE,10.0
2026-12-28T04:30:20,A,1.1.1.1,OFFLINE,
2026-12-28T04:30:40,A,1.1.1.1,ONLINE,30.0
2026-12-28T04:31:00,A,1.1.1.1,OFFLINE,
2026-12-28T04:30:00,B,2.2.2.2,OFFLINE,
2026-12-28T04:31:20,B,2.2.2.2,OFFLINE,
"""


@pytest.fixture
def summary(tmp_path):
    path = tmp_path / "monitoring.csv"
    path.write_text(CSV)
    return host_summary(load_data(path))


def test_latest_status_comes_from_newest_row(summary):
    assert summary.loc["A", "status"] == "OFFLINE"


def test_uptime_and_loss_add_up_to_100(summary):
    assert summary.loc["A", "uptime_pct"] == pytest.approx(50.0)
    assert summary.loc["A", "packet_loss_pct"] == pytest.approx(50.0)


def test_average_latency_ignores_failed_checks(summary):
    assert summary.loc["A", "avg_latency_ms"] == pytest.approx(20.0)
    assert summary.loc["A", "checks"] == 4


def test_host_with_no_replies_has_no_latency(summary):
    assert summary.loc["B", "avg_latency_ms"] != summary.loc["B", "avg_latency_ms"]  # NaN
    assert summary.loc["B", "packet_loss_pct"] == pytest.approx(100.0)
