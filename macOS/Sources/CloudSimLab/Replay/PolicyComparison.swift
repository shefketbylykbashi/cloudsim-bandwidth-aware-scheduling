import LabModel
import SwiftUI

struct PolicyComparison: View {
    @Environment(\.language) private var t
    let samples: [Sample]
    let focus: Int
    let time: Double
    @Binding var policy: Policy

    var body: some View {
        VStack(spacing: 4) {
            HStack(spacing: 8) {
                Text(t("Policy", "Politika")).frame(width: 147, alignment: .leading)
                Text(t("State of #\(focus)", "Gjendja e #\(focus)")).frame(width: 143, alignment: .leading)
                cell(t("Link wait", "Pritja për lidhje"))
                cell(t("CPU wait", "Pritja për CPU"))
                cell(t("Total #\(focus)", "Koha e #\(focus)"))
                cell(t("Mean, all jobs", "Mesatarja"))
            }
            .font(.callout).foregroundStyle(.secondary).padding(.horizontal, 10)
            ForEach(samples) { sample in
                if let job = sample.tasks.first(where: { $0.id == focus }) {
                    row(sample, job)
                }
            }
        }
        .monospacedDigit()
    }

    private func row(_ sample: Sample, _ job: Cloudlet) -> some View {
        let selected = sample.policy == policy
        return Button {
            policy = sample.policy
        } label: {
            HStack(spacing: 8) {
                HStack(spacing: 6) {
                    Image(systemName: selected ? "checkmark.circle.fill" : "circle")
                        .foregroundStyle(sample.policy.color)
                    Text(t.policy(sample.policy))
                }
                .frame(width: 147, alignment: .leading)
                Text(t.phase(job.phase(at: time))).frame(width: 143, alignment: .leading)
                cell("\(job.wait.digits()) s")
                cell("\(job.cpuWait.digits()) s")
                cell("\(job.completion.digits()) s")
                cell("\(sample.completion.digits()) s")
            }
            .fontWeight(selected ? .semibold : .regular)
            .padding(.horizontal, 10).padding(.vertical, 8)
            .background(sample.policy.color.opacity(selected ? 0.14 : 0), in: .rect(cornerRadius: 9))
            .contentShape(.rect)
        }
        .buttonStyle(.plain)
        .accessibilityAddTraits(selected ? .isSelected : [])
    }

    private func cell(_ text: String) -> some View {
        Text(text).frame(maxWidth: .infinity, alignment: .trailing)
    }
}
