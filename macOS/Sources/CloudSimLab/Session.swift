import LabModel
import SwiftUI

@Observable @MainActor
final class Session {
    var view = LabView.results
    private(set) var study = ThresholdStudy()
    private var dates: [Double: Date] = [:]
    var focus = 0
    var replayStart: Double?
    var scenario: Scenario = .mixed {
        didSet { if scenario != oldValue { focus = 0 } }
    }
    var policy: Policy = .aging
    var threshold = 2.0
    var running = false
    var failure: String?
    private(set) var experiment: Experiment?
    private(set) var finished: Date?

    var samples: [Sample] { experiment?[scenario] ?? [] }
    var selected: Sample? { samples.first { $0.policy == policy } }
    var pending: Bool { experiment.map { $0.threshold != threshold } ?? false }

    func replay(_ id: Int) {
        focus = id
        replayStart = selected?.tasks.first { $0.id == id }?.start
        view = .replay
    }

    func start() {
        guard !running else { return }
        running = true
        failure = nil
        let seconds = threshold
        Task {
            defer { running = false }
            do {
                let run = try await Engine.current.run(threshold: seconds)
                record(run)
                experiment = run
                finished = dates[seconds]
            } catch {
                failure = error.localizedDescription
            }
        }
    }

    private func record(_ run: Experiment) {
        study.record(run)
        dates[run.threshold] = .now
    }

    func compare() async {
        do {
            for seconds in study.missing {
                try Task.checkCancellation()
                let run = try await Engine.current.run(threshold: seconds)
                try Task.checkCancellation()
                record(run)
            }
        } catch {
            if !Task.isCancelled { failure = error.localizedDescription }
        }
    }

    func replayRow(_ row: ThresholdRow) {
        guard !running else { return }
        if let seconds = row.seconds, let run = study[seconds] {
            experiment = run
            threshold = seconds
            finished = dates[seconds]
        }
        policy = row.sample.policy
        replay(0)
    }
}
