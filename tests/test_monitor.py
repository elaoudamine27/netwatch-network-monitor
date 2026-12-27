import subprocess
from types import SimpleNamespace

from src.netwatch import monitor


def fake_run(returncode=0, stdout=""):
    def _run(*args, **kwargs):
        return SimpleNamespace(returncode=returncode, stdout=stdout)
    return _run


def test_reachable_host_returns_latency(monkeypatch):
    out = "64 bytes from 1.1.1.1: icmp_seq=1 ttl=57 time=24.5 ms\n"
    monkeypatch.setattr(monitor.subprocess, "run", fake_run(0, out))
    assert monitor.ping_host("1.1.1.1") == (True, 24.5)


def test_unreachable_host_is_offline(monkeypatch):
    monkeypatch.setattr(monitor.subprocess, "run", fake_run(1, ""))
    assert monitor.ping_host("192.0.2.1") == (False, None)


def test_timeout_is_treated_as_offline(monkeypatch):
    def boom(*args, **kwargs):
        raise subprocess.TimeoutExpired(cmd="ping", timeout=4)
    monkeypatch.setattr(monitor.subprocess, "run", boom)
    assert monitor.ping_host("10.255.255.1") == (False, None)


def test_online_but_unparseable_output_has_no_latency(monkeypatch):
    monkeypatch.setattr(monitor.subprocess, "run", fake_run(0, "garbage"))
    assert monitor.ping_host("1.1.1.1") == (True, None)
