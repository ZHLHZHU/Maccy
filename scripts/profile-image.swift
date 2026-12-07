import AppKit
import ImageIO
import UniformTypeIdentifiers

// Seeded, repeatable image bytes. Each invocation copies one 1024-square image on the test runner.
let index = Int(CommandLine.arguments[1])!
var state = UInt32(index + 1)
let bytes = (0..<(1024 * 1024 * 4)).map { _ -> UInt8 in
  state = state &* 1664525 &+ 1013904223
  return UInt8(state >> 24)
}
let provider = CGDataProvider(data: Data(bytes) as CFData)!
let image = CGImage(width: 1024, height: 1024, bitsPerComponent: 8, bitsPerPixel: 32,
                    bytesPerRow: 4096, space: CGColorSpaceCreateDeviceRGB(),
                    bitmapInfo: CGBitmapInfo(rawValue: CGImageAlphaInfo.noneSkipLast.rawValue),
                    provider: provider, decode: nil, shouldInterpolate: false, intent: .defaultIntent)!
let png = NSMutableData()
let destination = CGImageDestinationCreateWithData(png, UTType.png.identifier as CFString, 1, nil)!
CGImageDestinationAddImage(destination, image, nil)
precondition(CGImageDestinationFinalize(destination))
let board = NSPasteboard.general
board.clearContents()
precondition(board.setData(png as Data, forType: .png))
