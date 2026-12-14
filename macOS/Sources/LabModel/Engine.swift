import Foundation

public struct Engine: Sendable {
    private let java: URL
    private let classpath: String

    public init(directory: URL) {
        java = directory.appending(path: "runtime/bin/java")
        classpath = ["lab.jar", "cloudsim.jar"].map { directory.appending(path: $0).path }.joined(separator: ":")
    }

    public static var current: Engine {
        if Bundle.main.bundleURL.pathExtension == "app", let url = Bundle.main.resourceURL {
            return Engine(directory: url.appending(path: "Engine"))
        }
        let package = URL(filePath: #filePath).deletingLastPathComponent().deletingLastPathComponent().deletingLastPathComponent()
        return Engine(directory: package.appending(path: ".build/Engine"))
    }

    @concurrent
    public func run(threshold: Double) async throws -> Experiment {
        guard threshold.isFinite, threshold > 0 else { throw SimulationError.invalidThreshold }
        let files = FileManager.default
        guard files.isExecutableFile(atPath: java.path) else { throw SimulationError.missingRuntime }
        let output = files.temporaryDirectory.appending(path: "CloudSim-\(UUID().uuidString)")
        try files.createDirectory(at: output, withIntermediateDirectories: false)
        defer { try? files.removeItem(at: output) }
        let process = Process()
        process.executableURL = java
        process.currentDirectoryURL = output
        process.arguments = ["-cp", classpath, "lab12.NetworkExample4", output.path, String(threshold)]
        process.environment = ["LANG": "en_US.UTF-8", "PATH": "/usr/bin:/bin"]
        let pipe = Pipe()
        process.standardOutput = pipe
        process.standardError = pipe
        try process.run()
        let log = try pipe.fileHandleForReading.readToEnd() ?? Data()
        process.waitUntilExit()
        guard process.terminationStatus == 0 else {
            throw SimulationError.failed(String(decoding: log.prefix(800), as: UTF8.self))
        }
        let result = try Experiment(summary: Data(contentsOf: output.appending(path: "summary.csv")),
                                    tasks: Data(contentsOf: output.appending(path: "tasks.csv")))
        guard result.threshold == threshold else { throw SimulationError.invalidResults }
        return result
    }
}
