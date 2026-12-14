package lab12;

import java.util.*;
import java.util.stream.IntStream;

final class Workloads {
    private static List<Job> batch(int... sizesKB) {
        int[] lengths = {800, 200, 400, 100, 600, 300};
        return IntStream.range(0, 24)
                .mapToObj(i -> new Job(i, 0, sizesKB[i % sizesKB.length] * 1000L, lengths[i % lengths.length]))
                .toList();
    }

    static Map<String, List<Job>> all() {
        var scenarios = new LinkedHashMap<String, List<Job>>();
        scenarios.put("small", batch(50, 100, 150, 200, 125));
        scenarios.put("large", batch(4000, 6000, 8000, 5000, 10000));
        scenarios.put("mixed", batch(8000, 50, 4000, 100, 125, 2000, 6000, 150));
        var stream = new ArrayList<Job>();
        stream.add(new Job(0, 0, 12_000_000, 2400));
        for (int i = 1; i <= 64; i++)
            stream.add(new Job(i, Math.max(0, i - 4) * 0.05, 1_000_000, 100));
        scenarios.put("stream", List.copyOf(stream));
        return scenarios;
    }
}
