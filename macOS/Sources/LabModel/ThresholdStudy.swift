import Foundation

public struct ThresholdStudy: Sendable {
    public static let presets: [Double] = [0.25, 0.5, 1, 1.5, 2, 3, 4, 5]
    private var runs: [Double: Experiment] = [:]

    public init() {}

    public mutating func record(_ run: Experiment) {
        runs[run.threshold] = run
    }

    public var missing: [Double] {
        Self.presets.filter { runs[$0] == nil }
    }

    public var thresholds: [Double] { runs.keys.sorted() }

    public subscript(_ seconds: Double) -> Experiment? { runs[seconds] }

    public func rows(for scenario: Scenario) -> [ThresholdRow] {
        guard let first = thresholds.first, let baseline = runs[first]?[scenario].first(where: { $0.policy == .bandwidth })
        else { return [] }
        let reference = ThresholdRow(seconds: nil, sample: baseline)
        return [reference] + thresholds.compactMap { seconds in
            guard let sample = runs[seconds]?[scenario].first(where: { $0.policy == .aging }) else { return nil }
            return ThresholdRow(seconds: seconds, sample: sample)
        }
    }

    public var csv: Data {
        var text = "scenario,policy,threshold_s,job0_link_wait_s,max_link_wait_s,mean_completion_s,makespan_s,priority_count\n"
        for scenario in Scenario.allCases {
            for row in rows(for: scenario) {
                let sample = row.sample
                let columns = [scenario.rawValue, sample.policy.rawValue, row.seconds.map { String($0) } ?? "",
                               row.jobWait.map { String($0) } ?? "", String(sample.maxWait), String(sample.completion),
                               String(sample.makespan), String(sample.priorityCount)]
                text += columns.joined(separator: ",") + "\n"
            }
        }
        return Data(text.utf8)
    }
}
