import Charts
import LabModel
import SwiftUI

struct ThresholdChart: View {
    @Environment(\.language) private var t
    let rows: [ThresholdRow]

    var body: some View {
        let wait = t("Link wait for #0", "Pritja e punës nr. 0 për lidhje")
        let mean = t("Mean completion", "Përfundimi mesatar")
        let threshold = t("Threshold", "Pragu")
        let metric = t("Measure", "Matja")
        VStack(alignment: .leading, spacing: 12) {
            Text(t("Waiting and completion times (s)", "Koha e pritjes dhe e përfundimit (s)"))
                .font(.headline)
            Chart(rows) { row in
                let label = row.seconds?.digits(2) ?? t("Off", "Pa prag")
                if let value = row.jobWait {
                    BarMark(x: .value(threshold, label), y: .value(wait, value))
                        .position(by: .value(metric, wait))
                        .foregroundStyle(by: .value(metric, wait))
                }
                BarMark(x: .value(threshold, label), y: .value(mean, row.sample.completion))
                    .position(by: .value(metric, mean))
                    .foregroundStyle(by: .value(metric, mean))
            }
            .chartForegroundStyleScale(domain: [wait, mean], range: [Color.indigo, .teal])
            .chartLegend(position: .bottom, alignment: .leading, spacing: 12)
            .chartYAxis { AxisMarks(position: .leading) }
            .frame(minWidth: CGFloat(rows.count) * 66, maxWidth: .infinity, minHeight: 196)
        }
        .padding(17)
        .background(.background, in: .rect(cornerRadius: 16))
        .overlay { RoundedRectangle(cornerRadius: 16).stroke(.quaternary) }
    }
}
