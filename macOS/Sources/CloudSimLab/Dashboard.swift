import SwiftUI
import LabModel

struct Dashboard: View {
    @Binding var language: Language
    @State private var model = Session()
    @State private var export: CSVFile?
    @State private var name = ""
    @State private var exporting = false
    @State private var errorShown = false

    var body: some View {
        @Bindable var session = model
        HStack(spacing: 0) {
            Sidebar(model: model)
                .frame(width: 234)
                .background(.regularMaterial)
            Divider()
            Group {
                if let sample = model.selected {
                    switch model.view {
                    case .replay:
                        ReplayView(model: model, replay: Replay(sample: sample))
                            .id(model.scenario)
                    case .aging:
                        AgingView(model: model)
                    case .results:
                        ResultsView(model: model, sample: sample)
                    }
                } else if model.running {
                    ProgressView(language("Running CloudSim…", "Simulimi po ekzekutohet…"))
                } else {
                    ContentUnavailableView(language("No results", "Nuk ka rezultate"),
                                           systemImage: "chart.xyaxis.line")
                }
            }
            .frame(maxWidth: .infinity, maxHeight: .infinity)
            .navigationTitle("CloudSim Lab")
            .toolbar {
                ToolbarItem(placement: .principal) {
                    Picker(language("View", "Pamja"), selection: $session.view) {
                        Text(language("Results", "Rezultatet")).tag(LabView.results)
                        Text(language("Replay", "Riluaj")).tag(LabView.replay)
                        Text(language("Aging", "Pragjet")).tag(LabView.aging)
                    }
                    .pickerStyle(.segmented)
                    .labelsHidden()
                    .disabled(model.experiment == nil)
                }
                ToolbarItem {
                    Menu {
                        Picker(language("Language", "Gjuha"), selection: $language) {
                            ForEach(Language.allCases) { value in Text(value.rawValue).tag(value) }
                        }
                        .pickerStyle(.inline)
                    } label: { Label(language("Language", "Gjuha"), systemImage: "globe") }
                }
                ToolbarItem {
                    Menu {
                        Button(language("Aging comparison CSV", "Krahasimi i pragjeve CSV")) {
                            name = "aging"
                            export = CSVFile(model.study.csv)
                            exporting = true
                        }
                        .disabled(!model.study.missing.isEmpty)
                        Button(language("Summary CSV", "Përmbledhja CSV")) { save(summary: true) }
                        Button(language("All cloudlets CSV", "Të gjitha punët CSV")) { save(summary: false) }
                    } label: { Label(language("Export", "Eksporto"), systemImage: "square.and.arrow.up") }
                    .disabled(model.experiment == nil || model.running)
                }
                ToolbarItem(placement: .primaryAction) {
                    Button(action: model.start) {
                        Label(language("Run simulation", "Nis simulimin"), systemImage: "play.fill")
                    }
                    .keyboardShortcut("r", modifiers: .command)
                    .labelStyle(.titleAndIcon)
                    .buttonStyle(.borderedProminent)
                    .disabled(model.running)
                }
            }
        }
        .task { if model.experiment == nil { model.start() } }
        .fileExporter(isPresented: $exporting, document: export, contentType: .commaSeparatedText,
                      defaultFilename: name) { result in
            if case .failure(let error) = result { model.failure = error.localizedDescription }
        }
        .onChange(of: model.failure) { _, value in errorShown = value != nil }
        .alert(language("CloudSim Lab error", "Gabim në CloudSim Lab"), isPresented: $errorShown) {
            Button("OK") { model.failure = nil }
        } message: { Text(model.failure ?? "") }
    }

    private func save(summary: Bool) {
        guard let data = model.experiment else { return }
        name = summary ? "summary" : "tasks"
        export = CSVFile(summary ? data.summaryCSV : data.tasksCSV)
        exporting = true
    }
}
