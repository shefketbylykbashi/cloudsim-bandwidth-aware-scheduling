import SwiftUI
import LabModel

struct ResourceTimeline: View {
    @Environment(\.language) private var t
    let replay: Replay
    let time: Double
    let focus: Int
    let select: (Cloudlet, Double) -> Void

    var body: some View {
        VStack(spacing: 14) {
            HStack {
                Text(t("Resource timeline", "Përdorimi i burimeve")).font(.headline)
                Spacer()
                Text(t("Select a bar to inspect a cloudlet", "Zgjidhni një shirit për të parë punën"))
                    .font(.callout).foregroundStyle(.secondary)
            }
            HStack(spacing: 12) {
                VStack(alignment: .leading, spacing: 12) {
                    line("A", symbol: "network", color: .blue)
                    line("B", symbol: "network", color: .indigo)
                    line("CPU", symbol: "cpu", color: .teal)
                }
                VStack(spacing: 12) {
                    lane("A", color: .blue)
                    lane("B", color: .indigo)
                    lane("CPU", color: .teal)
                }
                .overlay {
                    GeometryReader { bounds in
                        let position = bounds.size.width * time / replay.sample.makespan
                        Rectangle().fill(.primary).frame(width: 1.5)
                            .offset(x: position - 0.75)
                        Circle().fill(.primary).frame(width: 7, height: 7)
                            .offset(x: position - 3.5, y: -5)
                    }
                    .allowsHitTesting(false)
                }
            }
            HStack {
                Text("0 s")
                Spacer()
                Text("\((replay.sample.makespan / 2).digits(2)) s")
                Spacer()
                Text("\(replay.sample.makespan.digits(2)) s")
            }
            .padding(.leading, 128)
            .foregroundStyle(.secondary).font(.caption).monospacedDigit()
        }
        .padding(17)
        .background(.background, in: .rect(cornerRadius: 16))
        .overlay { RoundedRectangle(cornerRadius: 16).stroke(.quaternary) }
    }

    private func line(_ name: String, symbol: String, color: Color) -> some View {
        let active = replay.jobs.first { job in
            name == "CPU" ? job.phase(at: time) == .executing :
                job.link == name && job.phase(at: time) == .transmitting
        }
        return HStack(spacing: 6) {
            Image(systemName: symbol).foregroundStyle(color)
            Text(name).fontWeight(.medium)
            Spacer()
            Text(active.map { "#\($0.id)" } ?? t("Idle", "Lirë"))
                .monospacedDigit().foregroundStyle(.secondary)
        }
        .frame(width: 116, height: 34)
    }

    private func lane(_ name: String, color: Color) -> some View {
        let cpu = name == "CPU"
        let tasks = cpu ? replay.jobs : replay.jobs.filter { $0.link == name }
        return GeometryReader { bounds in
            let scale = bounds.size.width / replay.sample.makespan
            ZStack(alignment: .leading) {
                RoundedRectangle(cornerRadius: 5).fill(.quaternary.opacity(0.5))
                ForEach(tasks) { job in
                    let start = cpu ? job.cpuStart : job.start
                    let end = cpu ? job.finish : job.released
                    let width = max(1, (end - start) * scale - 1)
                    let focused = job.id == focus
                    let active = time >= start && time < end
                    Button {
                        select(job, start)
                    } label: {
                        RoundedRectangle(cornerRadius: min(4, width * 0.2))
                            .fill(color.opacity(active || focused ? 1 : start > time ? 0.36 : 0.72))
                            .overlay {
                                if focused {
                                    RoundedRectangle(cornerRadius: 4).strokeBorder(.primary, lineWidth: 2)
                                }
                                if width >= 34 {
                                    Text("#\(job.id)").font(.caption.bold())
                                        .foregroundStyle(.primary)
                                }
                            }
                            .frame(width: width, height: 34)
                    }
                    .buttonStyle(.plain)
                    .accessibilityLabel("\(name), #\(job.id), \(start.digits()) s – \(end.digits()) s")
                    .accessibilityAddTraits(focused ? .isSelected : [])
                    .help("#\(job.id)   \(start.digits()) s – \(end.digits()) s")
                    .offset(x: start * scale)
                }
            }
        }
        .frame(height: 34)
    }
}
