public struct Sample: Sendable, Identifiable {
    public let policy: Policy
    public var id: Policy { policy }
    public let completion: Double
    public let transfer: Double
    public let makespan: Double
    public let maxWait: Double
    public let priorityCount: Int
    public let tasks: [Cloudlet]

    public func completed(at seconds: Double) -> Int {
        tasks.prefix { $0.finish <= seconds }.count
    }
}
