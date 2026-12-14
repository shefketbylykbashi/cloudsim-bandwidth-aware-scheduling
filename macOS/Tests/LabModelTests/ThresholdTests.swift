import Foundation
import LabModel
import Testing

struct ThresholdTests {
    @Test func comparesJobAndWorkload() async throws {
        var study = ThresholdStudy()
        let reference = try await Engine.current.run(threshold: 2)
        study.record(reference)
        study.record(try await Engine.current.run(threshold: 1))
        study.record(reference)
        let rows = study.rows(for: .stream)
        #expect(rows.map(\.seconds) == [nil, 1, 2])
        #expect(rows.map(\.sample.priorityCount) == [0, 47, 1])
        #expect(rows.first?.jobWait == 4.24)
        #expect(rows.last?.jobWait == 2)
        #expect(rows.last?.sample.completion == 3.21697)
        #expect(study[2]?.tasksCSV == reference.tasksCSV)
        #expect(study.missing.count == ThresholdStudy.presets.count - 2)
    }

    @Test func exportsAllScenariosWithOneBaselineEach() async throws {
        var study = ThresholdStudy()
        #expect(study.rows(for: .stream).isEmpty)
        study.record(try await Engine.current.run(threshold: 2.25))
        study.record(try await Engine.current.run(threshold: 2))
        let lines = String(decoding: study.csv, as: UTF8.self).split(separator: "\n")
        #expect(lines.count == 13)
        #expect(lines.count(where: { $0.contains("BANDWIDTH,,") }) == 4)
        #expect(lines.contains("stream,AGING,2.0,2.0,2.0,3.21697,8.942001,1"))
        #expect(study.thresholds == [2, 2.25])
    }
}
