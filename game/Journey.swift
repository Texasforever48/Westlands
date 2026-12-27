import Foundation
import simd

/// Harbour coordinates are in metres, +Y up, with west along -Z.
final class Journey {
    var eye = SIMD3<Float>(0, 13.85, 54)
    var yaw: Float = 0
    var pitch: Float = -0.17
    var stage: Int = 0 {
        didSet { stage = min(4, max(0, stage)) }
    }

    private(set) var speed: Float = 0
    private(set) var wood = false
    private var gait: Float = 0
    private var sway: Float = 0

    var region:Region = .havens
    var goals:[P] { region.marks }

    var distance: Float {
        guard stage < goals.count else { return 0 }
        let delta = goals[stage] - eye
        return hypot(delta.x, delta.z)
    }

    var canInteract: Bool {
        guard stage < goals.count else { return false }
        if region != .havens {return distance<=2.23 && abs(eye.y-goals[stage].y)<2.65}
        if stage == 3 {
            // Don't let the prompt appear while on the gangway.
            return eye.x < 0.18 && distance <= 1.85 && abs(eye.y - 3.86) < 0.42
        }
        return distance <= 2.1 && abs(eye.y - goals[stage].y) < 2.85
    }

    var objective: String {
        if region == .tower {return ["Light the star to the left of the road","Find the star to the right of the stair","Climb the stair and light the star inside on the left","Enter the tower and touch the Seeing-stone","Far Sight"][stage]}
        if region == .valley {return ["Light the lamp on the left of the bridge","Cross the bridge to the lamp beneath the golden tree","Climb the steps to the lamp right of the hall door","Open the book at the far end of the hall","The Evenstar Returns"][stage]}
        switch stage {
        case 0: return "Light the lamp on the right of the terrace"
        case 1: return "Go down the steps to the lamp by the pavilion"
        case 2: return "Light the last lamp at the end of the quay"
        case 3: return "Double back and cross the gangplank to the White Ship"
        default: return "The White Ship is ready to sail"
        }
    }

    var actionName: String {
        if region == .tower {return ["Kindle the star","Kindle the star","Kindle the star","Touch the stone","Look again"][stage]}
        if region == .valley {return ["Light the bridge lamp","Light the tree lamp","Light the hall lamp","Open the book","Read again"][stage]}
        switch stage {
        case 0: return "Light the terrace lamp"
        case 1: return "Light the pavilion lamp"
        case 2: return "Light the quay lamp"
        case 3: return "Sail West"
        default: return ""
        }
    }

    @discardableResult
    func interact() -> Bool {
        guard canInteract else { return false }
        stage += 1
        return true
    }

    func reset() {
        eye = region.start
        yaw = 0
        pitch = region.pitch
        stage = 0
        gait = 0
        sway = 0
        speed = 0
        wood = false
    }

    private typealias Point = SIMD2<Float>

    private struct Post {
        let center: Point
        let radius: Float

        init(_ x: Float, _ z: Float, _ radius: Float) {
            center = Point(x, z)
            self.radius = radius
        }

        func contains(_ p: Point) -> Bool {
            simd_length_squared(p - center) < radius * radius
        }
    }

    private static let terrace: [Post] = {
        var obstacles: [Post] = [Post(-15.3, 55, 1.18), Post(17.8, 55.51, 1.13)]
        for s: Float in [-1, 1] {
            for x: Float in [9, 13.5, 18] { obstacles.append(Post(x*s, 53.73, 0.61)) }
            obstacles.append(Post(12.93*s, 59.80, 0.72))
            obstacles.append(Post(19.35*s, 57.13, 0.74))
        }
        return obstacles
    }()

