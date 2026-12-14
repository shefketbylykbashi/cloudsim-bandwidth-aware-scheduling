package lab12;

record Job(int id, double arrival, long bytes, long mi) {
    Job {
        if (id < 0 || !Double.isFinite(arrival) || arrival < 0 || bytes <= 0 || mi <= 0)
            throw new IllegalArgumentException("Invalid job");
    }

    double cpuSeconds() {
        return (double) mi / NetworkExample4.VM_MIPS;
    }
}
