import Foundation
import AVFoundation

/// Acoustic distances use the same x/z coordinates as Journey. The water
/// follows the curved quay, so either side can be the nearest source.
private struct SoundField {
    let coast, valley, tower: Bool
    var surf: Float = 0
    var rush: Float = 0
    var trees: Float = 0
    var waterEdge: Float = 0
    var hull: Float = 0
    var gust: Float = 1
    var lapPan: Float = 0
    var treePan: Float = 0
    var hullPan: Float = 0

    init(x: Float, y: Float, z: Float, yaw: Float, environment: Int, sailing: Bool, at t: Float) {
        valley=environment==1 || environment==13 || environment==14 || environment==17 || environment==18 || environment==19
        coast=environment==0
        tower=(!valley && !coast)
        let height=min(1,max(0,(y-2)/26))
        let rightX=cosf(yaw), rightZ=sinf(yaw)
        func pan(_ dx: Float,_ dz: Float) -> Float {
            0.89 * (dx*rightX+dz*rightZ) / sqrtf(1.64+dx*dx+dz*dz)
        }
        func falloff(_ dx:Float, _ dy:Float, _ dz:Float, _ reach:Float) -> Float {
            1/(1+(dx*dx+dy*dy+dz*dz)/(reach*reach))
        }
        gust=0.81+height*0.81
        if environment>=13{
            let shelter=1-height*0.68
            treePan=pan(-5-x,-2-z);lapPan=pan(-1.2-x,-z)
            switch environment {
            case 13: gust=0.51;trees=0.62*shelter
            case 14: gust=0.41;trees=0.18*shelter
            case 15: gust=1.45
            case 16: gust=0.53;waterEdge=0.8*shelter
            case 17: gust=0.69;trees=0.91
            case 18: gust=0.39;trees=0.57;waterEdge=0.41*shelter;rush=0.44*shelter
            case 19: gust=1.17;trees=0.18
            case 20: gust=1.24
            case 21: gust=1.11
            case 22: gust=0.73;rush=0.38*shelter;waterEdge=0.91*shelter
            case 23: gust=1.08;waterEdge=0.32*shelter
            case 24: gust=1.67;rush=0.62
            default: break
            }
            return
        }
        if tower {
            let inside=abs(x)<11 && z < 12 && z > -11 && y<31
            gust *= inside ? 0.38:1.16
            return
        }
        if valley {
            let west=falloff(x+33,y-9,z-12,26)
            let east=falloff(x-33,y-9,z-11,27)
            let sheltered=abs(x)<7 && z < -8 && z > -24 && y<23
            rush=(0.13+0.69*(west+east))*(sheltered ? 0.24:1)
            trees=0.76-height*0.34
            treePan=pan(-9.8-x,4-z)
            if sheltered { trees*=0.22;gust*=0.32 }
            waterEdge=0.45*(1-height)
            lapPan=(west*pan(-33-x,12-z)+east*pan(33-x,11-z))/max(0.01,west+east)
            gust *= 0.74
            return
        }
        if sailing {
            // Coordinates remain on the deck while the ship leaves the shore.
            surf=1.26; rush=0.58; waterEdge=0.95
            gust=1.31; hull=0.96
            hullPan=pan(-2.53-x,4.05-z)
            lapPan=0.71*sinf(1.65*t)
            return
        }
        let zEdge=min(25.5,max(-3,z))
        let centre=5.8-0.0093*(zEdge-5)*(zEdge-5)
        let side:Float=x > centre ? 1 : -1
        var wx=centre+side*3.16
        var wz=zEdge
        if z < -3 {
            // The mooring head is round. Project the listener onto its perimeter.
            let invRadius=3.21/max(0.001,hypotf(x-centre,z+3))
            wx=centre+(x-centre)*invRadius
            wz = -3+(z+3)*invRadius
        }
        let heightAway=max(0,y-3.6)
        let edge=falloff(wx-x,heightAway,wz-z,4)
        let inlet=falloff(0,heightAway,25.1-z,5)
        surf=0.30+0.67*falloff(wx-x,heightAway*1.62,wz-z,19.5)
        waterEdge=max(edge,inlet*0.76)
        lapPan=pan(wx-x,wz-z-0.51)
        hull=falloff(-1.86-x,y-3.85,6-z,9.3)
        hullPan=pan(-1.86-x,6-z)
        // The upper cypress walk and the two groves on each side of the stairs.
        let treeSide:Float = abs(x)<1.5 ? (sinf(0.57*t)>0 ? 1 : -1) : (x>0 ? 1 : -1)
        let tx:Float = z>52 ? 13.5 : z<33 ? 13.9 : 9.1
        let tz:Float = min(63,max(25,z))+2.5*cosf(0.71*t)
        let ty:Float = z>52 ? 15.2 : 7.6
        let txDelta=treeSide*tx-x
        trees=falloff(txDelta,y-ty,tz-z,11.1)
        treePan=pan(txDelta,tz-z)
    }
}

