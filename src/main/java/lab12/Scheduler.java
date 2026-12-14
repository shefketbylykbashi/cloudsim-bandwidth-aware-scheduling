package lab12;

import java.util.*;

final class Scheduler {
    enum Policy { ROUND_ROBIN, BANDWIDTH, AGING }
    record Dispatch(Job job, Link link, double start, boolean priority, double predictedFinish) {
        double ready() { return start + link.transfer(job); }
    }

    private static final double EPS = 1e-9;
    private static final Comparator<Job> ORDER = Comparator.comparingDouble(Job::arrival).thenComparingInt(Job::id);
    private final Policy policy;
    private final double threshold;
    private final List<Job> pending;
    private final Map<Job, Link> assigned = new HashMap<>();
    private final Map<Link, Double> available = new EnumMap<>(Link.class);
    private final List<Dispatch> timeline = new ArrayList<>();

    Scheduler(List<Job> jobs, Policy policy, double threshold) {
        if (!Double.isFinite(threshold) || threshold <= 0) throw new IllegalArgumentException("Invalid threshold");
        if (jobs.isEmpty() || jobs.stream().map(Job::id).distinct().count() != jobs.size())
            throw new IllegalArgumentException("Expected jobs with distinct IDs");
        this.policy = policy;
        this.threshold = threshold;
        pending = new ArrayList<>(jobs);
        pending.sort(ORDER);
        if (policy == Policy.ROUND_ROBIN) {
            Link[] links = Link.values();
            for (int i = 0; i < pending.size(); i++) assigned.put(pending.get(i), links[i % links.length]);
        }
    }

    List<Dispatch> dispatch(double now) {
        List<Dispatch> selected = new ArrayList<>();
        for (var choice = choose(now); choice != null; choice = choose(now)) {
            pending.remove(choice.job());
            available.put(choice.link(), now + choice.link().transmission(choice.job()));
            timeline.add(choice);
            timeline.sort(Comparator.comparingDouble(Dispatch::ready));
            selected.add(choice);
        }
        return selected;
    }

    private Dispatch choose(double now) {
        if (pending.isEmpty() || pending.getFirst().arrival() > now + EPS) return null;
        if (policy == Policy.ROUND_ROBIN) {
            for (Job job : pending) {
                if (job.arrival() > now + EPS) break;
                Link link = assigned.get(job);
                if (free(link, now)) return estimate(job, link, now, false);
            }
            return null;
        }
        boolean priority = policy == Policy.AGING && now - pending.getFirst().arrival() + EPS >= threshold;
        Dispatch best = null;
        for (Job job : pending) {
            if (job.arrival() > now + EPS) break;
            for (Link link : Link.values()) {
                if (!free(link, now)) continue;
                Dispatch candidate = estimate(job, link, now, priority);
                if (best == null || earlier(candidate, best)) best = candidate;
            }
            if (priority) break;
        }
        return best;
    }

    private boolean earlier(Dispatch a, Dispatch b) {
        double difference = a.predictedFinish() - b.predictedFinish();
        return difference < -EPS || (Math.abs(difference) <= EPS && a.ready() < b.ready() - EPS);
    }

    private boolean free(Link link, double now) {
        return available.getOrDefault(link, 0.0) <= now + EPS;
    }

    private Dispatch estimate(Job job, Link link, double now, boolean priority) {
        double ready = now + link.transfer(job);
        double cpuFree = 0;
        for (Dispatch previous : timeline) {
            if (previous.ready() > ready + EPS) break;
            cpuFree = Math.max(cpuFree, previous.ready()) + previous.job().cpuSeconds();
        }
        return new Dispatch(job, link, now, priority, Math.max(cpuFree, ready) + job.cpuSeconds());
    }
}
