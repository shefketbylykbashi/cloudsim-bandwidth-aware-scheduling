// swift-tools-version: 6.2
import PackageDescription

let package = Package(
    name: "CloudSimLab",
    platforms: [.macOS(.v15)],
    targets: [
        .target(name: "LabModel"),
        .executableTarget(name: "CloudSimLab", dependencies: ["LabModel"]),
        .testTarget(name: "LabModelTests", dependencies: ["LabModel"])
    ]
)
