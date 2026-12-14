import LabModel
import Testing

struct ReplayTests {
    @Test func followsBothNetworkStagesAndCPU() async throws {
        let run = try await Engine.current.run(threshold: 2)
        let stream = try #require(run[.stream].first { $0.policy == .aging })
        let replay = Replay(sample: stream)
        let job = try #require(replay.firstPriority)
        #expect(job.id == 0)
        #expect(job.phase(at: 1.999) == .queued)
        #expect(job.phase(at: 2) == .transmitting)
        #expect(job.phase(at: 2.96) == .propagating)
        #expect(job.phase(at: 3.05) == .waitingForCPU)
        #expect(job.phase(at: 3.359) == .executing)
        #expect(job.phase(at: 5.758001) == .finished)
        #expect(replay.jobs.last?.phase(at: 0) == .pending)
        #expect(replay.state(at: 2)[.transmitting]?.contains(job) == true)
    }

    @Test func everyEventRespectsCapacity() async throws {
        let run = try await Engine.current.run(threshold: 2)
        for sample in Scenario.allCases.flatMap({ run[$0] }) {
            let replay = Replay(sample: sample)
            #expect(replay.events.first == 0)
            #expect(replay.events.last == sample.makespan)
            for time in replay.events {
                let state = replay.state(at: time)
                let links = state[.transmitting, default: []].map(\.link)
                #expect(links.count == Set(links).count)
                #expect(state[.executing, default: []].count <= 1)
                #expect(state[.finished, default: []].count == sample.completed(at: time))
            }
        }
    }

    @Test func movesBetweenDistinctEvents() async throws {
        let run = try await Engine.current.run(threshold: 2)
        let sample = try #require(run[.mixed].first { $0.policy == .aging })
        let replay = Replay(sample: sample)
        #expect(replay.previous(before: 0) == 0)
        #expect(replay.next(after: sample.makespan) == sample.makespan)
        for (a, b) in zip(replay.events, replay.events.dropFirst()) {
            #expect(replay.next(after: a) == b)
            #expect(replay.previous(before: b) == a)
        }
    }
}
