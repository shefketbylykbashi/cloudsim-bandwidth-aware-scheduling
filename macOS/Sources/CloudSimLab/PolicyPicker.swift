import SwiftUI
import LabModel

struct PolicyPicker: View {
    @Environment(\.language) private var t
    let samples: [Sample]
    @Binding var selection: Policy

    var body: some View {
        VStack(alignment: .leading, spacing: 8) {
            Text(t("Mean completion", "Përfundimi mesatar")).font(.headline)
            ForEach(samples) { sample in
                let chosen = sample.policy == selection
                Button {
                    selection = sample.policy
                } label: {
                    HStack(spacing: 8) {
                        Image(systemName: chosen ? "checkmark.circle.fill" : "circle")
                            .font(.body.weight(.semibold))
                            .foregroundStyle(sample.policy.color)
                        Text(t.policy(sample.policy)).fontWeight(chosen ? .semibold : .regular)
                        Spacer(minLength: 3)
                        Text("\(sample.completion.digits()) s").monospacedDigit()
                    }
                    .padding(.horizontal, 10)
                    .frame(height: 36)
                    .background(sample.policy.color.opacity(chosen ? 0.14 : 0), in: .rect(cornerRadius: 9))
                    .contentShape(.rect)
                }
                .buttonStyle(.plain)
                .accessibilityAddTraits(chosen ? .isSelected : [])
                .help(t("Show cloudlets for this policy", "Shfaq punët për këtë politikë"))
            }
            Spacer(minLength: 0)
            Text(comparison)
                .font(.callout.weight(.medium))
                .foregroundStyle(.secondary)
                .fixedSize(horizontal: false, vertical: true)
                .frame(minHeight: 34, alignment: .leading)
        }
    }

    private var comparison: String {
        guard selection != .roundRobin,
              let value = samples.first(where: { $0.policy == selection })?.completion,
              let base = samples.first(where: { $0.policy == .roundRobin })?.completion, base > 0 else {
            return t("Baseline for comparison", "Politika bazë për krahasim")
        }
        let delta = 100 * (value / base - 1)
        let amount = abs(delta).digits(2) + "%"
        if abs(delta) < 0.005 { return t("Same as round-robin", "Njësoj si round-robin") }
        return delta < 0 ? t("\(amount) lower than round-robin", "\(amount) më pak se round-robin")
                         : t("\(amount) higher than round-robin", "\(amount) më shumë se round-robin")
    }
}
