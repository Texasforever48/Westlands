// Run from the repository root with the game Swift sources except Application.swift.
// The first argument is the resource folder and the second is a test output folder.
// Use --inlay for the two compass roses and --retina for a 4096 x 2304 target.
import AppKit
import MetalKit

@main
struct StoneCheck {
    struct Pose {
        let name: String, region: Region, eye: P, yaw: Float, pitch: Float, weather: Int
        init(_ name: String, _ region: Region, _ eye: P, _ yaw: Float, _ pitch: Float, _ weather: Int) {
            self.name = name; self.region = region; self.eye = eye
            self.yaw = yaw; self.pitch = pitch; self.weather = weather
        }
    }
    static func main() throws {
        let args = CommandLine.arguments
        guard args.count >= 3, let device = MTLCreateSystemDefaultDevice() else {
            throw BootFailure("Expected a Metal device and two directory paths")
        }
        let rt = try Renderer(device: device, assets: URL(fileURLWithPath: args[1]))
        let folder = URL(fileURLWithPath: args[2])
        try FileManager.default.createDirectory(at: folder, withIntermediateDirectories: true)
        let game = Game()
        let roses = [
            Pose("rose", .havens, P(1.5,3.85,34.65), -0.20,-0.39,1),
            Pose("rim", .havens, P(0.51,3.85,33.6), 0.07,-0.44,1),
            Pose("upperRose", .havens, P(1,13.85,68), -0.11,-0.35,1),
            Pose("wetRose", .havens, P(0.51,3.85,33.6), 0.07,-0.44,3)
        ]
        let inland = [
            Pose("flower", .valley, P(1.11,10.3,11.1), -0.26,-0.42,0),
            Pose("bronzeLeaves", .valley, P(2.92,12.46,31.51), 0.19,-0.57,0),
            Pose("library", .valley, P(-7.7,17.5,-11.8), 0.66,-0.54,4),
            Pose("dial", .tower, P(-0.85,13.72,-0.49), 0.23,-0.43,0)
        ]
        let poses = args.contains("--inlay") ? roses+inland : roses+inland + [
            Pose("garden", .valley, P(0,10.30,51), 1.22,-0.66,0),
            Pose("approach", .valley, P(-1.3,10.30,49.8), 0.31,-0.38,0),
            Pose("bridge", .valley, P(0.79,11.35,40.6), 0.29,-0.32,0),
            Pose("eastGallery", .valley, P(26.42,15.96,9.21), 1.57,-0.52,0),
            Pose("highStair", .valley, P(-2.91,13.95,-2.32), -0.49,-0.21,0),
            Pose("court", .valley, P(-2,10.30,10.2), 0.49,-0.60,0),
            Pose("west", .havens, P(0.62,13.85,58.9), 0.4,-0.67,0),
            Pose("landing", .havens, P(2.1,3.85,31.8), 0.34,-0.82,0),
            Pose("quay", .havens, P(5.7,3.85,10.8), -0.07,-0.45,1),
            Pose("steps", .havens, P(0.32,5.02,36.2), .pi,-0.27,1),
            Pose("rain", .havens, P(4.9,3.85,14.6), 0.06,-0.48,3),
            Pose("evening", .valley, P(-0.4,10.3,49.6), 0.12,-0.24,4)
        ]
        var failures = [String]()
        for pose in poses {
            func camera(_ w: Int, _ h: Int, _ delta: Float) -> Frame {
                var frame = makeFrame(eye: pose.eye, yaw: pose.yaw + delta, pitch: pose.pitch,
                                      fov: 58, time: 7.0, weather: pose.weather, width: w, height: h,
                                      stage: 0, goals: pose.region.marks)
                frame.region.x = Float(pose.region.rawValue)
                game.lightLocation(pose.region, &frame, weather: pose.weather)
                return frame
            }
            try capture(rt, camera(1600,900,0), folder.appendingPathComponent(pose.name + ".png"))
            let inlay = (roses+inland).contains { $0.name == pose.name }
            if args.contains("--pictures") || (!inlay && !["garden","approach","court","landing","west","eastGallery","highStair"].contains(pose.name)) {continue}
            // A tenth of a pixel of camera rotation should not switch the floor colour.
            let w = args.contains("--retina") ? 4096 : 960, h = w * 9 / 16
            let increment = Float(0.00019) * 960 / Float(w)
            let descriptor = MTLTextureDescriptor.texture2DDescriptor(pixelFormat:.bgra8Unorm,
                                                                      width:w,height:h,mipmapped:false)
            descriptor.usage = .renderTarget
            descriptor.storageMode = .shared
            let target = device.makeTexture(descriptor:descriptor)!
            let roi = inlay ? MTLRegionMake2D(w/4,h*2/5,w/2,h/3)
                            : MTLRegionMake2D(w/4,h*2/3,w/2,h/4)
            let pixels = roi.size.width * roi.size.height
            var previous = [UInt32](), row = [UInt32](repeating:0, count:pixels)
            var peak = 0, total = 0, moderate = 0
            for step in 0...16 {
                let cmd = rt.queue.makeCommandBuffer()!
                rt.encode(camera(w,h,Float(step)*increment), into:target, on:cmd)
                cmd.commit()
                cmd.waitUntilCompleted()
                if let error = cmd.error { throw error }
                target.getBytes(&row, bytesPerRow:roi.size.width*4, from:roi, mipmapLevel:0)
                if !previous.isEmpty {
                    var changed = 0
                    for i in 0..<pixels {
                        let before = Int((previous[i] >> 8) & 255)
                        let after = Int((row[i] >> 8) & 255)
                        let jump = abs(before - after)
                        if jump > 30 {changed += 1}
                        if jump > 8 {moderate += 1}
                    }
                    peak = max(peak, changed)
                    total += changed
                }
                previous = row
            }
            print(pose.name, "peak jumps", peak, "of", pixels, "total >30", total, "total >8", moderate)
            if peak > pixels/(inlay ? 400 : 100) {failures.append(pose.name)}
        }
        if !failures.isEmpty {
            print("Unstable paving at", failures)
            exit(1)
        }
    }
}
