import AppKit

extension Region {
    var chapterNote:String {
        ["The White Ship waits at the quay.","Read until the stars come out.","Stars stir in the depths of the stone."][rawValue]
    }
    var captionInk:String { ["Mithlond","Imladris","Isengard"][rawValue] }
}

extension Pen {
    // One cloth binding and one page, with a shared physical coordinate system
    // for hit-testing and lettering. All folio coordinates originate at the foot.
    var spine:CGFloat {Self.width(CGSize(width:w,height:h),map:game.destinationsOpen)}
    static func width(_ sz:CGSize,map:Bool)->CGFloat {
        let w=sz.width,h=sz.height
        let desired=map ? w*0.31:w*0.365
        return min(w*0.438,max(min(w*0.338,h*0.499),min(desired,h*0.68)))
    }
    var bindingScale:CGFloat { min(h/840,spine/430) }
    var mapMid:CGFloat {(w+spine)/2}
    func bind() {
        let s=bindingScale
        fill(NSRect(x:0,y:0,width:spine,height:h),forest)
        mark("velvet",spine/2,h/2,spine,h,1,true)
        for side:CGFloat in [1,-1]{
            for vertical:CGFloat in [1,-1]{
                place(side==1 ? 0:spine,vertical==1 ? h:0,s){
                    ctx.scaleBy(x:side,y:vertical)
                    mark("corner",94,-94,167,167,0.97)
                }
            }
            let a=side==1 ? 0:spine
            let b=side==1 ? 0:h
            for pad:CGFloat in [12,16] {
                let p=pad*s;let color=gilt.withAlphaComponent(pad==12 ? 0.65:0.36)
                rule(a+p*side,19*s,a+p*side,h-19*s,color,s*(pad==12 ? 1:0.7))
                rule(19*s,b+p*side,spine-19*s,b+p*side,color,0.81*s)
            }
        }
        rule(spine-3*s,0,spine-3*s,h,pigment(0x7e6337),1.2*s)
        rule(spine-1.5*s,0,spine-1.5*s,h,pigment(0xdbc08c),1.2*s)
        shadowEdge(NSRect(x:spine,y:0,width:s*25,height:h),true,0.33)
    }
    func pageBase(){
        if game.destinationsOpen {destinationSheet()}
        else{pauseScene()}
        bind()
    }
    func inscription(){
        if game.destinationsOpen {destinationFocus()}else{menu()}
    }
    func seal(_ x:CGFloat,_ y:CGFloat,_ r:CGFloat){
        place(x,y,r/17){
            let path=NSBezierPath()
            for i in 0..<96{
                let theta=CGFloat(i)*CGFloat.pi/48
                let rad=17.6+0.72*sin(5*theta)+0.52*sin(9*theta)+0.33*cos(13*theta)
                let pt=NSPoint(x:cos(theta)*rad,y:sin(theta)*rad)
                if i==0{path.move(to:pt)}else{path.line(to:pt)}
            }
            path.close()
            ctx.saveGState()
            ctx.setShadow(offset:CGSize(width:0.7,height:-1.9),blur:2,color:pigment(0x44301e,0.72).cgColor)
            cinnabar.setFill();path.fill()
            ctx.restoreGState()
            ellipse(0,0,14,pigment(0xf1b577),0.85)
            ellipse(0,0,12.3,pigment(0x582311),0.8)
            spark(0,0,10,ivory,0.82)
        }
    }
    // An ogee window with a stepped double moulding.
    func lancet(_ a:CGFloat,_ b:CGFloat)->NSBezierPath {
        let p=NSBezierPath()
        p.move(to:CGPoint(x:-a,y:-b+24))
        p.curve(to:CGPoint(x:0,y:b),controlPoint1:CGPoint(x:-a*1.03,y:b*0.84),controlPoint2:CGPoint(x:-a*0.68,y:b*0.48))
        p.curve(to:CGPoint(x:a,y:-b+24),controlPoint1:CGPoint(x:a*0.68,y:b*0.48),controlPoint2:CGPoint(x:a*1.03,y:b*0.84))
        p.curve(to:CGPoint(x:-a,y:-b+24),controlPoint1:CGPoint(x:a*0.54,y:-b-8),controlPoint2:CGPoint(x:-a*0.54,y:-b-8))
        p.close();return p
    }
    func milestones(_ x:CGFloat,_ y:CGFloat,_ stage:Int){
        place(x,y){
            for i in 0..<4 {
                let a=CGFloat(i)*34-51
                if i != 3{rule(a+10,0,a+24,0,dimGold,0.72)}
                if i<stage{spark(a,0,9.3,ivory,0.82)}
                else {ellipse(a,0,4.73,dimGold,1.23)}
            }
        }
    }
}
