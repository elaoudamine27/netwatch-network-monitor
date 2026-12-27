import pytest

from src.netwatch.graphs import (
    availability,
    generate_all,
    load_data,
    packet_loss_by_window,
)

CSV = """timestamp,host,address,status,latency_ms
2026-12-28T04:30:00,A,1.1.1.1,ONLINE,10.0
2026-12-28T04:30:20,A,1.1.1.1,OFFLINE,
2026-12-28T04:30:40,A,1.1.1.1,ONLINE,30.0
2026-12-28T04:31:00,A,1.1.1.1,OFFLINE,
2026-12-28T04:30:00,B,2.2.2.2,OFFLINE,
2026-12-28T04:31:20,B,2.2.2.2,OFFLINE,
"""


@pytest.fixture
def csv_path(tmp_path):
    path = tmp_path / "monitoring.csv"
    path.write_text(CSV)
    return path


def test_packet_loss_per_window(csv_path):
    loss = packet_loss_by_window(load_data(csv_path), "1min")
    assert loss["A"].iloc[0] == pytest.approx(100 / 3)  # 1 of 3 failed
    assert loss["A"].iloc[1] == pytest.approx(100.0)
    assert loss["B"].iloc[0] == pytest.approx(100.0)


def test_availability(csv_path):
    avail = availability(load_data(csv_path))
    assert avail["A"] == pytest.approx(50.0)
    assert avail["B"] == pytest.approx(0.0)


def test_generate_all_creates_images(csv_path, tmp_path):
    paths = generate_all(csv_path, tmp_path / "out")
    assert len(paths) == 3
    assert all(p.exists() and p.stat().st_size > 0 for p in paths)


def test_missing_csv_exits_cleanly(tmp_path):
    with pytest.raises(SystemExit):
        load_data(tmp_path / "nope.csv")