/// Local, procedural harbour ambience. All engine and player calls run on the main thread.
final class HarborAudio {
    var listenerYaw: Float = 0
    private var lapAt=0.31, foliageAt=0.56
    private var currentArea=0
    private var sounds: CoveBuffers?
    private var engine: AVAudioEngine?
    private var beds = [AVAudioPlayerNode]()
    private var voices = [AVAudioPlayerNode]()
    private var voiceIndex = 0
    private var audible = false
    private var clock = 0.0
    private var lastTick = 0.0
    private var retryAt = 0.0
    private var waveAt = 0.4, gullAt = 5.7, secondCallAt = Double.infinity
    private var riggingAt = 3.2, dropAt = 0.1, stepAt = 0.0
    private var callDirection: Float = 0
    private var footSide: Float = 1
    private var pendingStrike = false

    init() {
        // No audio device access until the game actually enables sound.
        DispatchQueue.global(qos: .userInitiated).async { [weak self] in
            guard let bank = CoveBuffers() else { return }
            DispatchQueue.main.async { [weak self] in self?.sounds = bank }
        }
    }

    deinit { engine?.stop() }

    private func start(_ bank: CoveBuffers) -> Bool {
        // A device switch may have stopped the engine and invalidated its timeline.
        engine?.stop()
        engine = nil
        beds.removeAll()
        voices.removeAll()
        voiceIndex = 0
        let audio = AVAudioEngine()
        let device = audio.outputNode.outputFormat(forBus: 0)
        guard device.sampleRate > 0, device.channelCount > 0 else { return false }
        let mixer = audio.mainMixerNode
        mixer.outputVolume = 0
        func player() -> AVAudioPlayerNode {
            let p = AVAudioPlayerNode()
            audio.attach(p)
            audio.connect(p, to: mixer, format: bank.format)
            p.volume = 0
            return p
        }
        for _ in bank.loops { beds.append(player()) }
        for _ in 0..<12 { voices.append(player()) }
        audio.prepare()
        do { try audio.start() }
        catch {
            beds.removeAll()
            voices.removeAll()
            return false
        }
        engine = audio
        for (i,node) in beds.enumerated() {
            node.pan = (i % 2 == 0 ? -1 : 1) * [Float(0.72),0.85,0.91,0.83,0.76][i / 2]
            node.scheduleBuffer(bank.loops[i], at: nil, options: .loops)
            node.play()
        }
        return true
    }

    private func effect(_ sample: AVAudioPCMBuffer, gain: Float, pan: Float) {
        guard audible, !voices.isEmpty, engine?.isRunning == true else { return }
        let player = voices[voiceIndex]
        voiceIndex = (voiceIndex + 1) % voices.count
        player.stop()
        player.pan = min(1, max(-1,pan))
        player.volume = gain
        player.scheduleBuffer(sample, at: nil, options: [])
        player.play()
    }

    /// A single touch of the lantern's bronze clasp, with an inharmonic glass tail.
    func chime() {
        guard audible else { return }
        guard let bank = sounds else { pendingStrike = true; return }
        effect(bank.lantern, gain: 0.159, pan: 0)
    }

