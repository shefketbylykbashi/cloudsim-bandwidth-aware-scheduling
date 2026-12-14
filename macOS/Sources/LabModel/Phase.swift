public enum Phase: CaseIterable, Sendable {
    case pending, queued, transmitting, propagating, waitingForCPU, executing, finished
}

extension Cloudlet {
    public var released: Double {
        ((start + transmission) * 1_000_000).rounded() / 1_000_000
    }

    public func phase(at time: Double) -> Phase {
        if time < arrival { return .pending }
        if time < start { return .queued }
        if time < released { return .transmitting }
        if time < received { return .propagating }
        if time < cpuStart { return .waitingForCPU }
        if time < finish { return .executing }
        return .finished
    }
}
