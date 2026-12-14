public struct ThresholdRow: Identifiable, Sendable {
    public let seconds: Double?
    public let sample: Sample
    public var id: Double? { seconds }
    public var jobWait: Double? { sample.tasks.first { $0.id == 0 }?.wait }
}
