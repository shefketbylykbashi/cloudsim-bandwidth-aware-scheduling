import Foundation
import Testing
import LabModel

struct ExperimentTests {
    private let project = URL(filePath: #filePath).deletingLastPathComponent()
        .deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()

    @Test func matchesJavaReference() async throws {
        let result = try await Engine.current.run(threshold: 2)
        let saved = project.appending(path: "results")
        #expect(result.summaryCSV == (try Data(contentsOf: saved.appending(path: "summary.csv"))))
        #expect(result.tasksCSV == (try Data(contentsOf: saved.appending(path: "tasks.csv"))))
        #expect(Scenario.allCases.flatMap { result[$0] }.flatMap(\.tasks).count == 411)
        let mixed = try #require(result[.mixed].first { $0.policy == .aging })
        #expect(mixed.completed(at: 0) == 0)
        #expect(mixed.completed(at: 0.13) == 1)
        #expect(mixed.completed(at: mixed.makespan) == 24)
        #expect(mixed.completion == 3.690834)
    }

    @Test func thresholdChangesDispatch() async throws {
        let result = try await Engine.current.run(threshold: 1)
        let stream = try #require(result[.stream].first { $0.policy == .aging })
        #expect(result.threshold == 1)
        #expect(stream.priorityCount == 47)
        #expect(stream.maxWait == 1.96)
        #expect(result[.stream].first { $0.policy == .bandwidth }?.maxWait == 4.24)
    }

    @Test func rejectsIncompleteTraces() async throws {
        let result = try await Engine.current.run(threshold: 2)
        #expect(throws: SimulationError.self) {
            try Experiment(summary: result.summaryCSV, tasks: result.tasksCSV.dropLast(85))
        }
        #expect(throws: SimulationError.self) {
            try Experiment(summary: result.summaryCSV, tasks: result.tasksCSV + result.tasksCSV)
        }
    }

    @Test(arguments: [Double.zero, -1, .nan, .infinity])
    func rejectsInvalidThreshold(_ threshold: Double) async {
        await #expect(throws: SimulationError.self) {
            try await Engine.current.run(threshold: threshold)
        }
    }
}
