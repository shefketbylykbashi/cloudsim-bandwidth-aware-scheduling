package lab12;

import java.util.*;
import org.cloudbus.cloudsim.*;
import org.cloudbus.cloudsim.core.*;

final class SchedulingBroker extends DatacenterBroker {
    private enum Event implements CloudSimTags { DISPATCH, TRANSMITTED }

    private static final class Ingress extends SimEntity {
        private final int datacenter;

        Ingress(Link link, int datacenter) {
            super("Ingress_" + link);
            this.datacenter = datacenter;
            // NetworkTopology persists across CloudSim.init calls in the same JVM.
            if (NetworkTopology.getDelay(getId(), datacenter) == 0)
                NetworkTopology.addLink(getId(), datacenter, link.mbps, link.latency);
        }

        @Override public void processEvent(SimEvent event) {
            if (event.getTag() != Event.TRANSMITTED) throw new IllegalStateException("Unknown ingress event");
            sendNow(datacenter, CloudActionTags.CLOUDLET_SUBMIT, event.getData());
        }
    }

    private final List<Job> jobs;
    private final Scheduler scheduler;
    private final Map<Link, Ingress> ingress = new EnumMap<>(Link.class);
    private final Map<Integer, Scheduler.Dispatch> sent = new HashMap<>();
    private final List<Measurement> results = new ArrayList<>();
    private double origin;

    SchedulingBroker(int datacenter, List<Job> jobs, Scheduler.Policy policy, double threshold) throws Exception {
        super("Broker");
        this.jobs = List.copyOf(jobs);
        scheduler = new Scheduler(jobs, policy, threshold);
        for (Link link : Link.values()) ingress.put(link, new Ingress(link, datacenter));
    }

    @Override protected void submitCloudlets() {
        origin = CloudSim.clock();
        jobs.stream().mapToDouble(Job::arrival).distinct().forEach(t -> schedule(getId(), t, Event.DISPATCH));
    }

    @Override protected void processOtherEvent(SimEvent event) {
        if (event.getTag() != Event.DISPATCH) throw new IllegalStateException("Unknown broker event");
        for (Scheduler.Dispatch dispatch : scheduler.dispatch(CloudSim.clock() - origin)) {
            Job job = dispatch.job();
            Link link = dispatch.link();
            var full = new UtilizationModelFull();
            var task = new Cloudlet(job.id(), job.mi(), 1, job.bytes(), 1, full, full, full);
            task.setUserId(getId());
            task.setGuestId(getGuestsCreatedList().getFirst().getId());
            sent.put(job.id(), dispatch);
            getCloudletSubmittedList().add(task);
            // Release the sender after serialization. The ingress adds propagation once.
            double delay = link.transmission(job);
            schedule(ingress.get(link).getId(), delay, Event.TRANSMITTED, task);
            schedule(getId(), delay, Event.DISPATCH);
        }
    }

    @Override protected void processCloudletReturn(SimEvent event) {
        Cloudlet task = (Cloudlet) event.getData();
        var dispatch = sent.remove(task.getCloudletId());
        if (dispatch == null || task.getStatus() != Cloudlet.CloudletStatus.SUCCESS)
            throw new IllegalStateException("Invalid completion for task " + task.getCloudletId());
        getCloudletReceivedList().add(task);
        results.add(new Measurement(dispatch, task.getSubmissionTime() - origin,
                task.getExecStartTime() - origin, task.getExecFinishTime() - origin));
        if (results.size() == jobs.size()) {
            clearDatacenters();
            finishExecution();
        }
    }

    List<Measurement> results() {
        if (results.size() != jobs.size()) throw new IllegalStateException("Missing cloudlets");
        return List.copyOf(results);
    }
}
