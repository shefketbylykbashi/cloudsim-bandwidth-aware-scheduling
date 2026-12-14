import SwiftUI
import LabModel

struct CloudletTable: View {
    @Environment(\.language) private var t
    let sample: Sample
    let samples: [Sample]
    let replay: (Int) -> Void
    @State private var filter = "all"
    @State private var sort = [KeyPathComparator(\Cloudlet.finish)]
    @State private var selection: Cloudlet.ID?
    @State private var inspected: Cloudlet?

    var body: some View {
        VStack(spacing: 12) {
            HStack(spacing: 11) {
                Text(t("Cloudlets", "Punët")).font(.title3.bold())
                Text(t.policy(sample.policy)).foregroundStyle(.secondary)
                Spacer()
                Picker(t("Filter", "Filtro"), selection: $filter) {
                    Text(t("All", "Të gjitha")).tag("all")
                    Text(t("Link A", "Rruga A")).tag("A")
                    Text(t("Link B", "Rruga B")).tag("B")
                    Text(t("Priority", "Përparësi")).tag("priority")
                }
                .pickerStyle(.segmented).labelsHidden().fixedSize()
                Button(t("Inspect", "Detajet"), systemImage: "info.circle") {
                    inspect(selection)
                }.disabled(selection == nil)
            }
            GeometryReader { bounds in
                Table(rows, selection: $selection, sortOrder: $sort) {
                    TableColumn("ID", value: \.id) { item in
                        HStack(spacing: 5) {
                            Text("#\(item.id)")
                            if item.priority {
                                Image(systemName: "arrow.up.circle.fill")
                                    .foregroundStyle(.teal)
                                    .accessibilityLabel(t("Aging priority", "Me përparësi"))
                            }
                        }
                    }.width(min: 44, ideal: 55)
                    TableColumn(t("Input", "Skedari"), value: \.bytes) { Text($0.fileSize) }.width(min: 60, ideal: 76)
                    TableColumn("MI", value: \.instructions) { Text($0.instructions, format: .number) }.width(min: 42, ideal: 54)
                    TableColumn(t("Link", "Rruga"), value: \.link).width(min: 42, ideal: 54)
                    TableColumn(t("Link wait", "Pritja"), value: \.wait) { Text("\($0.wait.digits()) s") }.width(min: 68, ideal: 90)
                    TableColumn(t("Transfer", "Transferimi"), value: \.transfer) { Text("\($0.transfer.digits()) s") }.width(min: 69, ideal: 92)
                    TableColumn("CPU", value: \.cpu) { Text("\($0.cpu.digits()) s") }.width(min: 62, ideal: 77)
                    TableColumn(t("Total", "Gjithsej"), value: \.completion) { Text("\($0.completion.digits()) s").bold() }.width(min: 70, ideal: 87)
                    TableColumn(t("Finish", "Fundi"), value: \.finish) { Text("\($0.finish.digits()) s") }.width(min: 66, ideal: 86)
                }
                .monospacedDigit()
                .alternatingRowBackgrounds(.enabled)
                .contextMenu(forSelectionType: Int.self) { ids in
                    if let id = ids.first {
                        Button(t("Replay cloudlet", "Riluaj punën")) { replay(id) }
                        Button(t("Inspect cloudlet", "Detajet e punës")) { inspect(id) }
                    }
                } primaryAction: { ids in inspect(ids.first) }
                .overlay {
                    if rows.isEmpty {
                        Text(t("No matching cloudlets", "Nuk ka punë për këtë filtër")).foregroundStyle(.secondary)
                    }
                }
                .frame(width: bounds.size.width, height: bounds.size.height)
            }
            .onChange(of: filter) { selection = nil }
            .sheet(item: $inspected) { job in
                CloudletDetail(job: job, policy: sample.policy, samples: samples, replay: replay)
            }
        }
    }

    private var rows: [Cloudlet] {
        sample.tasks.filter { job in
            switch filter {
            case "all": true
            case "priority": job.priority
            default: job.link == filter
            }
        }.sorted(using: sort)
    }

    private func inspect(_ id: Int?) {
        inspected = sample.tasks.first { $0.id == id }
    }
}
