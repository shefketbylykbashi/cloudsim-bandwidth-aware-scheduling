package lab12;

import java.util.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.params.ParameterizedTest;
import org.junit.jupiter.params.provider.EnumSource;
import static lab12.Scheduler.Policy.*;
import static lab12.NetworkExample4.simulate;
import static org.junit.jupiter.api.Assertions.*;

class SchedulingTest {
    private static final double EPS = 0.00001;

    @Test void fastestPathDependsOnSize() throws Exception {
        var tiny = new Job(0, 0, 50_000, 100);
        var large = new Job(0, 0, 4_000_000, 100);
        var first = simulate(List.of(tiny), BANDWIDTH, 2).getFirst();
        var second = simulate(List.of(large), BANDWIDTH, 2).getFirst();
        assertEquals(Link.A, first.dispatch().link());
        assertEquals(0.030, first.transfer(), EPS);
        assertEquals(Link.B, second.dispatch().link());
        assertEquals(0.410, second.transfer(), EPS);
        assertEquals(0.510, second.completion(), EPS);
    }

    @Test void cpuDemandCanChangeTheFirstChoice() {
        var jobs = List.of(new Job(0, 0, 50_000, 900), new Job(1, 0, 100_000, 100));
        assertEquals(1, new Scheduler(jobs, BANDWIDTH, 2).dispatch(0).getFirst().job().id());
    }

    @Test void roundRobinKeepsIndependentQueues() {
        var scheduler = new Scheduler(Workloads.all().get("mixed"), ROUND_ROBIN, 2);
        assertEquals(2, scheduler.dispatch(0).size());
        var choice = scheduler.dispatch(0.004).getFirst();
        assertEquals(Link.B, choice.link());
        assertEquals(3, choice.job().id());
    }

    @Test void agingBreaksAStreamOfShortJobs() throws Exception {
        var jobs = Workloads.all().get("stream");
        var normal = simulate(jobs, BANDWIDTH, 2);
        var aging = simulate(jobs, AGING, 2);
        var first = normal.stream().filter(m -> m.job().id() == 0).findFirst().orElseThrow();
        var second = aging.stream().filter(m -> m.job().id() == 0).findFirst().orElseThrow();
        assertTrue(second.dispatch().priority());
        assertEquals(2, second.linkWait(), EPS);
        assertTrue(first.linkWait() > second.linkWait());
        assertEquals(normal, simulate(jobs, AGING, 100));
    }

    @Test void oldestEligibleTaskGetsNextSlot() {
        var jobs = List.of(new Job(1, 0.2, 50_000, 100), new Job(0, 0, 1_000_000, 900));
        var choice = new Scheduler(jobs, AGING, 1).dispatch(2).getFirst();
        assertEquals(0, choice.job().id());
        assertEquals(Link.B, choice.link());
    }

    @ParameterizedTest @EnumSource(Scheduler.Policy.class)
    void networkAndCpuAccounting(Scheduler.Policy policy) throws Exception {
        for (var jobs : Workloads.all().values()) {
            var rows = simulate(jobs, policy, 2);
            assertEquals(jobs.size(), rows.size());
            assertEquals(new HashSet<>(jobs), new HashSet<>(rows.stream().map(Measurement::job).toList()));
            var free = new EnumMap<Link, Double>(Link.class);
            double cpuFree = 0;
            for (var m : rows) {
                assertTrue(m.cpuStart() + EPS >= Math.max(cpuFree, m.received()));
                assertEquals(m.job().cpuSeconds(), m.cpuTime(), 0.00101);
                assertEquals(m.completion(), m.linkWait() + m.transfer() + m.cpuWait() + m.cpuTime(), EPS);
                assertEquals(m.dispatch().link().transfer(m.job()), m.transfer(), EPS);
                assertEquals(policy == AGING && m.linkWait() >= 2 - EPS, m.dispatch().priority());
                cpuFree = m.finish();
            }
            for (var d : rows.stream().map(Measurement::dispatch)
                    .sorted(Comparator.comparingDouble(Scheduler.Dispatch::start)).toList()) {
                assertTrue(d.start() + EPS >= Math.max(d.job().arrival(), free.getOrDefault(d.link(), 0.0)));
                free.put(d.link(), d.start() + d.link().transmission(d.job()));
            }
        }
    }

    @Test void invalidInputsAreRejected() {
        var job = new Job(0, 0, 50_000, 100);
        assertThrows(IllegalArgumentException.class, () -> new Scheduler(List.of(job, job), AGING, 1));
        assertThrows(IllegalArgumentException.class, () -> new Scheduler(List.of(job), AGING, -1));
        assertThrows(IllegalArgumentException.class, () -> new Job(1, 0, 0, 100));
    }
}