    func update(x: Float, y: Float, z: Float, weather: Int,
                speed: Float, wood: Bool, enabled: Bool,
                environment: Int = 0, sailing: Bool = false) {
        let now = ProcessInfo.processInfo.systemUptime
        let dt = min(0.12, max(0.0,now - lastTick))
        lastTick = now
        if !enabled {
            if audible {
                engine?.mainMixerNode.outputVolume = 0
                for voice in voices { voice.stop() }
                engine?.pause()
                pendingStrike = false
                audible = false
            }
            return
        }
        let resuming = !audible
        audible = true
        guard let bank = sounds, now >= retryAt else { return }
        if resuming, let audio = engine, !audio.isRunning {
            try? audio.start()
        }
        // A device handoff or wake can invalidate the looping schedules even
        // when the audio unit itself reports that it has resumed.
        if engine?.isRunning != true || (resuming && beds.contains { !$0.isPlaying }) {
            guard start(bank) else { retryAt = now + 8; return }
        }
        guard let mixer = engine?.mainMixerNode else { return }
        clock += dt
        let ramp = Float(1 - exp(-dt * 4.5))
        mixer.outputVolume += (0.82 - mixer.outputVolume) * ramp
        if pendingStrike { pendingStrike = false; chime() }

        let rain = weather == 3, mist = weather == 2, night = weather == 4
        let windScale: Float = rain ? 1.34 : mist ? 0.68 : night ? 0.82 : 1
        let t = Float(clock)
        let field = SoundField(x:x,y:y,z:z,yaw:listenerYaw,environment:environment,sailing:sailing,at:t)
        if currentArea != environment {
            currentArea=environment
            secondCallAt = .infinity
            gullAt=clock+Double.random(in:3...8)
            foliageAt=clock+0.4
            lapAt=clock+0.2
            stepAt=clock
        }
        func approach(_ index: Int, _ value: Float, _ smoothing: Float) {
            let p = beds[index]
            p.volume += (value - p.volume) * smoothing
        }
        for side in 0...1 {
            let phase: Float = side == 0 ? 1.3 : 3.95
            let breeze = 0.83 + 0.17 * sinf(0.51 * t + phase) + 0.13 * sinf(1.41 * t - phase)
            let swell = 0.92 + 0.28 * sinf(1.07 * t + phase) + 0.14 * sinf(0.71 * t - phase)
            approach(side, 0.109 * field.surf * swell * windScale, ramp)
            approach(side + 2, 0.056 * field.gust * breeze * windScale, ramp * 0.52)
            let shower: Float = rain ? 0.058 * (1 + 0.12 * sinf(0.83 * t + phase)) : 0
            approach(side + 4, shower, ramp * 0.43)
            let rush = field.rush * 0.121 * (0.91 + 0.09*sinf(0.67*t+phase))
            approach(side + 6, rush, ramp*0.67)
            approach(side + 8, field.tower ? 0.089 * breeze * windScale : 0, ramp*0.51)
        }
        if field.coast && clock >= waveAt {
            if let sample = bank.waves.randomElement() {
                effect(sample, gain: Float.random(in: 0.065...0.115) * field.surf * windScale,
                       pan: Float.random(in: -0.88...0.88))
            }
            waveAt = clock + Double.random(in: 0.69...2.06) * (sailing ? 0.68:1)
        }
        if field.waterEdge>0.09 && clock>=lapAt {
            if let sample=bank.laps.randomElement() {
                effect(sample,gain:Float.random(in:0.051...0.089)*field.waterEdge,
                       pan:field.lapPan+Float.random(in:-0.15...0.15))
            }
            lapAt=clock+Double.random(in:0.69...1.68)*(sailing ? 0.73:1)
        }
        if field.trees>0.088 && clock>=foliageAt {
            if let sample=bank.leaves.randomElement() {
                effect(sample,gain:Float.random(in:0.054...0.089)*field.trees*windScale,
                       pan:field.treePan)
            }
            foliageAt=clock+Double.random(in:1.66...4.13)
        }
        if !field.tower && (clock >= gullAt || clock >= secondCallAt) {
            let answer = clock >= secondCallAt
            let flock=field.valley ? bank.songbirds : bank.gulls
            if !rain && !night, let sound = flock.randomElement() {
                callDirection = answer ? callDirection * 0.76 : Float.random(in: -0.78...0.78)
                let gain: Float = (answer ? 0.017 : 0.022) * (mist ? 0.58 : 1)
                effect(sound, gain: gain, pan: callDirection)
            }
            secondCallAt = .infinity
            if !answer {
                gullAt = clock + (field.valley ? Double.random(in:5.2...15.4):Double.random(in:16...37))
                if !rain && !night && Bool.random() {
                    secondCallAt = clock + Double.random(in: 0.59...1.06)
                }
            }
        }
        if field.hull>0.12 && clock >= riggingAt {
            if let s = bank.creaks.randomElement() {
                effect(s, gain: 0.043 * field.hull, pan: field.hullPan)
            }
            riggingAt = clock + Double.random(in: 4.8...13.7) * (sailing ? 0.62:1)
        }
        if rain && clock >= dropAt {
            if let s = bank.drops.randomElement() {
                effect(s, gain: Float.random(in: 0.012...0.033), pan: Float.random(in: -0.91...0.91))
            }
            dropAt = clock + Double.random(in: 0.12...0.48)
        }
        if abs(speed) < 0.095 || sailing { stepAt = clock; return }
        if clock >= stepAt {
            footSide = -footSide
            let steps = field.tower ? bank.vault : wood ? bank.planks : bank.stone
            if let s = steps.randomElement() {
                let weight = 0.55 + 0.45 * min(1,abs(speed) * 0.6)
                effect(s,gain: Float.random(in: 0.092...0.128) * weight, pan: footSide * 0.12)
            }
            let period = max(0.273,min(0.79,0.91 / Double(abs(speed))))
            stepAt = clock + period * Double.random(in: 0.96...1.045)
        }
    }
}

