import SwiftUI
import LabModel

enum Language: String, CaseIterable, Identifiable {
    case english = "English"
    case shqip = "Shqip"
    var id: Self { self }

    func callAsFunction(_ en: String, _ sq: String) -> String {
        self == .english ? en : sq
    }

    func scenario(_ value: Scenario) -> String {
        switch value {
        case .small: self("Small files", "Skedarë të vegjël")
        case .large: self("Large files", "Skedarë të mëdhenj")
        case .mixed: self("Mixed files", "Skedarë të përzier")
        case .stream: self("Continuous stream", "Fluks i vazhdueshëm")
        }
    }

    func policy(_ value: Policy) -> String {
        switch value {
        case .roundRobin: "Round-robin"
        case .bandwidth: self("Bandwidth-aware", "Sipas brezit")
        case .aging: self("With aging", "Me përparësi")
        }
    }
}

extension EnvironmentValues {
    @Entry var language = Language.english
}

extension Policy {
    var color: Color {
        switch self {
        case .roundRobin: .orange
        case .bandwidth: .indigo
        case .aging: .teal
        }
    }
}

extension Double {
    func digits(_ places: Int = 3) -> String {
        formatted(.number.precision(.fractionLength(places)))
    }
}

extension Cloudlet {
    var fileSize: String {
        bytes < 1_000_000 ? "\(bytes / 1000) kB" : "\(bytes / 1_000_000) MB"
    }
}
