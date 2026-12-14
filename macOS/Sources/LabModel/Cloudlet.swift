public struct Cloudlet: Identifiable, Sendable, Equatable {
    public let id: Int
    public let arrival: Double
    public let bytes: Int
    public let instructions: Int
    public let link: String
    public let rate: Int
    public let latency: Double
    public let start: Double
    public let wait: Double
    public let transmission: Double
    public let received: Double
    public let transfer: Double
    public let cpuStart: Double
    public let cpuWait: Double
    public let cpu: Double
    public let finish: Double
    public let completion: Double
    public let predicted: Double
    public let priority: Bool
}