// All synthesis happens once off the rendering thread. The mixer plays only PCM.
private final class CoveBuffers {
    static let sr = 24000.0
    static let tau = 2 * Double.pi
    let format: AVAudioFormat
    private(set) var loops = [AVAudioPCMBuffer]()
    private(set) var waves = [AVAudioPCMBuffer]()
    private(set) var gulls = [AVAudioPCMBuffer]()
    private(set) var creaks = [AVAudioPCMBuffer]()
    private(set) var drops = [AVAudioPCMBuffer]()
    private(set) var stone = [AVAudioPCMBuffer]()
    private(set) var planks = [AVAudioPCMBuffer]()
    private(set) var laps = [AVAudioPCMBuffer]()
    private(set) var leaves = [AVAudioPCMBuffer]()
    private(set) var songbirds = [AVAudioPCMBuffer]()
    private(set) var vault = [AVAudioPCMBuffer]()
    private(set) var lantern: AVAudioPCMBuffer!
    private var seed: UInt64 = 0xDF1976AE7542

    private func rnd() -> Double {
        seed = seed &* 6364136223846793005 &+ 1442695040888963407
        return Double(seed >> 32) * (1.0 / 4294967296.0)
    }
    private func between(_ a: Double,_ b: Double) -> Double { a + (b-a) * rnd() }
    private func noise() -> Double { 2 * rnd() - 1 }
    private func hit(_ t: Double,_ rise: Double,_ decay: Double) -> Double {
        t > 0 ? min(t/rise,1) * exp(-t/decay) : 0
    }
    private struct Band {
        let a,b: Double
        var dc=0.0,lp=0.0,lp2=0.0
        init(_ lo: Double,_ hi: Double) {
            a = 1 - exp(-CoveBuffers.tau * lo / CoveBuffers.sr)
            b = 1 - exp(-CoveBuffers.tau * hi / CoveBuffers.sr)
        }
        mutating func filter(_ n: Double) -> Double {
            dc += a * (n-dc)
            lp += b * (n-dc-lp)
            lp2 += b * (lp-lp2)
            return lp2
        }
    }

    init?() {
        guard let f = AVAudioFormat(standardFormatWithSampleRate: Self.sr, channels: 1) else { return nil }
        format = f
        for layer in 0...2 {
            for _ in 0...1 { loops.append(bed(layer)) }
        }
        lantern = strike()
        for _ in 0..<5 {
            waves.append(splash())
            stone.append(foot(false))
            planks.append(foot(true))
            drops.append(drop())
        }
        for _ in 0..<3 {
            gulls.append(bird())
            creaks.append(strain())
        }
        for _ in 0...1 { loops.append(bed(3)) }
        for _ in 0...1 { loops.append(highWind()) }
        for _ in 0..<4 {
            laps.append(rill())
            leaves.append(rustle())
            songbirds.append(forestCall())
            vault.append(foot(false,echo:true))
        }
    }

