#if GENERATE_EMBLEM
// swiftc -D GENERATE_EMBLEM -parse-as-library game/Emblem.swift -o build/emblem/generate
import AppKit
import CoreGraphics

private func colour(_ rgb: UInt32, _ a: CGFloat = 1) -> CGColor {
    CGColor(red:CGFloat(rgb >> 16 & 255)/255,green:CGFloat(rgb >> 8 & 255)/255,blue:CGFloat(rgb & 255)/255,alpha:a)
}
private func point(_ x: CGFloat, _ y: CGFloat) -> CGPoint { CGPoint(x:x,y:y) }
private let space = CGColorSpace(name: CGColorSpace.sRGB)!
private func gradient(_ palette:[CGColor]) -> CGGradient {
    CGGradient(colorsSpace:space,colors:palette as CFArray,locations:nil)!
}

private final class Heraldry {
    let g: CGContext
    let tiny: Bool
    let n: Int
    init(size: Int) {
        n = size
        tiny = size <= 48
        g = CGContext(data:nil,width:size,height:size,bitsPerComponent:8,bytesPerRow:0,space:space,bitmapInfo:CGImageAlphaInfo.premultipliedLast.rawValue)!
        g.translateBy(x:0,y:CGFloat(size))
        g.scaleBy(x:CGFloat(size)/1024,y:-CGFloat(size)/1024)
        g.setShouldAntialias(true)
        g.setLineJoin(.round)
        g.setLineCap(.round)
    }
    func wash(_ palette:[CGColor],_ a:CGPoint,_ b:CGPoint) {
        g.drawLinearGradient(gradient(palette),start:a,end:b,options:[.drawsBeforeStartLocation,.drawsAfterEndLocation])
    }
    func glow(_ p:CGPoint,_ r:CGFloat,_ colours:[CGColor]) {
        g.drawRadialGradient(gradient(colours), startCenter:p,startRadius:0,endCenter:p,endRadius:r,options:[])
    }
    func path(_ a:[CGFloat], closed:Bool=false) -> CGPath {
        let p = CGMutablePath()
        p.move(to:point(a[0],a[1]))
        var i = 2
        while i < a.count {
            if a[i].isInfinite {
                p.addLine(to:point(a[i+1],a[i+2]))
                i += 3
            } else {
                p.addCurve(to:point(a[i+4],a[i+5]),control1:point(a[i],a[i+1]),control2:point(a[i+2],a[i+3]))
                i += 6
            }
        }
        if closed {p.closeSubpath()}
        return p
    }
    func fill(_ p:CGPath,_ c:CGColor) {
        g.setFillColor(c);g.addPath(p);g.fillPath()
    }
    func line(_ p:CGPath,_ c:CGColor,_ w:CGFloat) {
        g.setStrokeColor(c);g.setLineWidth(w);g.addPath(p);g.strokePath()
    }
    func paint(_ p:CGPath,_ palette:[CGColor],_ a:CGPoint,_ b:CGPoint) {
        g.saveGState();g.addPath(p);g.clip();wash(palette,a,b);g.restoreGState()
    }
    func star(_ x:CGFloat,_ y:CGFloat,_ r:CGFloat) {
        let p=CGMutablePath()
        let rays = tiny ? 8:16
        for i in 0..<rays {
            let angle=CGFloat(i)*2*CGFloat.pi/CGFloat(rays)
            let k:CGFloat = (i%2==1 ? (tiny ? 0.28:0.137) : i%4==0 || tiny ? 1:0.548)
            let q=point(x+r*cos(angle)*k*0.88,y+r*sin(angle)*k*1.12)
            if i==0 {p.move(to:q)}else{p.addLine(to:q)}
        }
        p.closeSubpath()
        paint(p,[colour(0xffd687),colour(0xfffef1),colour(0xffcf75)],point(x,y-r),point(x,y+r))
        if !tiny {
            line(p,colour(0xffecb8),1.45)
            let l=r*0.243
            let halo=CGPath(ellipseIn:CGRect(x:x-l,y:y-l,width:2*l,height:2*l),transform:nil)
            line(halo,colour(0xffedd2,0.64),1.7)
        }
    }
    func draw() {
        let edge = CGPath(ellipseIn:CGRect(x:104,y:104,width:816,height:816),transform:nil)
        func orbit(_ r:CGFloat)->CGPath{
            CGPath(ellipseIn:CGRect(x:512-r,y:512-r,width:2*r,height:2*r),transform:nil)
        }
        g.saveGState()
        g.setShadow(offset:CGSize(width:0,height:-10),blur:20,color:colour(0x030a12,0.39))
        fill(edge,colour(0x091928))
        g.restoreGState()
        g.saveGState()
        g.addPath(edge);g.clip()
        let L = CGFloat.infinity
        wash([colour(0x081626),colour(0x0d364c),colour(0x21677d),colour(0xd2e2cd)],point(510,92),point(524,703))
        glow(point(703,577),410,[colour(0xffd89e,0.68),colour(0xa5e7ec,0.24),colour(0x6fdbe7,0)])
        // Three layers of the sea gate.
        fill(path([58,307,180,315,211,438,251,443,294,435,307,493,349,478,451,456,516,622,618,644,L,931,677,L,51,708],closed:true),colour(0x195368,0.82))
        fill(path([953,343,877,369,826,507,759,517,731,521,701,565,684,579,644,610,624,637,584,659,L,959,687],closed:true),colour(0x345971,0.61))
        fill(path([40,309,121,330,149,343,173,376,195,397,213,435,223,459,255,502,272,554,312,573,335,587,367,623,405,638,L,40,676],closed:true),colour(0x0e354b))
        fill(path([952,418,894,422,883,447,858,467,817,501,804,557,775,576,742,604,725,630,687,645,L,937,673],closed:true),colour(0x103347))
        if !tiny {
            // Scatter only a handful of distant lights to keep the mark readable.
            for (x,y,r) in [(177,267,2),(208,294,3),(342,185,3),(385,205,1.8),(253,317,2.4),(595,199,2.6),(589,239,1.4),(779,233,1.9),(862,318,2.8),(663,435,2.7),(753,420,2.2),(593,392,2.5),(334,327,3.5),(819,372,1.8)] as [(CGFloat,CGFloat,CGFloat)] {
                g.setFillColor(colour(0xf1fffc,0.73))
                g.fillEllipse(in:CGRect(x:x-r,y:y-r,width:2*r,height:2*r))
            }
        }
        // Star over water
        glow(point(707,316),171,[colour(0xffeabd,0.75),colour(0xffd39a,0.12),colour(0xe3f4fe,0)])
        star(707,316,tiny ? 123:99)
        g.saveGState();g.clip(to:CGRect(x:50,y:639,width:940,height:400))
        wash([colour(0x267286),colour(0x0b3b55),colour(0x061e34)],point(503,645),point(503,929))
        glow(point(619,619),284,[colour(0xffdc9f,0.65),colour(0x62cebe,0.3),colour(0x2aaba1,0)])
        g.restoreGState()
        if !tiny {
            for (x,y,length,w) in [(184,667,85,4),(127,696,80,3),(853,657,132,4),(832,688,81,3),(865,725,44,3),(226,731,96,5),(319,819,129,4),(677,835,151,3),(464,873,109,4)] as [(CGFloat,CGFloat,CGFloat,CGFloat)] {
                line(path([x-length/2,y,L,x+length/2,y]),colour(0x80d9e3,0.55),w)
            }
        }
        let gold=colour(0xffdc9c)
        let cream=colour(0xfff5d5)
        // Gilded mast and two swept sails
        line(path([466,192,L,519,705]),gold,tiny ? 23:10)
        let port = path([449,217,415,345,313,482,209,538,291,552,402,603,490,664,393,505,514,408,449,217],closed:true)
        let starboard = path([497,296,525,394,526,494,528,635,597,575,641,556,721,556,613,496,536,401,497,296],closed:true)
        paint(port,[colour(0xfffbf1),colour(0xf5eede),colour(0xb7d2db),colour(0xfcf7e6)],point(341,408),point(437,587))
        paint(starboard,[colour(0xfcf1cf),colour(0xfff8eb),colour(0xaac4d6)],point(522,404),point(602,649))
        if !tiny {
            let aft=path([225,532,284,511,407,377,442,249,422,352,369,488,336,546,370,564,418,583,470,633,362,563,280,543,225,532],closed:true)
            fill(aft,colour(0xffffff,0.37))
            line(path([450,232,425,414,356,517,314,555]),colour(0x8ca7b1,0.57),2.5)
            line(path([450,281,448,372,427,523,399,598]),colour(0x8ca7b1,0.53),2.5)
            line(path([509,344,544,449,575,521,606,562]),colour(0x8ca7b1,0.52),2.5)
            line(path([240,530,322,549,395,591,474,636]),colour(0x836445,0.65),3)
            line(path([540,609,572,581,634,548,683,549]),colour(0x836445,0.61),3)
            line(port,cream,4);line(starboard,cream,4)
            line(path([463,177,469,176,475,182,471,190,464,197,455,191,457,182,458,179,460,178,463,177]),gold,6)
            line(path([476,236,505,226,536,212,561,210,538,210,487,182,473,202]),gold,3.7)
        }
        // A long, upswept prow and a narrow gold gunwale.
        let hull=path([207,601,292,692,571,766,766,590,803,550,786,496,751,503,730,504,725,522,736,542,708,528,708,478,755,471,867,464,846,627,737,703,670,755,618,765,561,781,L,391,769,314,738,243,692,207,601],closed:true)
        paint(hull,[colour(0xffedc0),colour(0xe0a458),colour(0xffdb94)],point(520,626),point(539,785))
        let inset=path([248,652,397,740,652,736,793,576,766,680,620,764,480,766,385,767,287,705,248,652],closed:true)
        fill(inset,colour(0x072339))
        if !tiny {
            line(path([217,612,301,693,571,759,767,590,799,553,794,500,750,500]),cream,5)
            line(path([339,714,450,753,594,743,724,655]),colour(0xe9b869),3.2)
        }
        // Reflections and wake
        let wave=path([185,748,337,713,495,815,816,714,600,826,324,754,185,748],closed:true)
        paint(wave,[colour(0x5bcae0),colour(0xf8f9df),colour(0x6bcbd9)],point(175,743),point(854,721))
        let wake=path([319,788,435,774,535,810,723,762,625,821,484,792,319,788],closed:true)
        fill(wake,colour(0x87d7e0))
        if !tiny {
            fill(path([401,824,462,815,572,823,620,807,554,841,461,813,401,824],closed:true),gold)
        }
        g.restoreGState()
        line(edge,colour(0x14312d),tiny ? 44:48)
        line(orbit(385),colour(0xebc582),tiny ? 18:6)
        line(orbit(431),colour(0x794f2b),tiny ? 0:10)
        if !tiny {
            line(orbit(394),colour(0xac824e),2.7)
            line(orbit(427),colour(0xe9c78e),6)
            for i in 0..<128 {
                let a=CGFloat(i)*CGFloat.pi/64
                let outer:CGFloat=i%4==0 ? 424:416
                let q=CGMutablePath()
                q.move(to:point(512+cos(a)*401,512+sin(a)*401))
                q.addLine(to:point(512+cos(a)*outer,512+sin(a)*outer))
                line(q,colour(0xf7d096,0.9),i%4==0 ? 4:2.8)
            }
            for i in 0..<8 {
                let a=CGFloat(i)*CGFloat.pi/4
                g.saveGState()
                g.translateBy(x:512+cos(a)*410,y:512+sin(a)*410);g.rotate(by:a)
                let k:CGFloat=i%2==0 ? 1:0.61
                g.scaleBy(x:k,y:k)
                let p=CGMutablePath()
                p.addLines(between:[point(-43,0),point(0,-30),point(69,0),point(0,30)])
                p.closeSubpath()
                fill(p,colour(0x965c2a))
                line(p,colour(0xffdfa0),4)
                let half=CGMutablePath()
                half.addLines(between:[point(-40,0),point(0,-28),point(66,0)])
                half.closeSubpath()
                fill(half,colour(0xf8d496))
                g.restoreGState()
            }
        }else {line(orbit(423),colour(0xe9be77),18)}
    }
    func save(_ url:URL) throws {
        let pix=NSBitmapImageRep(cgImage:g.makeImage()!)
        let png=pix.representation(using:.png,properties:[:])!
        try png.write(to:url,options:.atomic)
    }
}
@main
private enum EmblemMaker {
    static func main() throws {
        let url=URL(fileURLWithPath:"build/emblem/AppIcon.iconset",isDirectory:true)
        try FileManager.default.createDirectory(at:url,withIntermediateDirectories:true)
        for base in [16,32,128,256,512] {
            for k in [1,2] {
                let h=Heraldry(size:base*k)
                h.draw()
                try h.save(url.appendingPathComponent("icon_\(base)x\(base)\(k==1 ? "" : "@2x").png"))
            }
        }
    }
}
#endif
