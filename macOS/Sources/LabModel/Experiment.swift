import Foundation

public struct Experiment: Sendable {
    public let summaryCSV: Data
    public let tasksCSV: Data
    public let threshold: Double
    private let samples: [Scenario: [Sample]]

    public subscript(scenario: Scenario) -> [Sample] {
        samples[scenario, default: []]
    }

    public init(summary: Data, tasks: Data) throws {
        summaryCSV = summary
        tasksCSV = tasks
        let rows = try CSV(summary, header: "scenario,policy,count,threshold_s,mean_link_wait_s,max_link_wait_s,mean_transfer_s,mean_cpu_wait_s,mean_cpu_s,mean_completion_s,makespan_s,priority_count")
        let trace = try CSV(tasks, header: "scenario,policy,id,arrival_s,bytes,mi,link,mbps,latency_s,dispatch_s,link_wait_s,transmission_s,received_s,transfer_s,cpu_start_s,cpu_wait_s,cpu_s,finish_s,completion_s,predicted_finish_s,priority")
        let invalid = SimulationError.invalidResults
        var groups = [Scenario: [Policy: [Cloudlet]]]()
        for row in trace.rows {
            guard let scenario = Scenario(rawValue: row[0]), let policy = Policy(rawValue: row[1]),
                  ["A", "B"].contains(row[6]), let priority = Bool(row[20]) else { throw invalid }
            let item = try Cloudlet(
                id: row.int(2), arrival: row.value(3), bytes: row.int(4), instructions: row.int(5),
                link: row[6], rate: row.int(7), latency: row.value(8), start: row.value(9),
                wait: row.value(10), transmission: row.value(11), received: row.value(12),
                transfer: row.value(13), cpuStart: row.value(14), cpuWait: row.value(15),
                cpu: row.value(16), finish: row.value(17), completion: row.value(18),
                predicted: row.value(19), priority: priority)
            guard item.bytes > 0, item.completion > 0, item.rate > 0,
                  abs(item.finish - item.arrival - item.completion) < 0.00001,
                  abs(item.wait + item.transfer + item.cpuWait + item.cpu - item.completion) < 0.00001
            else { throw invalid }
            groups[scenario, default: [:]][policy, default: []].append(item)
        }
        var results = [Scenario: [Sample]]()
        var aging: Double?
        for row in rows.rows {
            guard let scenario = Scenario(rawValue: row[0]), let policy = Policy(rawValue: row[1]),
                  let jobs = groups[scenario]?[policy]?.sorted(by: { $0.finish < $1.finish }),
                  let last = jobs.last, jobs.count == (try row.int(2)),
                  Set(jobs.map(\.id)).count == jobs.count else { throw invalid }
            if policy == .aging {
                let seconds = try row.value(3)
                guard seconds > 0, aging == nil || aging == seconds else { throw invalid }
                aging = seconds
            }
            let sample = try Sample(policy: policy, completion: row.value(9), transfer: row.value(6),
                                    makespan: row.value(10), maxWait: row.value(5),
                                    priorityCount: row.int(11), tasks: jobs)
            let average = jobs.reduce(0) { $0 + $1.completion } / Double(jobs.count)
            guard abs(average - sample.completion) < 0.00001, last.finish == sample.makespan,
                  sample.priorityCount == jobs.count(where: \.priority) else { throw invalid }
            results[scenario, default: []].append(sample)
        }
        for scenario in Scenario.allCases {
            guard let runs = results[scenario], runs.count == Policy.allCases.count,
                  Set(runs.map(\.policy)) == Set(Policy.allCases),
                  Set(runs.map { Set($0.tasks.map(\.id)) }).count == 1 else { throw invalid }
        }
        guard let aging else { throw invalid }
        threshold = aging
        samples = results
    }
}
