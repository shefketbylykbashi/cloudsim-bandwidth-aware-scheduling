package lab12;

record Measurement(Scheduler.Dispatch dispatch, double received, double cpuStart, double finish) {
    Job job() { return dispatch.job(); }
    double linkWait() { return Math.max(0, dispatch.start() - job().arrival()); }
    double transfer() { return received - dispatch.start(); }
    double cpuWait() { return Math.max(0, cpuStart - received); }
    double cpuTime() { return finish - cpuStart; }
    double completion() { return finish - job().arrival(); }
}