    private func pcm(_ duration: Double, loop: Bool = false, vault:Bool=false,
                     sample: (Double,Int) -> Double) -> AVAudioPCMBuffer {
        let n = Int(Self.sr * duration)
        let seam = loop ? 2500 : 0
        var raw = [Double](repeating: 0, count: n+seam)
        var dc = 0.0
        for i in raw.indices {
            let t = Double(i)/Self.sr
            let v = sample(t,i)
            dc += 0.007 * (v-dc)
            raw[i] = (v-dc) * (loop ? 1 : min(1,t/0.0025,(duration-t)/0.025))
        }
        if loop {
            // Equal-power join with the following 104 ms. No silent loop seams.
            for i in 0..<seam {
                let a = Double(i) / Double(seam) * .pi * 0.5
                raw[i] = raw[n+i]*cos(a) + raw[i]*sin(a)
            }
        } else {
            // Early reflections from stone façades and the far side of the inlet.
            let reflections:[(Double,Double)] = vault
                ? [(0.064,0.26),(0.142,0.19),(0.195,0.145),(0.239,0.107),(0.318,0.083),(0.412,0.049),(0.58,0.027)]
                : [(0.074,0.14),(0.154,0.085),(0.262,0.041)]
            for (delay,level) in reflections {
                let offset = Int(delay * Self.sr)
                if n > offset {
                    for i in stride(from:n-1,through:offset,by:-1) {
                        raw[i] += raw[i-offset] * level * min(1,Double(n-i)/540)
                    }
                }
            }
        }
        var peak=0.0,sum=0.0
        for i in 0..<n { peak=max(peak,abs(raw[i])); sum+=raw[i]*raw[i] }
        let scale = loop ? 0.1 / max(0.00001,sqrt(sum / Double(n))) : 0.68 / max(0.0001,peak)
        let buf = AVAudioPCMBuffer(pcmFormat: format, frameCapacity: AVAudioFrameCount(n))!
        buf.frameLength = AVAudioFrameCount(n)
        let ch = buf.floatChannelData![0]
        for i in 0..<n { ch[i] = Float(raw[i]*scale) }
        return buf
    }

    private func bed(_ type: Int) -> AVAudioPCMBuffer {
        let wave = type == 0
        var body = Band(wave ? 51 : 84,wave ? 395 : 294)
        var air = Band(wave ? 395 : 620,wave ? 1600 : 2540)
        var rain = Band(370,2780), spray = Band(1630,8900)
        return pcm(between(5.7,9.4),loop:true) { t,_ in
            let v=noise()
            if type == 3 {
                let flux=0.28+0.037*sin(3.7*t)+0.025*sin(7.39*t)
                return body.filter(v)+flux*air.filter(v)+0.053*spray.filter(v)
            }
            if type == 2 { return rain.filter(v) + 0.193 * spray.filter(v) }
            let treble = wave ? 0.079+0.033*sin(2.8*t)+0.033*sin(5.7*t) : 0.071*(0.72+0.28*sin(1.3*t))
            return body.filter(v)+treble*air.filter(v)
        }
    }

    private func splash() -> AVAudioPCMBuffer {
        let duration=between(1.72,3.2),peak=between(0.12,0.40)
        var pool = Band(90,680),spray=Band(700,5500)
        var wash = [Double](repeating:0,count:Int(Self.sr*duration))
        for _ in 0..<310 {
            let start=Int((peak+0.009+pow(rnd(),1.36)*duration*0.53)*Self.sr)
            let freq=between(320,1180)+pow(rnd(),2)*1300
            let amp=between(0.014,0.071),fall=1/between(0.003,0.011),twist=between(0.75,2.87)
            for i in 0..<min(1176,wash.count-start) {
                let t=Double(i)/Self.sr
                let env=amp*min(t*880,1)*exp(-fall*t)
                wash[i+start] += env*sin(Self.tau*freq*t*(1+twist*t))
            }
        }
        return pcm(duration) { t,i in
            let n=noise()
            let rise=hit(t,0.093+peak,0.39)
            let retreat=0.42*hit(t-peak-0.22,0.086,0.31)+0.18*hit(t-peak-0.51,0.11,0.49)
            return (1.03*pool.filter(n)+0.18*spray.filter(n))*(rise+retreat)+wash[i]*0.43
        }
    }

