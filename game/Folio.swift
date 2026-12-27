import AppKit

extension Region {
    var leafNumber:String { ["I","II","III"][rawValue] }
    var chapterNote:String {
        ["The White Ship waits at the quay.","Read until the stars come out.","Stars stir in the depths of the stone."][rawValue]
    }
    var captionInk:String { ["Mithlond","Imladris","Isengard"][rawValue] }
}

extension Pen {
    // One cloth binding and one page, with a shared physical coordinate system
    // for hit-testing and lettering. All folio coordinates originate at the foot.
    var spine:CGFloat {Self.width(CGSize(width:w,height:h),map:game.mapOpen)}
    static func width(_ sz:CGSize,map:Bool)->CGFloat {
        let w=sz.width,h=sz.height
        let desired=map ? w*0.308:w*0.365
        return min(w*0.438,max(min(w*0.338,h*0.499),min(desired,h*0.68)))
    }
    var bindingScale:CGFloat { min(h/840,spine/430) }
    var mapScale:CGFloat {min((w-spine)/990,h/820)}
    var mapMid:CGFloat {(w+spine)/2}
    func leafPoint(_ x:CGFloat,_ y:CGFloat)->CGPoint {
        CGPoint(x:mapMid+(x-510)*mapScale,y:h/2+(420-y)*mapScale)
    }
    func pin(_ r:Region)->CGPoint {
        switch r {
        case .havens:return leafPoint(214,304)
        case .valley:return leafPoint(675,244)
        case .tower:return leafPoint(688,602)
        }
    }
    func travelRect(_ i:Int)->NSRect {
        let p=pin(Region(rawValue:i)!),s=mapScale
        return NSRect(x:p.x-109*s,y:p.y-136*s,width:218*s,height:226*s)
    }
    func mapAt(_ p:NSPoint)->Int?{Region.allCases.indices.first{travelRect($0).contains(p)}}
    var mapGo:NSRect {NSRect(x:spine*0.155,y:h/2-314*bindingScale,width:spine*0.69,height:64*bindingScale)}
    var returnArea:NSRect{
        let s=mapScale
        return NSRect(x:min(w-170*s,mapMid+349*s),y:max(17*s,h/2-397*s),width:136*s,height:52*s)
    }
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
        if game.mapOpen {cartography()}
        else{pauseScene()}
        bind()
    }
    func inscription(){
        if game.mapOpen {atlas()}else{menu()}
    }
    func cartography(){
        let s=mapScale
        let paper=NSRect(x:spine,y:0,width:w-spine,height:h)
        ctx.saveGState()
        ctx.clip(to:paper)
        // Match the inactive margins to the sheet on ultrawide displays.
        if paper.width>1840*s || h>1320*s {mark("paper",mapMid,h/2,paper.width,h,1,true)}
        mark("Westlands",mapMid,h/2,1840*s,1320*s,1)
        ctx.restoreGState()
        let sepia=pigment(0x60402b,0.8)
        for pad:CGFloat in [12,16]{
            let v=pad*s
            ctx.setStrokeColor(sepia.cgColor);ctx.setLineWidth((pad==12 ? 1.5:0.6)*s)
            ctx.stroke(NSRect(x:spine+v,y:v,width:w-spine-2*v,height:h-2*v))
        }
        for y in [14*s,h-14*s]{
            for x in [spine+14*s,w-14*s]{ spark(x,y,10*s,umber) }
        }
        func label(_ text:String,_ x:CGFloat,_ y:CGFloat,_ sz:CGFloat,_ col:Color=sepia,_ theta:CGFloat=0,_ track:CGFloat=1.3) {
            let p=leafPoint(x,y)
            place(p.x,p.y,s,angle:theta){
                write(text,0,0,sz,col,0.5,track,.italic)
            }
        }
        let p=leafPoint(437,106)
        place(p.x,p.y,s){
            write("The Westlands",0,10,36,umber,0.5,10,.initial,limit:206)
            write(game.english ? "MIDDLE-EARTH":"THE WESTLANDS",0,-27,14,sepia,0.5,3.1,.caps)
            for d:CGFloat in [1,-1]{
                rule(d*119,10,d*158,10,sepia,0.96)
                spark(d*115,10,6,cinnabar,0.83)
            }
        }
        label("E R I A D O R",410,201,20,pigment(0x724224,0.85),0.12,2.7)
        label("The Shire",332,271,17,sepia,0.057,0.36)
        label("Bree",450,337,15,sepia,0.057,0.55)
        label("Ered Luin",280,84,14,sepia,-1.15,1.3)
        label("M I S T Y    M O U N T A I N S",862,326,14.4,pigment(0x593d2e),1.305,0.97)
        label("Fangorn",860,630,16,sepia,0.18)
        label("R O H A N",858,696,17,sepia,0.12,1.68)
        label("Enedwaith",530,558,19,sepia,0.38)
        label("Belegaer",108,530,19.5,pigment(0x2a4843,0.9),-0.28,3.45)
        label("Gwathló",446,487,15,pigment(0x37544a),0.76,1.1)
        let pc=leafPoint(168,673)
        place(pc.x,pc.y,s){
            for (name,x,y) in [("N",0,102),("W",-90,0),("E",90,0),("S",0,-88)]{
                write(name,CGFloat(x),CGFloat(y),name=="N" ? 16:12.5,umber,0.5,0,.caps)
            }
        }
        for r in Region.allCases{
            let p=pin(r)
            place(p.x,p.y,s){
                let a:CGFloat=r == .tower ? 184:174
                mark("City"+r.meshName,0,4,a,a*5/6)
            }
        }
        vistaLink(true)
        let mid=returnArea
        write("Esc  Back",mid.midX,mid.midY,18*s,umber,0.5,1,.title)
    }
    func legend(_ r:Region,_ chosen:Bool){
        let s=mapScale, p=pin(r)
        place(p.x,p.y,s){
            let col=chosen ? cinnabar:umber

            let font:CGFloat=chosen ? 30:26
            let y:CGFloat = -85
            ctx.saveGState()
            ctx.setShadow(offset:.zero,blur:3.0*s,color:pigment(0xffefcf,0.99).cgColor)
            let x=write(r.title,0,y,font,col,0.5,3.5,.initial,limit:210)/2+17
            write(r.captionInk,0,y-27,18,col,0.5,0.9,.italic)
            ctx.restoreGState()
            if chosen{
                for side:CGFloat in [-1,1]{
                    penStroke(x*side,y,side*33,cinnabar)
                }
                // A lodestar set in a little lacquer seal, raised above the city.
                seal(0,r == .tower ? 95:89,17)
            }else if r==game.region{
                spark(0,88,12,cinnabar,0.79)
            }
        }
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
    func atlas(){
        let site=Region(rawValue:game.card)!
        let stage=game.cleared(site)
        for r in Region.allCases {legend(r,r==site)}
        place(spine/2,h/2,bindingScale){
            write("The Traveller’s Journal",0,343,19,gilt,0.5,6,.title)
            place(0,165){
                ctx.saveGState()
                lancet(126,132).addClip()
                mark(site.meshName,0,0,254,267,1,true)
                ctx.restoreGState()
                for n:CGFloat in [0,4,9]{
                    let border=lancet(126+n,132+n)
                    (n==4 ? dimGold:gilt).setStroke()
                    border.lineWidth=n==9 ? 1.7:0.93;border.stroke()
                }
                for side:CGFloat in [-1,1]{
                    spark(136*side,-80,7,gilt)
                    spark(137*side,-98,3,ivory)
                }
                spark(0,143,14,ivory,0.62)
            }
            blossom(0,23,258)
            write(site.title,0,-30,42,ivory,0.5,7,.initial,limit:362)
            write(game.english ? site.captionInk.uppercased() : site.caption,0,-73,15,gilt,0.5,4.65,.caps)
            write(site.chapterNote,0,-121,19,vellum,0.5,0.5,.text,limit:343)
            write(site.story,0,-178,20,gilt,0.5,4,.title,limit:330)
            milestones(0,-212,stage)
            let label=site==game.region ? "Continue" : stage>0 ? "Return":"Travel"
            for d:CGFloat in [-1,1]{penStroke(76*d,-280,65*d,gilt)}
            write(label,0,-280,23,ivory,0.5,4,.title)
            write("←  →  Choose      ↵  Travel",0,-346,15.8,gilt,0.5,0.54,.title)
        }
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
