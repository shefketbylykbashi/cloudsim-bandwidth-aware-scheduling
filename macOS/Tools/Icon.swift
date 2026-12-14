import SwiftUI
import ImageIO
import UniformTypeIdentifiers

struct LabIcon: View {
    var body: some View {
        ZStack {
            RoundedRectangle(cornerRadius: 185, style: .continuous)
                .fill(LinearGradient(colors: [Color(red: 0.1, green: 0.78, blue: 0.96),
                                               Color(red: 0.09, green: 0.35, blue: 0.90),
                                               Color(red: 0.17, green: 0.12, blue: 0.57)],
                                     startPoint: .topLeading, endPoint: .bottomTrailing))
                .frame(width: 824, height: 824)
                .shadow(color: .black.opacity(0.2), radius: 14, y: 16)
            Image(systemName: "cloud.fill")
                .font(.system(size: 476, weight: .medium))
                .foregroundStyle(.white)
                .shadow(color: .indigo.opacity(0.5), radius: 14, y: 18)
            HStack(alignment: .bottom, spacing: 30) {
                ForEach([78, 147, 226], id: \.self) { height in
                    Capsule().fill(.blue.gradient).frame(width: 59, height: CGFloat(height))
                }
            }.offset(y: 25)
        }.frame(width: 1024, height: 1024)
    }
}

@main
struct IconWriter {
    @MainActor static func main() throws {
        let renderer = ImageRenderer(content: LabIcon())
        for size in [16, 32, 128, 256, 512] {
            for scale in [1, 2] {
                renderer.scale = CGFloat(size * scale) / 1024
                let file = "icon_\(size)x\(size)\(scale == 2 ? "@2x" : "").png"
                let url = URL(filePath: ".build/AppIcon.iconset").appending(path: file)
                guard let pixels = renderer.cgImage,
                      let output = CGImageDestinationCreateWithURL(url as CFURL, UTType.png.identifier as CFString, 1, nil)
                else { throw CocoaError(.fileWriteUnknown) }
                CGImageDestinationAddImage(output, pixels, nil)
                guard CGImageDestinationFinalize(output) else { throw CocoaError(.fileWriteUnknown) }
            }
        }
    }
}
