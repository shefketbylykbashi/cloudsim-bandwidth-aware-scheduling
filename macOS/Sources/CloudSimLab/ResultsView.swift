import SwiftUI
import LabModel

struct ResultsView: View {
    @Environment(\.language) private var t
    @Bindable var model: Session
    let sample: Sample

    var body: some View {
        VStack(alignment: .leading, spacing: 18) {
            HStack(alignment: .center) {
                VStack(alignment: .leading, spacing: 4) {
                    Text(t.scenario(model.scenario)).font(.largeTitle.bold())
                    Text("\(sample.tasks.count) \(t("cloudlets", "punë"))   ·   \(sizeRange)")
                        .foregroundStyle(.secondary)
                }
                Spacer()
                if model.running {
                    ProgressView().controlSize(.small)
                } else if model.pending, let threshold = model.experiment?.threshold {
                    Label(t("Showing \(threshold.digits(2)) s. Run to update.",
                            "Rezultatet për \(threshold.digits(2)) s. Nisni simulimin për të rifreskuar."),
                          systemImage: "arrow.clockwise")
                        .foregroundStyle(.orange)
                } else if let date = model.finished {
                    Label(t("Last run", "Ekzekutimi i fundit"), systemImage: "checkmark.circle.fill")
                        .foregroundStyle(.secondary, .green)
                    Text(date, style: .time).foregroundStyle(.secondary)
                }
            }
            HStack(spacing: 22) {
                TimelineChart(samples: model.samples, selected: model.policy)
                Divider()
                PolicyPicker(samples: model.samples, selection: $model.policy)
                    .frame(width: 258)
            }
            .frame(height: 218)
            .padding(18)
            .background(.background, in: .rect(cornerRadius: 16))
            .overlay { RoundedRectangle(cornerRadius: 16).stroke(.quaternary) }
            .id(model.scenario)

            HStack(spacing: 14) {
                metric(t("Mean transfer", "Transferimi mesatar"), sample.transfer)
                Divider()
                metric(t("Longest link wait", "Pritja më e gjatë"), sample.maxWait)
                Divider()
                metric(t("Last finish", "Përfundimi i fundit"), sample.makespan)
                Divider()
                metric(t("Priority dispatches", "Me përparësi"), nil)
            }
            .frame(height: 56)
            .padding(.horizontal, 6)
            Divider()
            CloudletTable(sample: sample, samples: model.samples, replay: model.replay)
                .id(model.scenario.rawValue + model.policy.rawValue)
        }
        .padding(.horizontal, 26).padding(.top, 14).padding(.bottom, 16)
    }

    private var sizeRange: String {
        guard let minimum = sample.tasks.min(by: { $0.bytes < $1.bytes }),
              let maximum = sample.tasks.max(by: { $0.bytes < $1.bytes }) else { return "" }
        return "\(minimum.fileSize) – \(maximum.fileSize)"
    }

    private func metric(_ title: String, _ seconds: Double?) -> some View {
        VStack(alignment: .leading, spacing: 6) {
            Text(title).font(.callout).foregroundStyle(.secondary)
            Text(seconds.map { "\($0.digits()) s" } ?? String(sample.priorityCount))
                .font(.title2.weight(.semibold)).monospacedDigit()
        }.frame(maxWidth: .infinity, alignment: .leading)
    }
}
