// Finder supplies the icons and labels. Allow for a visible tab and status bar.
// Run at the repository root with "swift release/dmg/Artwork.swift".
import AppKit

let canvas = NSSize(width: 768, height: 608)
let home = URL(fileURLWithPath: FileManager.default.currentDirectoryPath)
let output = home.appendingPathComponent(".build/engraving")
try FileManager.default.createDirectory(at: output, withIntermediateDirectories: true)
let sea = NSImage(contentsOf: home.appendingPathComponent("release/dmg/haven.png"))!
let leaves = NSImage(contentsOf: home.appendingPathComponent("Assets/corner.png"))!
let device = NSImage(contentsOf: home.appendingPathComponent("Assets/ornament.png"))!
let gilt = NSColor(srgbRed: 0.89, green: 0.732, blue: 0.446, alpha: 1)
let pale = NSColor(srgbRed: 0.994, green: 0.923, blue: 0.733, alpha: 1)
let milk = NSColor(srgbRed: 1, green: 0.951, blue: 0.829, alpha: 1)

func setType(_ line: String, size: CGFloat, baseline: CGFloat, spacing: CGFloat,
             font: String, ink: NSColor, capital: Bool = false) {
    func face(_ n: CGFloat) -> NSFont {
        guard let f = NSFont(name: font, size: n) else { fatalError("Missing " + font) }
        return f
    }
    let run = NSMutableAttributedString(string: line, attributes: [
        .font: face(size), .foregroundColor: ink, .kern: spacing, .ligature: 1
    ])
    if capital {
        run.addAttribute(.font, value: face(size * 1.21), range: NSRange(location: 0, length: 1))
        run.addAttribute(.kern, value: spacing - 2, range: NSRange(location: 0, length: 1))
    }
    let text = CTLineCreateWithAttributedString(run)
    let width = CTLineGetTypographicBounds(text, nil, nil, nil) - spacing
    let c = NSGraphicsContext.current!.cgContext
    c.saveGState()
    c.setShadow(offset: CGSize(width: 0, height: -1.4), blur: 3.5,
                color: NSColor.black.withAlphaComponent(0.74).cgColor)
    c.textMatrix = .identity
    c.textPosition = CGPoint(x: (768 - width) / 2, y: 512 - baseline)
    CTLineDraw(text, c)
    c.restoreGState()
}

func star(_ c: CGContext, _ x: CGFloat, _ y: CGFloat, size: CGFloat, color: NSColor) {
    c.saveGState()
    c.translateBy(x: x, y: y)
    c.setFillColor(color.cgColor)
    for i in 0..<16 {
        let a = CGFloat(i) * .pi / 8
        let r: CGFloat = i % 4 == 0 ? size : (i % 2 == 0 ? size * 0.55 : size * 0.22)
        let p = CGPoint(x: r * cos(a), y: r * sin(a))
        if i == 0 { c.move(to: p) } else { c.addLine(to: p) }
    }
    c.closePath()
    c.fillPath()
    c.restoreGState()
}

func leaf(_ c: CGContext, _ x: CGFloat, _ y: CGFloat, _ w: CGFloat, _ h: CGFloat) {
    c.move(to: CGPoint(x: x, y: y))
    c.addCurve(to: CGPoint(x: x+w, y: y+h),
               control1: CGPoint(x: x+0.52*w, y: y+0.02*h),
               control2: CGPoint(x: x+0.68*w, y: y+0.89*h))
    c.addCurve(to: CGPoint(x: x, y: y),
               control1: CGPoint(x: x+0.66*w, y: y+1.06*h),
               control2: CGPoint(x: x+0.32*w, y: y+0.98*h))
    c.fillPath()
}

func cartouche(_ c: CGContext, at x: CGFloat) {
    c.saveGState()
    c.translateBy(x: x, y: 512 - 294)
    let plate = CGMutablePath()
    plate.move(to: CGPoint(x: -83, y: 0))
    for side: CGFloat in [-1, 1] {
        plate.addQuadCurve(to: CGPoint(x: side*56, y: side*13),
                           control: CGPoint(x: side*63, y: side*3))
        plate.addCurve(to: CGPoint(x: -side*56, y: side*13),
                       control1: CGPoint(x: side*30, y: side*16),
                       control2: CGPoint(x: -side*30, y: side*16))
        plate.addQuadCurve(to: CGPoint(x: -side*83, y: 0),
                           control: CGPoint(x: -side*63, y: side*3))
    }
    plate.closeSubpath()
    c.saveGState()
    c.addPath(plate)
    c.clip()
    let shades = [gilt.cgColor, pale.cgColor, gilt.cgColor] as CFArray
    let gold = CGGradient(colorsSpace: CGColorSpace(name: CGColorSpace.sRGB),
                          colors: shades, locations: [0, 0.54, 1])!
    c.drawLinearGradient(gold, start: CGPoint(x: 0, y: -16), end: CGPoint(x: 0, y: 16), options: [])
    c.restoreGState()
    c.setStrokeColor(gilt.cgColor)
    c.setLineWidth(0.75)
    c.scaleBy(x: 1.09, y: 1.19)
    c.addPath(plate)
    c.strokePath()
    for side: CGFloat in [-1, 1] {
        star(c, side*83, 0, size: 5, color: pale)
    }
    c.restoreGState()
}

