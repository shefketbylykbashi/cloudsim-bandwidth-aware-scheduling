import LabModel
import SwiftUI

struct AgingView: View {
    @Environment(\.language) private var t
    let model: Session
    @State private var loading = false

    var body: some View {
        let rows = model.study.rows(for: model.scenario)
        ScrollView {
            VStack(alignment: .leading, spacing: 16) {
                HStack {
                    Text(t.scenario(model.scenario)).font(.largeTitle.bold())
                    Spacer()
                    if loading {
                        ProgressView().controlSize(.small)
                        Text(t("Comparing thresholds…", "Po krahasohen pragjet…"))
                    } else if !model.study.missing.isEmpty {
                        Button(t("Retry", "Provo përsëri")) { Task { await compare() } }
                    } else {
                        Label(t("Comparison ready", "Krahasimi përfundoi"), systemImage: "checkmark.circle.fill")
                            .foregroundStyle(.secondary, .green)
                    }
                }
                Text(t("Aging threshold in seconds. The first row uses bandwidth-aware scheduling without aging.",
                       "Pragu i pritjes në sekonda. Rreshti i parë përdor gjerësinë e brezit pa u dhënë përparësi punëve."))
                    .foregroundStyle(.secondary)
                GeometryReader { bounds in
                    ScrollView(.horizontal) {
                        ThresholdChart(rows: rows)
                            .frame(minWidth: bounds.size.width)
                    }
                }
                .frame(height: 274)
                if model.pending {
                    Label(t("Run the simulation to include \(model.threshold.digits(2)) s.",
                            "Nisni simulimin për të përfshirë pragun \(model.threshold.digits(2)) s."),
                          systemImage: "arrow.clockwise").foregroundStyle(.orange)
                }
                ThresholdTable(rows: rows, active: model.experiment?.threshold, replay: model.replayRow)
                    .disabled(model.running)
            }
            .padding(.horizontal, 26).padding(.vertical, 16)
        }
        .task { await compare() }
    }

    private func compare() async {
        loading = true
        defer { loading = false }
        await model.compare()
    }
}
