public enum Scenario: String, CaseIterable, Identifiable, Sendable {
    case small, large, mixed, stream
    public var id: Self { self }
}