    private func strain() -> AVAudioPCMBuffer {
        let duration=between(0.49,1.07)
        var grain=Band(118,1380)
        var phase=0.0,p=0.0,q=0.0,last=0.0
        let r=0.989,k=2*r*cos(Self.tau*between(279,476)/Self.sr)
        return pcm(duration) { t,_ in
            let u=t/duration
            phase += between(0.89,1.12) * (36+52*sin(u*2.94)+7*sin(t*26))/Self.sr
            if phase>=1 { phase-=1;last=between(0.16,0.89) }
            let out=k*p-r*r*q+last
            last*=0.58;q=p;p=out
            return (out+0.48*grain.filter(noise()))*pow(sin(u*Double.pi),1.4)*(0.68+0.28*sin(34*t))
        }
    }

    private func bird() -> AVAudioPCMBuffer {
        let dur=between(0.33,0.62),f=between(556,730)
        var p=0.0,jitter=0.0,breath=Band(630,2800)
        return pcm(dur+0.26) { t,_ in
            if t>=dur { return 0 }
            let u=t/dur
            jitter=0.955*jitter+noise()*0.017
            let pitch=f*(0.72+0.84*sin(.pi*pow(u,0.66))-0.21*u+0.029*sin(102*t)+jitter)
            p += Self.tau*pitch/Self.sr
            let rough=0.39*sin(p)+0.26*sin(2*p+0.54)+0.14*sin(3*p)+0.24*sin(0.5*p)
            let envelope=pow(sin(.pi*pow(u,0.62)),1.5)*(0.88+0.12*sin(t*83))
            return (rough+0.67*breath.filter(noise()))*envelope
        }
    }

    private func drop() -> AVAudioPCMBuffer {
        var pin=Band(1720,3960),wet=Band(420,1780)
        let gap=between(0.013,0.067)
        return pcm(0.16) { t,_ in
            (pin.filter(noise())+0.66*wet.filter(noise()))*(hit(t,0.001,0.008)+0.59*hit(t-gap,0.001,0.012))
        }
    }

    private func rill() -> AVAudioPCMBuffer {
        // Tiny air pockets collapse in a cascade after the hull displaces water.
        let length = between(0.73,1.32), onset=between(0.03,0.08)
        var bubbles = [Double](repeating:0,count:Int(length*Self.sr))
        for _ in 0..<68 {
            let a = Int((onset+length*0.51*pow(rnd(),1.58))*Self.sr)
            let f = between(237,529)+pow(rnd(),2)*2310
            let fall = between(0.0047,0.018)
            let slope=between(1.8,6.7), amplitude=between(0.011,0.078)
            for i in 0..<min(bubbles.count-a,Int(fall*6*Self.sr)) {
                let t=Double(i)/Self.sr
                bubbles[a+i]+=amplitude*hit(t,0.0015,fall)*sin(Self.tau*f*t*(1+slope*t))
            }
        }
        var bank=Band(148,574),foam=Band(1220,5910)
        return pcm(length) { t,i in
            let wash=hit(t,0.031,0.157)+0.37*hit(t-onset*2,0.019,0.126)
            let n=noise()
            return bubbles[i]+wash*(bank.filter(n)*0.59+foam.filter(n)*0.077)
        }
    }

