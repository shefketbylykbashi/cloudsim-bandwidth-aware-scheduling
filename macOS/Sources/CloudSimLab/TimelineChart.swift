import Charts
import SwiftUI
import LabModel

struct TimelineChart: View {
    @Environment(\.language) private var t
    let samples: [Sample]
    let selected: Policy
    @State private var cursor: Double?

    var body: some View {
        VStack(alignment: .leading, spacing: 10) {
            HStack {
                Text(t("Completed cloudlets", "Punët e përfunduara")).font(.headline)
                Spacer()
                if let cursor, let series = samples.first(where: { $0.policy == selected }) {
                    Text("\(series.completed(at: cursor)) / \(series.tasks.count)  ·  \(cursor.digits(2)) s")
                        .monospacedDigit().foregroundStyle(.secondary)
                } else {
                    Text(t("Time (s)", "Koha (s)")).foregroundStyle(.secondary)
                }
            }
            Chart {
                ForEach(ordered) { sample in
                    let active = sample.policy == selected
                    let style = StrokeStyle(lineWidth: active ? 3 : 1.7, lineJoin: .round,
                                            dash: active ? [] : sample.policy == .roundRobin ? [6, 4] : [2, 3])
                    LineMark(x: .value("Time", 0.0), y: .value("Count", 0),
                             series: .value("Policy", sample.policy.rawValue))
                        .foregroundStyle(sample.policy.color.opacity(active ? 1 : 0.72)).lineStyle(style).interpolationMethod(.stepEnd)
                    ForEach(sample.tasks.indices, id: \.self) { index in
                        let task = sample.tasks[index]
                        let n = index + 1
                        LineMark(x: .value("Time", task.finish), y: .value("Count", n),
                                 series: .value("Policy", sample.policy.rawValue))
                            .foregroundStyle(sample.policy.color.opacity(active ? 1 : 0.72))
                            .lineStyle(style).interpolationMethod(.stepEnd)
                    }
                    PointMark(x: .value("Time", sample.makespan), y: .value("Count", sample.tasks.count))
                        .foregroundStyle(sample.policy.color).symbolSize(active ? 50 : 24)
                }
                if let cursor {
                    RuleMark(x: .value("Time", cursor)).foregroundStyle(.secondary.opacity(0.5))
                }
            }
            .chartLegend(.hidden)
            .chartXScale(domain: 0...(samples.map(\.makespan).max() ?? 1))
            .chartYScale(domain: 0...(samples.first?.tasks.count ?? 1))
            .chartYAxis { AxisMarks(position: .leading) }
            .chartOverlay { proxy in
                GeometryReader { geometry in
                    Rectangle().fill(.clear).contentShape(.rect)
                        .onContinuousHover { phase in
                            if case .active(let point) = phase, let anchor = proxy.plotFrame,
                               geometry[anchor].contains(point) {
                                cursor = proxy.value(atX: point.x - geometry[anchor].minX)
                            } else {
                                cursor = nil
                            }
                        }
                }
            }
        }
    }

    private var ordered: [Sample] {
        samples.filter { $0.policy != selected } + samples.filter { $0.policy == selected }
    }
}