    private static let square: [Post] = {
        var obstacles: [Post] = [
            Post(-5.6, 25.83, 0.60), Post(7.1, 25.72, 0.60),
            Post(19.25, 20.05, 0.60), Post(-14.46, 18.03, 0.60),
            Post(-17.6, 31, 1.25), Post(-14.57, 28, 0.93),
            Post(-12.30, 28.4, 0.89), Post(-11.2, 21.66, 0.91),
            Post(16.4, 30.77, 0.99), Post(19.23, 23.8, 1.03),
            // Rock shelves behind the two pavilions.
            Post(-16.75, 25.28, 1.39), Post(-17.0, 21.95, 1.10),
            Post(15.15, 24.76, 1.82), Post(17.14, 21.44, 0.91)
        ]
        for s: Float in [-1, 1] {
            obstacles.append(Post(6.97*s, 33.37, 1.36))
            obstacles.append(Post(13.8*s, 32.38, 0.68))
            for x: Float in [8.3, 11.9, 15.5] { obstacles.append(Post(x*s, 35, 0.60)) }
        }
        // The octagonal columns sit halfway between the eight arch centres.
        for pavilion: (Float, Float, Float, Float) in [(11.19,27.1,1.08,45),(-14.7,22.1,0.91,22.5)] {
            let (x, z, scale, offset) = pavilion
            for k in 0..<8 {
                let a = (offset + 45 * Float(k)) * .pi / 180
                let r = 3.18 * scale
                obstacles.append(Post(x + r*sin(a), z + r*cos(a), 0.32 + scale*0.29))
            }
        }
        return obstacles
    }()

    private static func quay(_ z: Float) -> Float {
        let t = z - 5
        return 5.8 - 0.0093*t*t
    }

    private static let moorings: [Post] = {
        var obstacles = [Post(3.9948, -5.19, 0.60)]
        for z: Float in [-2.64, 0.95, 4.1, 7.93, 11.56, 15.36, 19.18, 23.02] {
            for s: Float in [-1, 1] { obstacles.append(Post(quay(z) + s*2.594, z, 0.48)) }
        }
        for i in 1...5 {
            let a = Float(i) * .pi / 6
            obstacles.append(Post(5.2048 + 2.63*cos(a), -3 - 2.63*sin(a), 0.48))
        }
        for z: Float in [12,15.18,18.36] {
            obstacles.append(Post(quay(z)+2.11, z, 0.60))
        }
        return obstacles
    }()

    private struct Surface {
        var level: Float
        var timber: Bool

        init(_ level: Float, wood: Bool = false) {
            self.level = level
            self.timber = wood
        }
    }

    private func deck(_ p: Point) -> Surface? {
        let x = p.x + 1.86
        let z = p.y - 6
        let u = abs(x), r = abs(z)
        guard r <= 8.61 else { return nil }
        // Cross-section of the actual hull, including its slightly broader stern.
        let t = z / 9.34
        let beam = 2.5 * (1 - pow(abs(t), 2.2)) * (1 + 0.052*t)
        guard u < 0.95*beam - 0.25 else { return nil }
        guard !Post(-2.53, 4.05, 0.55).contains(p) else { return nil }
        if r > 3.67 && r < 6.52 && u > 0.925*beam - 0.72 { return nil }
        if hypot(u-1.92, r-2.38) < 0.47 { return nil }
        // Ramp envelope of the five short steps to either raised end.
        let rise = min(0.854, max(0, (r-7.34)*0.68))
        return Surface(2.161 + rise, wood: true)
    }

    private func surface(_ p: Point) -> Surface? {
        if region == .tower {
            guard let h=towerSurface(p) else{return nil}
            return Surface(h)
        }
        if region == .valley {
            guard let h=valleySurface(p) else{return nil}
            return Surface(h,wood:p.y < -8)
        }
        let x = p.x, z = p.y, a = abs(x)
        if z >= 53 {
            guard z <= 67.25, a <= 21.80 else { return nil }
            if z < 54.11 && a > 4.64 { return nil }
            if z > 62.30 && a > 13.0 { return nil }
            if Self.terrace.contains(where: { $0.contains(p) }) { return nil }
            return Surface(12.15)
        }
        if z >= 34 && a <= 4.64 {
            return Surface(2.15 + 10*(z-34)/19)
        }
        if z >= 16 && z < 35.1 {
            let west = simd_distance(p, Point(-15.50,25)) < 8.10
            let east = simd_distance(p, Point(16,26)) < 7.88
            let plaza = z >= 25.09 && (z < 33.05 || a < 4.64 || a > 6.37)
            if (plaza || west || east) && x > -18.90 && x < 18.54 {
                if z > 26.4 && x > 14.52 { return nil }
                if z < 26.6 && x < -17.80 { return nil }
                if z > 24.7 && z < 29.7 && x < -16.34 { return nil }
                if Self.square.contains(where: { $0.contains(p) }) { return nil }
                let right = simd_distance(p, Point(11.19,27.10)) / 1.08
                let left = simd_distance(p, Point(-14.70,22.10)) / 0.91
                let h = min(1, max(0, (3.99 - min(left,right))/0.71))
                return Surface(2.15 + 0.54*h*(right < left ? 1.08 : 0.91))
            }
        }
        if z > 25.56 || z < -6.0 { return nil }
        if abs(z-6) < 0.815 && x > -0.10 && x < 3.33 {
            return Surface(2.18, wood: true)
        }
        if x < 0.59 && z < 15 { return deck(p) }
        let onPier = z >= -3 ? abs(x-Self.quay(z)) <= 2.90 : simd_distance(p, Point(5.2048,-3)) <= 2.88
        guard onPier, !Self.moorings.contains(where: { $0.contains(p) }) else { return nil }
        if x < 3.55 && abs(abs(z-6)-1.126) < 0.31 { return nil }
        return Surface(2.15)
    }