    private func rustle() -> AVAudioPCMBuffer {
        let duration=between(1.95,3.31)
        var scatter=[Double](repeating:0.0,count:Int(duration*Self.sr))
        // Overlapping, very short bursts, so individual sprays lift and subside.
        for _ in 0..<205 {
            let a=Int(rnd()*Double(scatter.count))
            let n=Int(between(0.009,0.046)*Self.sr)
            let level=between(0.14,0.88)
            for j in 0..<min(n,scatter.count-a) {
                let f=Double(j)/Double(n)
                scatter[a+j]+=level*4*f*(1-f)
            }
        }
        var flutter=Band(1450,7320),hedge=Band(352,1770)
        let rate=between(4.2,6.31)
        return pcm(duration) { t,i in
            let v=noise()
            let wind=sin(.pi*t/duration)*(0.73+0.17*sin(t*rate)+0.1*cos(t*18.21))
            let leaves=0.28*flutter.filter(v)*(0.08+scatter[i])
            return (leaves+hedge.filter(v)*0.82)*wind
        }
    }

    private func highWind() -> AVAudioPCMBuffer {
        // Broad formants in the wind, as it passes through stone openings.
        var floor=Band(41,276),gust=Band(237,1550),spray=Band(720,3100)
        var a=0.0,b=0.0
        let r=0.966
        return pcm(between(7.34,10.14),loop:true) { t,_ in
            let v=noise()
            let breath=0.69+0.24*sin(1.17*t)+0.061*sin(4.53*t)
            let f=306+28*sin(0.64*t)+89*breath
            let c=v*(1-r)+2*r*cos(Self.tau*f/Self.sr)*a-r*r*b
            b=a;a=c
            let low=floor.filter(v)*0.79
            let air=gust.filter(v)*0.16+spray.filter(v)*0.039
            return low+(air+0.102*c)*breath
        }
    }

    private func forestCall() -> AVAudioPCMBuffer {
        let length=between(0.52,0.91),sweep=between(1103,1705)
        let duration=between(0.077,0.135),gap=between(0.03,0.094)
        let base=between(1720,2590)
        var p=0.0,turbulence=0.0
        return pcm(length+0.24) { t,_ in
            if t>=length { return 0 }
            let event=t/(duration+gap)
            let progress=event.rounded(.down)
            let u=(event-progress)*(duration+gap)/duration
            if u>=1 { return 0 }
            turbulence=0.945*turbulence+0.018*noise()
            let f=base+sweep*(1-u+0.17*sin(6*u+1.65*progress)+turbulence)
            p+=Self.tau*f/Self.sr
            let env=pow(sin(.pi*u),1.7)*min(1,(length-t)*15)
            return (sin(p)+0.17*sin(2*p))*env
        }
    }

    private func foot(_ wood: Bool, echo: Bool=false) -> AVAudioPCMBuffer {
        var scuff=Band(wood ? 490 : 780,wood ? 2450 : 5290),heel=Band(74,wood ? 272 : 495)
        var grit=Band(216,1390)
        let gap=between(0.089,0.156),f=between(94,140)
        return pcm(echo ? 1.16:0.43, vault:echo) { t,_ in
            let w=noise(),tap=hit(t,0.004,0.033),sole=hit(t-gap,0.015,0.053)
            var v=heel.filter(w)*(tap+0.74*sole)+0.46*grit.filter(w)*(tap+0.43*sole)
            let rub=hit(t-0.018,0.041,0.066)*(0.63+0.37*sin(261*t))
            v+=scuff.filter(w)*rub*(wood ? 0.097 : 0.203)
            v+=0.095*hit(t,0.004,0.029)*sin(Self.tau*(f+67)*t)
            if wood { v+=0.13*hit(t,0.004,0.061)*(sin(Self.tau*f*t)+0.59*sin(Self.tau*f*1.98*t)) }
            return v
        }
    }

    private func strike() -> AVAudioPCMBuffer {
        var click=Band(1300,6400)
        // Inharmonic, independently decaying resonances of thin glass and brass.
        return pcm(2.75) { t,_ in
            let a=Self.tau*t
            let tap=click.filter(noise())*hit(t,0.0009,0.009)
            let rim=sin(1104.8*a)+0.48*sin(1108.3*a)
            let body=0.46*sin(1759.8*a)*exp(-3.74*t)+0.24*sin(2721.4*a)*exp(-7.92*t)
            return min(1,t/0.005)*(0.44*rim*exp(-2.34*t)+body)+0.47*tap
        }
    }
}
