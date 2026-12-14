import SwiftUI
import LabModel

struct Sidebar: View {
    @Environment(\.language) private var t
    @Bindable var model: Session

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            HStack(spacing: 11) {
                Image(systemName: "cloud.fill")
                    .font(.system(size: 27, weight: .medium))
                    .foregroundStyle(.blue.gradient)
                    .accessibilityHidden(true)
                VStack(alignment: .leading, spacing: 3) {
                    Text("NetworkExample4").font(.headline)
                    Text(t("Group 12  ·  Lab 2", "Grupi 12  ·  Laboratori 2"))
                        .font(.subheadline).foregroundStyle(.secondary)
                }
            }
            .padding(.horizontal, 21).padding(.vertical, 19)

            GeometryReader { bounds in
                List(selection: $model.scenario) {
                    Section(t("Workloads", "Ngarkesat")) {
                        ForEach(Scenario.allCases) { scenario in
                            Label(t.scenario(scenario), systemImage: icon(scenario))
                                .padding(.vertical, 4).tag(scenario)
                        }
                    }
                }
                .listStyle(.sidebar)
                .scrollContentBackground(.hidden)
                .frame(width: bounds.size.width, height: bounds.size.height)
            }
            .frame(minHeight: 190, maxHeight: .infinity)

            VStack(alignment: .leading, spacing: 13) {
                Text(t("Network", "Rrjeti")).font(.headline)
                Label("1 VM  ·  1,000 MIPS", systemImage: "cpu")
                Label("A     20 Mb/s  ·  10 ms", systemImage: "network")
                Label("B   100 Mb/s  ·  90 ms", systemImage: "network")
                Divider().padding(.vertical, 5)
                HStack {
                    Text(t("Aging threshold", "Pragu i pritjes")).font(.headline)
                    Spacer()
                    Button(t("Reset", "Rikthe"), systemImage: "arrow.counterclockwise") {
                        model.threshold = 2
                    }
                    .labelStyle(.iconOnly).buttonStyle(.borderless)
                    .disabled(model.threshold == 2 || model.running)
                    .help(t("Reset to 2 seconds", "Rikthe në 2 sekonda"))
                }
                Stepper(value: $model.threshold, in: 0.25...30, step: 0.25) {
                    Text("\(model.threshold.digits(2)) s")
                        .font(.title2.weight(.semibold)).monospacedDigit()
                }
                .disabled(model.running)
                Text(t("After this wait, the oldest cloudlet gets the next free link.",
                       "Pas kësaj pritjeje, puna më e vjetër merr lidhjen e radhës."))
                    .font(.callout).foregroundStyle(.secondary)
                    .fixedSize(horizontal: false, vertical: true)
                Divider().padding(.vertical, 3)
                Label("CloudSim 7.0.1  ·  Java 21", systemImage: "terminal")
                    .font(.caption).foregroundStyle(.secondary)
            }
            .padding(21)
        }
    }

    private func icon(_ value: Scenario) -> String {
        switch value {
        case .small: "doc"
        case .large: "doc.on.doc"
        case .mixed: "square.grid.2x2"
        case .stream: "waveform.path.ecg"
        }
    }
}
