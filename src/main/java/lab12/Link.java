package lab12;

enum Link {
    A(20, 0.010), B(100, 0.090);

    final int mbps;
    final double latency;

    Link(int mbps, double latency) {
        this.mbps = mbps;
        this.latency = latency;
    }

    double transmission(Job job) {
        return job.bytes() * 8.0 / (mbps * 1_000_000);
    }

    double transfer(Job job) {
        return transmission(job) + latency;
    }
}
