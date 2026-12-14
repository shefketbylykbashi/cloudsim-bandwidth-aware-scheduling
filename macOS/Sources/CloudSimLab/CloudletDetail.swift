import SwiftUI
import LabModel

struct CloudletDetail: View {
    @Environment(\.dismiss) private var dismiss
    @Environment(\.language) private var t
    let job: Cloudlet
    let policy: Policy
    let samples: [Sample]
    let replay: (Int) -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 18) {
            HStack {
                Text("\(t("Cloudlet", "Puna")) #\(job.id)").font(.title.bold())
                Spacer()
                Button(t("Replay", "Riluaj"), systemImage: "play.circle") {
                    dismiss()
                    replay(job.id)
                }
                Button(t("Done", "Mbyll")) { dismiss() }.keyboardShortcut(.defaultAction)
            }
            Text("\(t.policy(policy))   ·   \(job.fileSize)   ·   \(job.instructions) MI")
                .foregroundStyle(.secondary)
            Divider()
            HStack {
                Text("\(t("Link", "Rruga")) \(job.link)").bold()
                Text("\(job.rate) Mb/s  ·  \((job.latency * 1000).digits(0)) ms")
                Spacer()
                if job.priority {
                    Label(t("Aging priority", "Me përparësi"), systemImage: "arrow.up.circle.fill").foregroundStyle(.teal)
                }
            }
            VStack(spacing: 10) {
                line(t("Wait for link", "Pritja për lidhje"), job.wait)
                line(t("Transmission", "Transmetimi"), job.transmission)
                line(t("Propagation", "Përhapja"), job.latency)
                line(t("Wait for CPU", "Pritja për CPU"), job.cpuWait)
                line(t("CPU execution", "Ekzekutimi në CPU"), job.cpu)
                Divider()
                line(t("Total time", "Koha totale"), job.completion).bold()
            }
            .padding(15).background(.quaternary.opacity(0.45), in: .rect(cornerRadius: 12))
            Text(t("Completion by policy", "Koha sipas politikës")).font(.headline)
            ForEach(samples) { sample in
                if let match = sample.tasks.first(where: { $0.id == job.id }) {
                    HStack {
                        Circle().fill(sample.policy.color).frame(width: 9, height: 9)
                        Text(t.policy(sample.policy)).frame(width: 145, alignment: .leading)
                        Text("\(t("Link", "Rruga")) \(match.link)").foregroundStyle(.secondary)
                        Spacer()
                        Text("\(match.completion.digits()) s")
                    }
                    .fontWeight(policy == sample.policy ? .bold : .regular)
                }
            }
        }
        .monospacedDigit().padding(26).frame(width: 470)
    }

    private func line(_ title: String, _ seconds: Double) -> some View {
        LabeledContent(title, value: "\(seconds.digits()) s")
    }
}