func direction(_ c: CGContext) {
    c.saveGState()
    c.translateBy(x: 384, y: 512 - 219)
    c.setFillColor(gilt.cgColor)
    c.setStrokeColor(gilt.cgColor)
    c.setLineCap(.round)
    c.setLineWidth(1.45)
    c.move(to: CGPoint(x: -76, y: 0))
    c.addLine(to: CGPoint(x: 76, y: 0))
    c.strokePath()
    for half: CGFloat in [-1, 1] {
        c.saveGState()
        c.scaleBy(x: 1, y: half)
        c.move(to: CGPoint(x: 83, y: 0))
        c.addQuadCurve(to: CGPoint(x: 51, y: 15), control: CGPoint(x: 66, y: 4))
        c.addQuadCurve(to: CGPoint(x: 68, y: 0), control: CGPoint(x: 55, y: 4))
        c.fillPath()
        c.setLineWidth(0.85)
        c.move(to: CGPoint(x: 64, y: 0))
        c.addQuadCurve(to: CGPoint(x: 33, y: 9), control: CGPoint(x: 36, y: 2))
        c.strokePath()
        leaf(c, -51, 0, -29, 12)
        leaf(c, -35, 0, -22, 9)
        leaf(c, -21, 0, -17, 6)
        leaf(c, 18, 0, 22, 9)
        c.restoreGState()
    }
    star(c, 0, 0, size: 11, color: pale)
    star(c, -85, 0, size: 3.5, color: gilt)
    c.restoreGState()
}

for scale in [1, 2] {
    let rep = NSBitmapImageRep(bitmapDataPlanes: nil, pixelsWide: 768*scale,
                               pixelsHigh: 608*scale, bitsPerSample: 8, samplesPerPixel: 4,
                               hasAlpha: true, isPlanar: false, colorSpaceName: .deviceRGB,
                               bytesPerRow: 0, bitsPerPixel: 0)!
    rep.size = canvas
    NSGraphicsContext.saveGraphicsState()
    let g = NSGraphicsContext(bitmapImageRep: rep)!
    NSGraphicsContext.current = g
    g.imageInterpolation = .high
    let c = g.cgContext
    // Keep the entire ship above Finder's optional chrome. Extend the water on
    // systems with a smaller title bar, where more of the picture is visible.
    c.translateBy(x: 0, y: 96)
    let full = NSRect(x: 0, y: 0, width: 768, height: 512)
    sea.draw(in: NSRect(x: 0, y: -96, width: 768, height: 96),
             from: NSRect(x: 0, y: 0, width: sea.size.width, height: sea.size.height * 0.05),
             operation: .copy, fraction: 1)
    let deep = NSColor(srgbRed: 0.0, green: 0.104, blue: 0.098, alpha: 1.0)
    let waters = [deep.withAlphaComponent(0.3).cgColor, deep.cgColor] as CFArray
    let shade = CGGradient(colorsSpace: CGColorSpace(name: CGColorSpace.sRGB),
                           colors: waters, locations: [0, 1])!
    c.drawLinearGradient(shade, start: .zero, end: CGPoint(x: 0, y: -96), options: [])
    sea.draw(in: full, from: .zero, operation: .copy, fraction: 1)
    for inset: CGFloat in [10, 13] {
        c.setStrokeColor(gilt.withAlphaComponent(inset == 10 ? 0.8 : 0.5).cgColor)
        c.setLineWidth(inset == 10 ? 1.0 : 0.5)
        c.stroke(full.insetBy(dx: inset, dy: inset))
    }
    for side: CGFloat in [-1,1] {
        c.saveGState()
        c.translateBy(x: side < 0 ? 13 : 755, y: 499)
        c.scaleBy(x: -side, y: 1)
        leaves.draw(in: NSRect(x: -8,y: -132,width: 140,height: 140),from: .zero,
                    operation: .sourceOver, fraction: 0.94)
        c.restoreGState()
        star(c, side < 0 ? 12 : 756, 12, size: 7, color: gilt)
        c.setStrokeColor(gilt.withAlphaComponent(0.85).cgColor)
        c.setLineWidth(0.7)
        c.move(to: CGPoint(x: 384+side*126, y: 389))
        c.addLine(to: CGPoint(x: 384+side*174, y: 389))
        c.strokePath()
        star(c, 384+side*123, 389, size: 4, color: gilt)
    }
    device.draw(in: NSRect(x: 260,y: 454,width: 248,height: 34.34),from: .zero,
                operation: .sourceOver,fraction: 1)
    setType("WESTLANDS", size: 45, baseline: 96, spacing: 5.9,
            font: "HoeflerText-Regular", ink: pale, capital: true)
    setType("THE HARBOUR LIGHTS", size: 12.5, baseline: 127, spacing: 3.4,
            font: "Baskerville-SemiBold", ink: gilt)
    direction(c)
    cartouche(c, at: 214)
    cartouche(c, at: 554)
    setType("Drag Westlands to Applications", size: 22, baseline: 350, spacing: 0.4,
            font: "Baskerville-Italic", ink: milk)
    NSGraphicsContext.restoreGraphicsState()
    let url = output.appendingPathComponent(scale == 1 ? "Landing.png" : "Landing@2x.png")
    try rep.representation(using: .png, properties: [:])!.write(to: url)
}
