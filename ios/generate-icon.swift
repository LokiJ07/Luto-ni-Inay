import AppKit
import CoreGraphics
import ImageIO
import UniformTypeIdentifiers

// Reproduce the Android launcher icon (same 108-unit artwork).
let size = 1024
let cs = CGColorSpaceCreateDeviceRGB()
guard let ctx = CGContext(data: nil, width: size, height: size, bitsPerComponent: 8, bytesPerRow: size * 4, space: cs, bitmapInfo: CGImageAlphaInfo.noneSkipLast.rawValue) else { fatalError("Cannot create icon") }
ctx.scaleBy(x: CGFloat(size)/108, y: CGFloat(size)/108)
ctx.translateBy(x: 0, y: 108)
ctx.scaleBy(x: 1, y: -1)
func color(_ n: UInt32) -> CGColor {
    CGColor(red: CGFloat((n >> 16) & 255)/255, green: CGFloat((n >> 8) & 255)/255, blue: CGFloat(n & 255)/255, alpha: 1)
}
func fill(_ n: UInt32, _ draw: (CGMutablePath) -> Void) {
    let p = CGMutablePath(); draw(p); p.closeSubpath()
    ctx.setFillColor(color(n)); ctx.addPath(p); ctx.fillPath()
}
func pt(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x: x, y: y) }
ctx.setFillColor(color(0x244D3B))
ctx.fill(CGRect(x: 0, y: 0, width: 108, height: 108))
fill(0xF3D49A) { p in p.move(to: pt(19,48)); p.addQuadCurve(to: pt(89,48), control: pt(54,29)); p.addLine(to: pt(83,72)); p.addQuadCurve(to: pt(25,72), control: pt(54,94)) }
fill(0x98673E) { p in p.move(to: pt(22,48)); p.addQuadCurve(to: pt(86,48), control: pt(54,33)); p.addQuadCurve(to: pt(22,48), control: pt(54,63)) }
fill(0xD9AA62) { p in p.move(to: pt(30,48)); p.addQuadCurve(to: pt(78,48), control: pt(54,39)); p.addQuadCurve(to: pt(30,48), control: pt(54,57)) }
fill(0x62894E) { p in p.move(to: pt(42,48)); p.addQuadCurve(to: pt(65,41), control: pt(46,34)); p.addQuadCurve(to: pt(42,48), control: pt(60,54)) }
let steam = CGMutablePath()
steam.move(to: pt(43,30)); steam.addQuadCurve(to: pt(43,15), control: pt(35,23))
steam.move(to: pt(57,28)); steam.addQuadCurve(to: pt(57,11), control: pt(65,20))
steam.move(to: pt(71,32)); steam.addQuadCurve(to: pt(71,18), control: pt(78,25))
ctx.addPath(steam); ctx.setStrokeColor(color(0xFFF1D2)); ctx.setLineWidth(4); ctx.setLineCap(.round); ctx.strokePath()
guard let image = ctx.makeImage(), CommandLine.arguments.count == 2 else { fatalError("Expected output path") }
let url = URL(fileURLWithPath: CommandLine.arguments[1])
guard let destination = CGImageDestinationCreateWithURL(url as CFURL, UTType.png.identifier as CFString, 1, nil) else { fatalError("Cannot write PNG") }
CGImageDestinationAddImage(destination, image, nil)
guard CGImageDestinationFinalize(destination) else { fatalError("PNG encoding failed") }