    /// Move in small increments, allowing an oblique approach to slide along
    /// rails, pier edges and columns. No collision response can add speed.
    private func advance(_ p: Point, _ delta: Point) -> Point {
        let end = p + delta
        if surface(end) != nil { return end }
        var best = p
        var progress: Float = 0
        let length = simd_length(delta)
        let probe: Float = 0.067
        for axis in [Point(1,0), Point(0,1)] {
            let candidate = p + axis * simd_dot(axis,delta)
            if surface(candidate) != nil {
                let score = simd_dot(delta,candidate-p)
                if score > progress { progress = score; best = candidate }
            }
        }
        // Estimate local tangent from nearby walkable samples. Unlike a
        // fixed X/Z slide this follows the curved stone wall in both directions.
        var normal = Point.zero
        for dir in Self.ring {
            if surface(p + probe*dir) != nil { normal += dir }
        }
        if simd_length_squared(normal) > 0.1 {
            let tangent = simd_normalize(Point(normal.y,-normal.x))
            let slide = tangent * simd_dot(tangent,delta)
            for inset: Float in [0,0.08,0.19] {
                let step = slide + simd_normalize(normal) * (length * inset)
                let candidate = p+step
                let score = simd_dot(step,delta)
                if score > progress && simd_length(step) <= length && surface(candidate) != nil {
                    progress = score
                    best = candidate
                }
            }
        }
        return best
    }

    private static let ring: [Point] = (0..<16).map { k in
        let angle = Float(k) * .pi / 8
        return Point(cos(angle),sin(angle))
    }

    func tick(dt: Float, forward: Float, right: Float, fast: Bool) {
        guard dt.isFinite, dt > 0, forward.isFinite, right.isFinite else { return }
        guard yaw.isFinite, pitch.isFinite, surface(Point(eye.x,eye.z)) != nil else {
            // A stale position from an earlier map must not trap a saved game.
            eye = region.start
            yaw = 0
            pitch = region.pitch
            speed = 0
            sway = 0
            wood = false
            return
        }
        let start = Point(eye.x,eye.z)
        let input = Point(forward,right)
        let direction = Point(sin(yaw),-cos(yaw))*forward + Point(cos(yaw),sin(yaw))*right
        let stride: Float = fast ? 4.86 : 2.48
        let duration = min(dt,0.25)
        let movement = direction * (stride * duration / max(1,simd_length(input)))
        var p = start
        if simd_length_squared(movement) > 0.00000001 {
            let count = max(1,Int(ceil(simd_length(movement)/0.045)))
            for _ in 0..<count { p = advance(p, movement / Float(count)) }
        }
        let travelled = simd_distance(start,p)
        speed = travelled/duration
        gait = (gait + 3.84*travelled).truncatingRemainder(dividingBy: 2 * .pi)
        sway += (min(1,speed/2.48)-sway) * min(1,duration*12)
        if let floor = surface(p) {
            wood = floor.timber
            eye = SIMD3(p.x, floor.level + 1.70 + 0.014*sway*sin(gait), p.y)
        }
    }
}
