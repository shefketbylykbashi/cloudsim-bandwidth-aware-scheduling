public enum Policy: String, CaseIterable, Identifiable, Sendable {
    case roundRobin = "ROUND_ROBIN"
    case bandwidth = "BANDWIDTH"
    case aging = "AGING"
    public var id: Self { self }
}
