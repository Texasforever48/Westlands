import AppKit
import simd

typealias Color = NSColor
func pigment(_ hex: Int, _ alpha: CGFloat = 1) -> Color {
    Color(srgbRed: CGFloat(hex >> 16 & 255)/255, green: CGFloat(hex >> 8 & 255)/255,
          blue: CGFloat(hex & 255)/255, alpha: alpha)
}
let gilt = pigment(0xe3c284), ivory = pigment(0xfff2cf), vellum = pigment(0xe8d4ac)
let dimGold = pigment(0xbda777), forest = pigment(0x102b29), umber = pigment(0x382519)
let cinnabar = pigment(0x892e1c)
enum Letter {
    case title, text, caps, key, italic, arrow, initial
    func font(_ size: CGFloat, english: Bool) -> NSFont {
        let name:String
        switch self {
        case .title: name=english ? "Baskerville-SemiBold" : "SongtiSC-Bold"
        case .initial: name=english ? "HoeflerText-Regular" : "SongtiSC-Black"
        case .text: name=english ? "Baskerville" : "SongtiSC-Regular"
        case .caps: name="Baskerville-SemiBold"
        case .key: name="HoeflerText-Regular"
        case .italic: name="Baskerville-Italic"
        case .arrow: return .systemFont(ofSize:size,weight:.regular)
        }
        return NSFont(name:name,size:size) ?? NSFont(name:english ? "Palatino-Roman" : "STSong",size:size) ?? NSFont.systemFont(ofSize:size)
    }
}

