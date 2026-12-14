import Foundation

public enum SimulationError: LocalizedError {
    case invalidResults, missingRuntime, invalidThreshold
    case failed(String)

    public var errorDescription: String? {
        switch self {
        case .invalidResults: "The simulation returned incomplete or inconsistent CSV data."
        case .missingRuntime: "The Java runtime or simulator is missing. Rebuild the app with macOS/build-app.sh."
        case .invalidThreshold: "Enter a positive aging threshold."
        case .failed(let reason): "CloudSim stopped. \(reason)"
        }
    }
}
