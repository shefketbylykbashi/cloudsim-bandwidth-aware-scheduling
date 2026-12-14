import LabModel
import SwiftUI

struct JobJourney: View {
    @Environment(\.language) private var t
    let job: Cloudlet
    let replay: Replay
    @Binding var focus: Int
    let time: Double
    let seek: (Double) -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 16) {
            HStack(spacing: 12) {
                Picker(t("Cloudlet", "Puna"), selection: $focus) {
                    ForEach(replay.jobs) { item in
                        Text("#\(item.id)").tag(item.id)
                    }
                }
                .fixedSize()
                Text("\(job.fileSize)   ·   \(job.instructions) MI   ·   \(t("Link", "Rruga")) \(job.link)")
                    .foregroundStyle(.secondary)
                if job.priority {
                    Label(t("Aging priority", "Me përparësi"), systemImage: "arrow.up.circle.fill")
                        .foregroundStyle(.teal)
                }
                Spacer()
                Text(t.phase(job.phase(at: time))).font(.headline)
            }
            HStack(spacing: 8) {
                milestone(t("Arrival", "Mbërritja"), job.arrival, .queued)
                milestone(t("Dispatch", "Dërgimi"), job.start, .transmitting)
                milestone(t("Link free", "Lirimi i rrugës"), job.released, .propagating)
                milestone(t("At VM", "Në VM"), job.received, .waitingForCPU)
                milestone(t("CPU start", "Nisja e CPU-së"), job.cpuStart, .executing)
                milestone(t("Finish", "Përfundimi"), job.finish, .finished)
            }
        }
        .monospacedDigit()
    }

    private func milestone(_ title: String, _ moment: Double, _ phase: Phase) -> some View {
        let active = job.phase(at: time) == phase
        return Button {
            seek(moment)
        } label: {
            VStack(spacing: 7) {
                Text(title).font(.callout)
                Text("\(moment.digits()) s").font(.headline)
            }
            .frame(maxWidth: .infinity)
            .padding(.vertical, 12)
            .background(active ? Color.accentColor.opacity(0.14) : Color.secondary.opacity(0.08),
                        in: .rect(cornerRadius: 10))
            .overlay {
                if active {
                    RoundedRectangle(cornerRadius: 10).strokeBorder(Color.accentColor, lineWidth: 1.5)
                }
            }
        }
        .buttonStyle(.plain)
        .accessibilityAddTraits(active ? .isSelected : [])
        .help("\(title) · \(moment.digits(6)) s")
    }
}

extension Language {
    func phase(_ value: Phase) -> String {
        switch value {
        case .pending: self("Not yet arrived", "Ende pa mbërritur")
        case .queued: self("Waiting for a link", "Në pritje të lidhjes")
        case .transmitting: self("Transmitting", "Në transmetim")
        case .propagating: self("In flight", "Në përhapje")
        case .waitingForCPU: self("Waiting for CPU", "Në pritje të CPU-së")
        case .executing: self("Executing", "Në ekzekutim")
        case .finished: self("Finished", "E përfunduar")
        }
    }
}
