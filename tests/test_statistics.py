from src.netwatch.statistics import HostStats


def test_packet_loss_five_percent():
    stats = HostStats()
    for _ in range(95):
        stats.record(True, 20.0)
    for _ in range(5):
        stats.record(False, None)
    assert stats.total == 100
    assert stats.failed == 5
    assert stats.packet_loss == 5.0


def test_latency_min_avg_max():
    stats = HostStats()
    for latency in (10.0, 20.0, 30.0):
        stats.record(True, latency)
    assert stats.min_latency == 10.0
    assert stats.avg_latency == 20.0
    assert stats.max_latency == 30.0


def test_empty_stats_do_not_crash():
    stats = HostStats()
    assert stats.packet_loss == 0.0
    assert stats.avg_latency is None
    assert stats.min_latency is None
    assert stats.max_latency is None


def test_all_failures():
    stats = HostStats()
    for _ in range(4):
        stats.record(False, None)
    assert stats.packet_loss == 100.0
    assert stats.avg_latency is None