struct Pen {
    let game:Game
    let w:CGFloat,h:CGFloat
    var size:CGFloat { min(1.54,max(0.78,min(w/1240,h/777))) }
    var ctx:CGContext {NSGraphicsContext.current!.cgContext}
    init(_ game:Game,_ bounds:CGSize){self.game=game;w=bounds.width;h=bounds.height}
    static let prints:[String:NSImage] = {
        var library=[String:NSImage]()
        func load(_ name:String, _ ext:String="png"){
            if let url=Bundle.main.url(forResource:name,withExtension:ext),let im=NSImage(contentsOf:url){
                im.cacheMode = .always
                library[name]=im
            }
        }
        for i in Vista.all.indices {load(String(format:"View%02d",i+1),"jpg")}
        load("corner");load("ornament");load("paper","jpg");load("velvet","jpg");load("Westlands","jpg")
        for r in Region.allCases{
            load(r.meshName,"jpg");load("Mark"+r.meshName);load("City"+r.meshName)
        }
        return library
    }()
    func place(_ x:CGFloat,_ y:CGFloat,_ s:CGFloat=1,angle:CGFloat=0,_ body:()->Void){
        ctx.saveGState()
        ctx.translateBy(x:x,y:y);if angle != 0 {ctx.rotate(by:angle)}
        ctx.scaleBy(x:s,y:s)
        body()
        ctx.restoreGState()
    }
    @discardableResult
    func write(_ text:String,_ x:CGFloat,_ y:CGFloat,_ sz:CGFloat,_ col:Color=ivory,_ align:CGFloat=0.5,_ track:CGFloat=0,_ face:Letter = .text, shadow:Bool=false, limit:CGFloat?=nil) -> CGFloat {
        let f=face.font(sz, english:game.english)
        // Tighten the mixed-case book faces. Keep the spaced Roman capitals.
        let spacing:CGFloat
        switch face {
        case .initial: spacing=0.038
        case .text: spacing=0.006
        case .title: spacing=0.018
        default: spacing=1
        }
        let track=game.english ? min(track,sz*spacing) : track
        var attrs:[NSAttributedString.Key:Any]=[.font:f,.foregroundColor:col,.kern:track,.ligature:1]
        if shadow {
            let shade=NSShadow();shade.shadowColor=pigment(0x0c130e,0.98)
            shade.shadowBlurRadius=3.6;shade.shadowOffset=NSSize(width:0,height:-1)
            attrs[.shadow]=shade
        }
        let s=game.language.text(text) as NSString
        var m=s.size(withAttributes:attrs)
        var kern=track
        if let limit=limit, m.width>limit {
            let scale=limit/m.width
            attrs[.font]=face.font(sz*scale, english:game.english)
            kern*=scale
            attrs[.kern]=kern
            m=s.size(withAttributes:attrs)
        }
        let width=max(0,m.width-kern)
        s.draw(at:NSPoint(x:x-align*width,y:y-m.height*0.5),withAttributes:attrs)
        return width
    }
    func fill(_ r:NSRect,_ c:Color) {
        ctx.setFillColor(c.cgColor);ctx.fill(r)
    }
    func rule(_ x:CGFloat,_ y:CGFloat,_ X:CGFloat,_ Y:CGFloat,_ color:Color,_ t:CGFloat=1) {
        ctx.setStrokeColor(color.cgColor);ctx.setLineWidth(t)
        ctx.move(to:CGPoint(x:x,y:y));ctx.addLine(to:CGPoint(x:X,y:Y));ctx.strokePath()
    }
    func mark(_ name:String,_ x:CGFloat,_ y:CGFloat,_ width:CGFloat,_ height:CGFloat,_ opacity:CGFloat=1,_ cover:Bool=false) {
        guard let img=Self.prints[name] else{return}
        let bounds=NSRect(x:x-width/2,y:y-height/2,width:width,height:height)
        var source=NSRect.zero
        if cover {
            let s=img.size
            let r=max(width/s.width,height/s.height)
            source=NSRect(x:(s.width-width/r)/2,y:(s.height-height/r)/2,width:width/r,height:height/r)
        }
        img.draw(in:bounds,from:source,operation:.sourceOver,fraction:opacity)
    }
    func ellipse(_ x:CGFloat,_ y:CGFloat,_ r:CGFloat,_ col:Color,_ weight:CGFloat=1) {
        ctx.setStrokeColor(col.cgColor);ctx.setLineWidth(weight)
        ctx.strokeEllipse(in:NSRect(x:x-r,y:y-r,width:r*2,height:r*2))
    }
    func spark(_ x:CGFloat,_ y:CGFloat,_ r:CGFloat,_ color:Color=gilt,_ narrow:CGFloat=1){
        let p=NSBezierPath()
        for k in 0..<16 {
            let a=CGFloat(k)*CGFloat.pi/8
            let width=r*(k%4==0 ? 1:(k%2==0 ? 0.56:0.218))
            let pt=NSPoint(x:x+width*cos(a)*narrow,y:y+width*sin(a))
            if k==0{p.move(to:pt)}else{p.line(to:pt)}
        }
        p.close();color.setFill();p.fill()
    }
    func blossom(_ x:CGFloat,_ y:CGFloat,_ span:CGFloat,_ opacity:CGFloat=1){
        mark("ornament",x,y,span,span*180/1300,opacity)
    }
    func compose(_ alpha:CGFloat,_ body:()->Void){
        if alpha<=0{return}
        if alpha>=1 {body();return}
        ctx.saveGState()
        ctx.setAlpha(min(alpha,1));ctx.beginTransparencyLayer(auxiliaryInfo:nil)
        body()
        ctx.endTransparencyLayer();ctx.restoreGState()
    }
    func shadowEdge(_ rect:NSRect,_ horizontal:Bool,_ depth:CGFloat,_ flip:Bool=false){
        NSGradient(starting: pigment(0x050e0f,depth),ending:pigment(0x050e0f,0))?.draw(in:rect,angle:(horizontal ? 0:90)+(flip ? 180:0))
    }
    // Leaves, nib and an open stem. Negative length reflects the pen stroke.
    func penStroke(_ x:CGFloat,_ y:CGFloat,_ length:CGFloat,_ color:Color=gilt) {
        place(x,y){
            ctx.scaleBy(x:length/88,y:1)
            let path=NSBezierPath()
            path.move(to:.zero)
            path.curve(to:NSPoint(x:87,y:0),controlPoint1:NSPoint(x:14,y:6),controlPoint2:NSPoint(x:51,y:0))
            path.curve(to:.zero,controlPoint1:NSPoint(x:49,y:0),controlPoint2:NSPoint(x:6,y:-3))
            path.close();color.setFill();path.fill()
            for side:CGFloat in [-1,1]{
                let leaf=NSBezierPath()
                leaf.move(to:NSPoint(x:8,y:side))
                leaf.curve(to:NSPoint(x:40,y:side*6),controlPoint1:NSPoint(x:18,y:side*9),controlPoint2:NSPoint(x:29,y:side*2))
                leaf.curve(to:NSPoint(x:8,y:side),controlPoint1:NSPoint(x:24,y:side*8),controlPoint2:NSPoint(x:18,y:side*9))
                color.setFill();leaf.fill()
            }
            spark(59,0,3,color)
        }
    }
    func draw(_ f:Frame,captured:Bool){
        if game.paused{pageBase();inscription();return}
        if let v=game.tour{tourHUD(v);return}
        compose(CGFloat(ease(game.visibility))){play(f,captured:captured)}
    }
}
