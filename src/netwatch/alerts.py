from dataclasses import dataclass
from datetime import datetime, timedelta


@dataclass
class Alert:
    kind: str  # "OFFLINE" or "RECOVERED"
    name: str
    address: str
    failures: int
    time: datetime
    downtime: timedelta | None = None


@dataclass
class _HostState:
    failures: int = 0
    alerted: bool = False
    outage_start: datetime | None = None
    last_alert: datetime | None = None


class AlertManager:
    """Tracks consecutive failures per host and decides when to alert."""

    def __init__(self, failure_threshold=3, cooldown=60):
        self.failure_threshold = failure_threshold
        self.cooldown = timedelta(seconds=cooldown)
        self._states = {}

    def update(self, name, address, online, now):
        """Feed one check result. Return an Alert, or None."""
        state = self._states.setdefault(name, _HostState())

        if online:
            alert = None
            if state.alerted:
                alert = Alert(
                    "RECOVERED", name, address, state.failures, now,
                    downtime=now - state.outage_start,
                )
            state.failures = 0
            state.alerted = False
            state.outage_start = None
            return alert

        if state.failures == 0:
            state.outage_start = now
        state.failures += 1

        if state.alerted or state.failures < self.failure_threshold:
            return None
        if state.last_alert is not None and now - state.last_alert < self.cooldown:
            return None

        state.alerted = True
        state.last_alert = now
        return Alert("OFFLINE", name, address, state.failures, now)


def format_alert(alert):
    when = alert.time.strftime("%H:%M:%S")
    if alert.kind == "OFFLINE":
        return (
            f"WARNING: {alert.name} is unreachable!\n"
            f"  Host: {alert.address}\n"
            f"  Failure count: {alert.failures}\n"
            f"  Time: {when}"
        )
    seconds = int(alert.downtime.total_seconds())
    return (
        f"RECOVERED: {alert.name} is back online\n"
        f"  Host: {alert.address}\n"
        f"  Downtime: {seconds}s ({alert.failures} failed checks)\n"
        f"  Time: {when}"
    )
