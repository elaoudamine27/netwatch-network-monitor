import argparse
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # render to files, no display needed
import matplotlib.pyplot as plt
import pandas as pd

from .logger import DEFAULT_CSV

DEFAULT_OUT = Path(__file__).resolve().parents[2] / "docs" / "screenshots"


def load_data(path=DEFAULT_CSV):
    """Load the monitoring CSV into a DataFrame."""
    path = Path(path)
    if not path.exists():
        raise SystemExit(f"No data file at {path}. Run NetWatch first.")
    df = pd.read_csv(path)
    if df.empty:
        raise SystemExit("The data file has no records yet. Run NetWatch first.")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    df["online"] = df["status"] == "ONLINE"
    return df.sort_values("timestamp")


def packet_loss_by_window(df, window="1min"):
    """Packet loss % per host per time window (rows: time, columns: hosts)."""
    loss = (
        df.set_index("timestamp")
        .groupby("host")["online"]
        .resample(window)
        .apply(lambda s: (1 - s.mean()) * 100)
    )
    return loss.unstack(level=0)


def availability(df):
    """Percentage of successful checks per host."""
    return df.groupby("host")["online"].mean() * 100


def latency_wide(df):
    """Latency per host as columns, one row per check round (NaN when offline)."""
    return df.groupby(["timestamp", "host"])["latency_ms"].mean().unstack("host")


def break_gaps(wide, max_gap="30s"):
    """Add an empty row before each long gap so charts break the line there."""
    wide = wide.sort_index()
    if len(wide) < 2:
        return wide
    jumps = wide.index.to_series().diff() > pd.Timedelta(max_gap)
    starts = wide.index[jumps.to_numpy()]
    if len(starts) == 0:
        return wide
    return wide.reindex(wide.index.union(starts - pd.Timedelta(seconds=1)))


def plot_latency(df, out_path):
    wide = break_gaps(latency_wide(df))
    fig, ax = plt.subplots(figsize=(11, 5))
    for host in wide.columns:
        if wide[host].notna().any():
            ax.plot(wide.index, wide[host], marker="o", markersize=3,
                    linewidth=1, label=host)
    ax.set_title("Latency over time")
    ax.set_xlabel("Time")
    ax.set_ylabel("Latency (ms)")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_packet_loss(df, out_path, window="1min"):
    loss = packet_loss_by_window(df, window)
    fig, ax = plt.subplots(figsize=(11, 5))
    for host in loss.columns:
        ax.plot(loss.index, loss[host], marker="o", markersize=4, label=host)
    ax.set_title(f"Packet loss per {window} window")
    ax.set_xlabel("Time")
    ax.set_ylabel("Packet loss (%)")
    ax.set_ylim(-5, 105)
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.autofmt_xdate()
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def plot_availability(df, out_path):
    avail = availability(df)
    fig, ax = plt.subplots(figsize=(8, 5))
    bars = ax.bar(avail.index, avail.values)
    for bar, value in zip(bars, avail.values):
        ax.text(bar.get_x() + bar.get_width() / 2, value + 1,
                f"{value:.1f}%", ha="center")
    ax.set_title("Availability (successful checks)")
    ax.set_ylabel("Availability (%)")
    ax.set_ylim(0, 110)
    ax.grid(True, axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def generate_all(csv_path=DEFAULT_CSV, out_dir=DEFAULT_OUT):
    """Create all three graphs from the CSV. Return the file paths."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    df = load_data(csv_path)
    paths = [
        out_dir / "latency.png",
        out_dir / "packet_loss.png",
        out_dir / "availability.png",
    ]
    plot_latency(df, paths[0])
    plot_packet_loss(df, paths[1])
    plot_availability(df, paths[2])
    return paths


def main():
    parser = argparse.ArgumentParser(description="Generate NetWatch graphs from the CSV log.")
    parser.add_argument("--csv", default=DEFAULT_CSV, help="path to monitoring CSV")
    parser.add_argument("--out", default=DEFAULT_OUT, help="output folder for PNG files")
    args = parser.parse_args()
    for path in generate_all(args.csv, args.out):
        print(f"Saved {path}")


if __name__ == "__main__":
    main()


def host_summary(df):
    """One row per host: latest status, latency, loss and uptime."""
    df = df.sort_values("timestamp")
    grouped = df.groupby("host")
    latest = grouped.tail(1).set_index("host")
    uptime = grouped["online"].mean() * 100
    return pd.DataFrame(
        {
            "status": latest["status"],
            "last_latency_ms": latest["latency_ms"],
            "avg_latency_ms": grouped["latency_ms"].mean(),
            "packet_loss_pct": 100 - uptime,
            "uptime_pct": uptime,
            "checks": grouped.size(),
        }
    )
