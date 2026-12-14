import LabModel
import SwiftUI

struct ThresholdTable: View {
    @Environment(\.language) private var t
    let rows: [ThresholdRow]
    let active: Double?
    let replay: (ThresholdRow) -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 4) {
            HStack(spacing: 8) {
                Text(t("Threshold", "Pragu")).frame(width: 92, alignment: .leading)
                cell(t("Wait #0", "Pritja nr. 0"))
                cell(t("Max wait", "Pritja maks."))
                cell(t("Mean time", "Mesatarja"))
                cell(t("Last finish", "Fundi"))
                cell(t("Prioritized", "Me përparësi"))
                Text(t("Replay #0", "Riluaj nr. 0")).frame(width: 83)
            }
            .foregroundStyle(.secondary).font(.callout).padding(.horizontal, 10)
            Divider()
            ForEach(rows) { row in
                let chosen = row.seconds == active
                HStack(spacing: 8) {
                    Text(row.seconds.map { "\($0.digits(2)) s" } ?? t("Off", "Pa prag"))
                        .frame(width: 92, alignment: .leading)
                    cell(row.jobWait.map { "\($0.digits()) s" } ?? "–")
                    cell("\(row.sample.maxWait.digits()) s")
                    cell("\(row.sample.completion.digits()) s")
                    cell("\(row.sample.makespan.digits()) s")
                    cell(String(row.sample.priorityCount))
                    Button(t("Replay #0", "Riluaj nr. 0"), systemImage: "play.circle.fill") {
                        replay(row)
                    }
                    .labelStyle(.iconOnly).buttonStyle(.borderless)
                    .frame(width: 83).font(.title3)
                    .help(t("Load this run and replay job 0", "Hap këtë simulim dhe riluaj punën nr. 0"))
                }
                .fontWeight(chosen ? .bold : .regular)
                .padding(.horizontal, 10).frame(minHeight: 32)
                .background(chosen ? Color.teal.opacity(0.16) : .clear, in: .rect(cornerRadius: 8))
            }
        }
        .monospacedDigit()
    }

    private func cell(_ text: String) -> some View {
        Text(text).frame(maxWidth: .infinity, alignment: .trailing)
    }
}
