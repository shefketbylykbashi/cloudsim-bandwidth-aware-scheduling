import Foundation

struct CSV {
    let rows: [[String]]

    init(_ data: Data, header: String) throws {
        let lines = String(decoding: data, as: UTF8.self).split(whereSeparator: \.isNewline)
        guard let first = lines.first, first == header else { throw SimulationError.invalidResults }
        let width = header.split(separator: ",").count
        rows = try lines.dropFirst().map { line in
            let fields = line.split(separator: ",", omittingEmptySubsequences: false)
            guard fields.count == width else { throw SimulationError.invalidResults }
            return fields.map(String.init)
        }
    }
}

extension Array where Element == String {
    func int(_ column: Int) throws -> Int {
        guard let n = Int(self[column]), n >= 0 else { throw SimulationError.invalidResults }
        return n
    }

    func value(_ column: Int) throws -> Double {
        guard let n = Double(self[column]), n.isFinite, n >= 0 else { throw SimulationError.invalidResults }
        return n
    }
}
