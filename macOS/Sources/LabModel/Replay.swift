public struct Replay: Sendable {
    public let sample: Sample
    public let events: [Double]
    public let jobs: [Cloudlet]
    public let firstPriority: Cloudlet?

    public init(sample: Sample) {
        self.sample = sample
        jobs = sample.tasks.sorted { $0.id < $1.id }
        firstPriority = jobs.filter(\.priority).min { $0.start < $1.start }
        var times: Set<Double> = [0]
        for job in jobs {
            times.formUnion([job.arrival, job.start, job.released, job.received, job.cpuStart, job.finish])
        }
        events = times.sorted()
    }

    public func previous(before time: Double) -> Double {
        events.last { $0 < time } ?? 0
    }

    public func next(after time: Double) -> Double {
        events.first { $0 > time } ?? sample.makespan
    }

    public func state(at time: Double) -> [Phase: [Cloudlet]] {
        Dictionary(grouping: jobs) { $0.phase(at: time) }
    }
}
