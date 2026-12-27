from datetime import datetime, timedelta

from src.netwatch.alerts import AlertManager

BASE = datetime(2026, 12, 28, 4, 30, 0)


def feed(manager, results, name="Host", step=5):
    """Feed a list of True/False results; return [(index, kind)] for alerts."""
    events = []
    for i, online in enumerate(results):
        now = BASE + timedelta(seconds=i * step)
        alert = manager.update(name, "1.2.3.4", online, now)
        if alert:
            events.append((i, alert.kind))
    return events


def test_no_alert_before_threshold():
    assert feed(AlertManager(failure_threshold=3), [False, False]) == []


def test_single_blip_does_not_alert():
    assert feed(AlertManager(), [False, False, True, False, False, True]) == []


def test_one_offline_alert_then_silence():
    events = feed(AlertManager(failure_threshold=3), [False] * 6)
    assert events == [(2, "OFFLINE")]


def test_one_recovery_alert():
    events = feed(AlertManager(failure_threshold=3), [False, False, False, False, True, True])
    assert events == [(2, "OFFLINE"), (4, "RECOVERED")]


def test_no_recovery_alert_if_never_alerted():
    assert feed(AlertManager(), [False, True, True]) == []


def test_cooldown_suppresses_flapping():
    manager = AlertManager(failure_threshold=2, cooldown=60)
    # down (alert at 1), up (recovered at 2), down again within cooldown
    results = [False, False, True, False, False, False]
    events = feed(manager, results)
    assert events == [(1, "OFFLINE"), (2, "RECOVERED")]


def test_alert_after_cooldown_expires():
    manager = AlertManager(failure_threshold=2, cooldown=20)
    results = [False, False, True, False, False, False, False, False]
    events = feed(manager, results)
    assert events[0] == (1, "OFFLINE")
    assert events[1] == (2, "RECOVERED")
    assert events[2][1] == "OFFLINE"


def test_hosts_are_tracked_independently():
    manager = AlertManager(failure_threshold=2)
    now = BASE
    assert manager.update("A", "1.1.1.1", False, now) is None
    assert manager.update("B", "2.2.2.2", True, now) is None
    alert = manager.update("A", "1.1.1.1", False, now)
    assert alert is not None and alert.name == "A"
    assert manager.update("B", "2.2.2.2", True, now) is None
