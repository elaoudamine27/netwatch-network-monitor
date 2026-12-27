import pandas as pd

from src.netwatch.graphs import break_gaps, latency_wide, load_data

CSV = """timestamp,host,address,status,latency_ms
2026-12-28T04:30:00,A,1.1.1.1,OFFLINE,
2026-12-28T04:30:00,B,2.2.2.2,OFFLINE,
2026-12-28T04:30:05,A,1.1.1.1,ONLINE,10.0
2026-12-28T04:30:05,B,2.2.2.2,ONLINE,20.0
"""


def make_wide():
    index = pd.to_datetime([
        "2026-12-28T04:30:00",
        "2026-12-28T04:30:05",
        "2026-12-28T04:40:00",
    ])
    return pd.DataFrame({"A": [10.0, 12.0, 11.0]}, index=index)


def test_long_gap_gets_an_empty_row():
    out = break_gaps(make_wide(), "30s")
    assert len(out) == 4
    assert out["A"].isna().sum() == 1
    assert out.index[2] == pd.Timestamp("2026-12-28T04:39:59")


def test_no_gap_leaves_data_unchanged():
    wide = make_wide().iloc[:2]
    assert len(break_gaps(wide, "30s")) == 2


def test_round_where_every_host_failed_is_kept(tmp_path):
    path = tmp_path / "monitoring.csv"
    path.write_text(CSV)
    wide = latency_wide(load_data(path))
    assert len(wide) == 2
    assert wide.iloc[0].isna().all()
