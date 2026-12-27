import sys
import time
from datetime import timedelta
from pathlib import Path

# Streamlit runs this file as a script, so make the project root importable.
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

import streamlit as st  # noqa: E402

from src.netwatch.graphs import (  # noqa: E402
    break_gaps, host_summary, latency_wide, load_data, packet_loss_by_window,
)
from src.netwatch.logger import DEFAULT_CSV  # noqa: E402

RANGES = {
    "Last 15 minutes": timedelta(minutes=15),
    "Last hour": timedelta(hours=1),
    "Last 24 hours": timedelta(hours=24),
    "All data": None,
}

st.set_page_config(page_title="NetWatch", page_icon="📡", layout="wide")
st.title("📡 NetWatch")
st.caption("Network Monitoring Dashboard")

# ---- Sidebar controls ----
st.sidebar.header("Controls")
time_range = st.sidebar.selectbox("Time range", list(RANGES))
auto_refresh = st.sidebar.checkbox("Auto-refresh every 5 s", value=True)
st.sidebar.caption(f"Data file: {DEFAULT_CSV.name}")

# ---- Load data ----
try:
    df = load_data()
except SystemExit as e:
    st.warning(f"{e}  Start the monitor in another terminal: python3 -m src.netwatch.main")
    st.stop()

hosts = sorted(df["host"].unique())
selected = st.sidebar.multiselect("Hosts", hosts, default=hosts)
if not selected:
    st.info("Select at least one host in the sidebar.")
    st.stop()

df = df[df["host"].isin(selected)]
window = RANGES[time_range]
if window is not None:
    df = df[df["timestamp"] >= df["timestamp"].max() - window]

summary = host_summary(df)

# ---- Headline metrics ----
online_now = int((summary["status"] == "ONLINE").sum())
avg_latency = df["latency_ms"].mean()
loss = 100 - df["online"].mean() * 100

c1, c2, c3, c4 = st.columns(4)
c1.metric("Hosts online", f"{online_now} / {len(summary)}")
c2.metric("Average latency", "-" if avg_latency != avg_latency else f"{avg_latency:.1f} ms")
c3.metric("Packet loss", f"{loss:.1f}%")
c4.metric("Uptime", f"{100 - loss:.1f}%")

# ---- Host status ----
st.subheader("Host status")
status_cols = st.columns(len(summary))
for col, (host, row) in zip(status_cols, summary.iterrows()):
    icon = "🟢" if row["status"] == "ONLINE" else "🔴"
    latency = "-" if row["last_latency_ms"] != row["last_latency_ms"] else f"{row['last_latency_ms']:.0f} ms"
    col.metric(f"{icon} {host}", row["status"])
    col.caption(f"Last latency: {latency}")

st.dataframe(
    summary.round(1).rename(columns={
        "status": "Status", "last_latency_ms": "Last (ms)", "avg_latency_ms": "Avg (ms)",
        "packet_loss_pct": "Loss (%)", "uptime_pct": "Uptime (%)", "checks": "Checks",
    }),
    use_container_width=True,
)

# ---- Charts ----
left, right = st.columns(2)
with left:
    st.subheader("Latency history (ms)")
    latency = break_gaps(latency_wide(df))
    st.line_chart(latency)
with right:
    st.subheader("Packet loss per minute (%)")
    st.line_chart(packet_loss_by_window(df, "1min"))

# ---- History table ----
st.subheader("Monitoring history")
st.dataframe(
    df.sort_values("timestamp", ascending=False)
      .drop(columns=["online"])
      .head(300),
    use_container_width=True,
    hide_index=True,
)

if auto_refresh:
    time.sleep(5)
    st.rerun()
