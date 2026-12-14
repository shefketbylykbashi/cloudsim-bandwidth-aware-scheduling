import LabModel
import SwiftUI

struct ReplayView: View {
    @Environment(\.language) private var t
    @Environment(\.scenePhase) private var scene
    @Environment(\.accessibilityReduceMotion) private var reduceMotion
    @Bindable var model: Session
    let replay: Replay
    @State private var time = 0.0
    @State private var playing = false
    @State private var speed = 1.0

    var body: some View {
        ScrollView {
            content
        }
    }

    private var content: some View {
        let state = replay.state(at: time)
        return VStack(alignment: .leading, spacing: 17) {
            HStack {
                Text(t.scenario(model.scenario)).font(.largeTitle.bold())
                Spacer()
                Picker(t("Policy", "Politika"), selection: $model.policy) {
                    ForEach(Policy.allCases) { policy in
                        Text(t.policy(policy)).tag(policy)
                    }
                }
                .pickerStyle(.segmented).labelsHidden().fixedSize()
            }
            HStack {
                Text(status)
                    .foregroundStyle(model.pending ? AnyShapeStyle(.orange) : AnyShapeStyle(.secondary))
                Spacer()
                if let priority = replay.firstPriority {
                    Button(t("First priority dispatch", "Puna e parë me përparësi"), systemImage: "arrow.up.circle") {
                        select(priority, at: priority.start)
                    }
                }
            }
            .frame(minHeight: 22)
            ResourceTimeline(replay: replay, time: time, focus: model.focus, select: select)
            ReplayControls(replay: replay, time: $time, playing: $playing, speed: $speed)
            HStack(spacing: 12) {
                count(t("Link queue", "Në pritje të lidhjes"), state[.queued]?.count ?? 0)
                Divider()
                count(t("Propagating", "Në përhapje"), state[.propagating]?.count ?? 0)
                Divider()
                count(t("CPU queue", "Në pritje të CPU-së"), state[.waitingForCPU]?.count ?? 0)
                Divider()
                count(t("Completed", "Të përfunduara"), state[.finished]?.count ?? 0)
            }
            .frame(height: 48)
            Divider()
            if let job = replay.jobs.first(where: { $0.id == model.focus }) {
                JobJourney(job: job, replay: replay, focus: $model.focus, time: time, seek: seek)
                Divider()
                PolicyComparison(samples: model.samples, focus: job.id, time: time, policy: $model.policy)
            }
        }
        .padding(.horizontal, 26).padding(.vertical, 16)
        .onAppear {
            if let start = model.replayStart {
                seek(start)
                model.replayStart = nil
            }
        }
        .onChange(of: model.policy) { seek(min(time, replay.sample.makespan)) }
        .onChange(of: model.finished) { seek(0) }
        .onChange(of: model.running) { if model.running { playing = false } }
        .onChange(of: scene) { if scene != .active { playing = false } }
        .task(id: playing) { if playing { await advance() } }
    }

    private var status: String {
        let threshold = (model.experiment?.threshold ?? 2).digits(2)
        if model.pending {
            return t("Showing the \(threshold) s run. Run again to apply changes.",
                     "Pragu i përdorur është \(threshold) s. Nisni simulimin për ta ndryshuar.")
        }
        return t("\(replay.jobs.count) cloudlets  ·  Aging threshold \(threshold) s",
                 "\(replay.jobs.count) punë  ·  Pragu i pritjes \(threshold) s")
    }

    private func count(_ title: String, _ value: Int) -> some View {
        VStack(alignment: .leading, spacing: 4) {
            Text(title).foregroundStyle(.secondary)
            Text(value, format: .number).font(.title2.weight(.semibold)).monospacedDigit()
        }.frame(maxWidth: .infinity, alignment: .leading)
    }

    private func select(_ job: Cloudlet, at moment: Double) {
        model.focus = job.id
        seek(moment)
    }

    private func seek(_ moment: Double) {
        playing = false
        time = moment
    }

    private func advance() async {
        let clock = ContinuousClock()
        var previous = clock.now
        do {
            while playing && !Task.isCancelled {
                try await Task.sleep(for: .milliseconds(reduceMotion ? 100 : 33))
                guard playing, !Task.isCancelled else { return }
                let current = clock.now
                let elapsed = (current - previous).components
                previous = current
                let delta = Double(elapsed.seconds) + Double(elapsed.attoseconds) / 1e18
                time = min(time + speed * delta, replay.sample.makespan)
                if time >= replay.sample.makespan { playing = false }
            }
        } catch is CancellationError {
            return
        } catch {
            playing = false
            model.failure = error.localizedDescription
        }
    }
}
