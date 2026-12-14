import SwiftUI
import LabModel

struct ReplayControls: View {
    @Environment(\.language) private var t
    let replay: Replay
    @Binding var time: Double
    @Binding var playing: Bool
    @Binding var speed: Double

    var body: some View {
        HStack(spacing: 14) {
            Button(t("Previous event", "Ngjarja e mëparshme"), systemImage: "backward.end.fill") {
                playing = false
                time = replay.previous(before: time)
            }
            .disabled(time <= 0)
            .help(t("Previous event", "Ngjarja e mëparshme"))
            Button(playing ? t("Pause", "Ndalo") : t("Play", "Luaj"),
                   systemImage: playing ? "pause.fill" : "play.fill") {
                if time >= replay.sample.makespan { time = 0 }
                playing.toggle()
            }
            .buttonStyle(.borderedProminent)
            .keyboardShortcut(.space, modifiers: [])
            .help(t("Play or pause (Space)", "Luaj ose ndalo (Space)"))
            Button(t("Next event", "Ngjarja tjetër"), systemImage: "forward.end.fill") {
                playing = false
                time = replay.next(after: time)
            }
            .disabled(time >= replay.sample.makespan)
            .help(t("Next event", "Ngjarja tjetër"))
            Slider(value: $time, in: 0...replay.sample.makespan) {
                Text(t("Simulation time", "Koha e simulimit"))
            } onEditingChanged: { editing in
                if editing { playing = false }
            }
            .labelsHidden()
            .accessibilityValue("\(time.digits()) s")
            Text("\(time.digits()) / \(replay.sample.makespan.digits()) s")
                .monospacedDigit().frame(width: 139, alignment: .trailing)
            Picker(t("Speed", "Shpejtësia"), selection: $speed) {
                ForEach([0.1, 0.25, 0.5, 1, 2, 4], id: \.self) { rate in
                    Text("\(rate.formatted())×").tag(rate)
                }
            }
            .labelsHidden().frame(width: 80)
        }
        .labelStyle(.iconOnly)
    }
}
