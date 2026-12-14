package lab12;

import java.nio.file.*;
import java.util.*;
import java.util.function.ToDoubleFunction;

final class Results {
    private static double mean(List<Measurement> rows, ToDoubleFunction<Measurement> metric) {
        return rows.stream().mapToDouble(metric).average().orElseThrow();
    }

    static String write(Path directory, double threshold) throws Exception {
        var tasks = new StringBuilder("scenario,policy,id,arrival_s,bytes,mi,link,mbps,latency_s,dispatch_s," +
                "link_wait_s,transmission_s,received_s,transfer_s,cpu_start_s,cpu_wait_s,cpu_s,finish_s," +
                "completion_s,predicted_finish_s,priority\n");
        var summary = new StringBuilder("scenario,policy,count,threshold_s,mean_link_wait_s,max_link_wait_s," +
                "mean_transfer_s,mean_cpu_wait_s,mean_cpu_s,mean_completion_s,makespan_s,priority_count\n");
        for (var scenario : Workloads.all().entrySet()) {
            for (var policy : Scheduler.Policy.values()) {
                var rows = NetworkExample4.simulate(scenario.getValue(), policy, threshold);
                String prefix = scenario.getKey() + "," + policy;
                for (var row : rows) {
                    var d = row.dispatch();
                    var j = row.job();
                    var l = d.link();
                    tasks.append(String.format(Locale.ROOT,
                            "%s,%d,%.6f,%d,%d,%s,%d,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%b\n",
                            prefix, j.id(), j.arrival(), j.bytes(), j.mi(), l, l.mbps, l.latency, d.start(),
                            row.linkWait(), l.transmission(j), row.received(), row.transfer(), row.cpuStart(),
                            row.cpuWait(), row.cpuTime(), row.finish(), row.completion(), d.predictedFinish(), d.priority()));
                }
                summary.append(String.format(Locale.ROOT, "%s,%d,%s,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%d\n",
                        prefix, rows.size(), policy == Scheduler.Policy.AGING ? Double.toString(threshold) : "",
                        mean(rows, Measurement::linkWait), rows.stream().mapToDouble(Measurement::linkWait).max().orElseThrow(),
                        mean(rows, Measurement::transfer), mean(rows, Measurement::cpuWait), mean(rows, Measurement::cpuTime),
                        mean(rows, Measurement::completion), rows.getLast().finish(),
                        rows.stream().filter(row -> row.dispatch().priority()).count()));
            }
        }
        Files.createDirectories(directory);
        Files.writeString(directory.resolve("tasks.csv"), tasks);
        Files.writeString(directory.resolve("summary.csv"), summary);
        return summary.toString();
    }
}
