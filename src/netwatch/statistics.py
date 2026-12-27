class HostStats:
    """Running statistics for one monitored host."""

    def __init__(self):
        self.total = 0
        self.successful = 0
        self.latencies = []

    def record(self, online, latency):
        """Record the result of one check."""
        self.total += 1
        if online:
            self.successful += 1
            if latency is not None:
                self.latencies.append(latency)

    @property
    def failed(self):
        return self.total - self.successful

    @property
    def packet_loss(self):
        """Percentage of failed checks. 0.0 if nothing recorded yet."""
        if self.total == 0:
            return 0.0
        return self.failed / self.total * 100

    @property
    def avg_latency(self):
        if not self.latencies:
            return None
        return sum(self.latencies) / len(self.latencies)

    @property
    def min_latency(self):
        return min(self.latencies) if self.latencies else None

    @property
    def max_latency(self):
        return max(self.latencies) if self.latencies else None
