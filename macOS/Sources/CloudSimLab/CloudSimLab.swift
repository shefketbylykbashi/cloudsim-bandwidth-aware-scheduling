import SwiftUI

@main
struct CloudSimLab: App {
    @AppStorage("language") private var language = Language.english

    var body: some Scene {
        Window("CloudSim Lab", id: "simulation") {
            Dashboard(language: $language)
                .environment(\.language, language)
                .frame(minWidth: 1020, maxWidth: .infinity, minHeight: 695, maxHeight: .infinity)
        }
        .defaultSize(width: 1210, height: 814)
        .windowToolbarStyle(.unified)
    }
}
