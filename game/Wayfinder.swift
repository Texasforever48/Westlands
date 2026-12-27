import AppKit
import simd

extension Pen {
    // Tapered ink wash under the lettering keeps pale steps and white sails legible.
    func wash(_ radius:CGFloat,_ strength:CGFloat){
        guard let g=CGGradient(colorsSpace:CGColorSpaceCreateDeviceRGB(),colors:[
            pigment(0x11170f,strength).cgColor,pigment(0x131710,strength*0.84).cgColor,pigment(0x17160e,0).cgColor
        ] as CFArray,locations:[0,0.34,1]) else{return}
        ctx.saveGState();ctx.scaleBy(x:radius,y:49)
        ctx.drawRadialGradient(g,startCenter:.zero,startRadius:0,endCenter:.zero,endRadius:1,options:[])
        ctx.restoreGState()
    }
    // A small compass needle remains at the edge when the objective is behind.
    func point(_ f:Frame){
        let j=game.walk
        guard let p=game.activeGoal,!game.interact,j.stage<j.goals.count else{return}
        let s=size, v=f.pv*F(p,1)
        var dx:CGFloat,dy:CGFloat
        if v.w>0 {
            dx=w*CGFloat(v.x/v.w)/2;dy=h*CGFloat(v.y/v.w)/2
        }else {
            let delta=p-j.eye
            let bearing=wrap(atan2(delta.x,-delta.z)-j.yaw)
            dx=bearing>=0 ? w : -w;dy=0
        }
        let limit=min(1,(w/2-52*s)/max(1,abs(dx)),(h/2-135*s)/max(1,abs(dy)))
        let waypoint=p != j.goals[j.stage]
        let x=w/2+dx*limit,y=h/2+dy*limit+(limit>=1 ? (waypoint ? 9:32)*s:0)
        let col=waypoint ? ivory:pigment(0xffd482)
        let D=Int(max(1,hypot(j.eye.x-p.x,j.eye.z-p.z).rounded()))
        place(x,y,s){
            ctx.saveGState()
            ctx.setShadow(offset:.zero,blur:3.7,color:Color.black.cgColor)
            ellipse(0,0,11.1,pigment(0x25190f,0.92),2.6)
            ellipse(0,0,11.1,col,1.26)
            spark(0,0,11.8,pigment(0x271b12),0.84)
            spark(0,0,9.7,col,0.79)
            place(0,0,angle:limit<1 ? atan2(dy,dx):-.pi/2){
                for d:CGFloat in [1,-1]{
                    rule(13,7*d,23,0,col,1.47)
                    rule(17,0,24,0,col,1)
                }
            }
            ctx.restoreGState()
            write((waypoint ? game.language.text("Via  "):"")+String(D)+" m",0,limit<1 ? -27:27,15,ivory,0.5,0.21,waypoint ? .title:.caps,shadow:true)
        }
    }
    func play(_ f:Frame,captured:Bool){
        let s=size,site=game.region
        let t=game.elapsed
        let fade=CGFloat(1-ease((t-7.1)/1.46))
        let intro=CGFloat(1-ease((t-10.65)/1.35))
        let edge=44*s
        if game.aboard || game.inFlight || game.vision != nil {
            write("G  Destinations",w-edge,74*s,16*s,gilt,1,0.91*s,.title,shadow:true)
        }
        if game.aboard || game.vision != nil {
            shadowEdge(NSRect(x:0,y:0,width:w,height:s*143),false,0.58)
            if let time=game.sailing {
                let a=max(min(ease((time-1)/1.8),1-ease((time-5)/1.7)),min(ease((time-35.5)/1.3),1-ease((time-41)/1.25)))
                if a>0{compose(CGFloat(a)){
                    write(time<20 ? "Into the West":"The Far Shore",w/2,h*0.761,43*s,ivory,0.5,16*s,.initial,shadow:true)
                    blossom(w/2,h*0.761-49*s,249*s)
                }}
                write("C  Camera         E  Return to port",w-edge,41*s,16*s,ivory,1,1*s,.title,shadow:true)
            }else if let v=game.vision {
                let label=["The Seeing-stone","The Grey Havens","Rivendell","Isengard"][v<2 ? 0:v<9 ? 1:v<16 ? 2:3]
                write(game.language.text("Vision   ·   ")+game.language.text(label),edge,45*s,20*s,gilt,0,2*s,.title,shadow:true)
                write("E  Return to the tower",w-edge,41*s,16*s,ivory,1,1*s,.title,shadow:true)
            }
        }else if game.inFlight{
            shadowEdge(NSRect(x:0,y:0,width:w,height:s*151),false,0.71)
            write(game.language.text("Flight   ·   ")+game.language.text(skies[game.weather]),edge,44*s,20*s,gilt,0,1.5*s,.title,shadow:true)
            write("Q  Descend      E  Rise      Scroll  Zoom      P  Photo      C  Return",w-edge,44*s,16*s,ivory,1,0.92*s,.title,shadow:true)
        }else{
            let stage=game.walk.stage
            let amount=CGFloat(ease(game.promptLife))
            let weight:CGFloat = 0.66+amount*0.16
            shadowEdge(NSRect(x:0,y:0,width:w,height:s*178),false,weight)
            if fade>0{
                shadowEdge(NSRect(x:0,y:h-s*140,width:w,height:s*140),false,0.44*fade,true)
                compose(fade){
                    place(edge,h-64*s,s){
                        ctx.saveGState()
                        ctx.setShadow(offset:.zero,blur:4,color:pigment(0x131204,0.98).cgColor)
                        mark("Mark"+site.meshName,25,0,62,62)
                        ctx.restoreGState()
                        write(site.title,75,10,28,ivory,0,4.7,.initial,shadow:true)
                        write(game.english ? site.captionInk.uppercased() : site.caption,76,-16,12,gilt,0,2.76,.caps,shadow:true)
                    }
                }
            }
            point(f)
            place(edge,52*s,s){
                if stage<4 {
                    let storyWidth=write(site.story,0,32,17,gilt,0,2.9,.title,shadow:true)
                    place(storyWidth+65,32,0.78){milestones(0,0,stage)}
                    write(game.walk.objective,0,0,20.7,ivory,0,0.85,.title,shadow:true,limit:min(602,w/s*0.54))
                }else{
                    write(site.endTitle,0,3,20,gilt,0,2.47,.title,shadow:true)
                }
            }
            compose(amount){
                let name=game.previousPrompt
                place(w/2,0.232*h-5*s*(1-amount),s){
                    let half=CGFloat(game.language.text(name).count)*(game.english ? 5.3:10.65)
                    wash(max(190,half+114),0.72)
                    ctx.saveGState()
                    ctx.setShadow(offset:.zero,blur:4,color:Color.black.cgColor)
                    for side:CGFloat in [-1,1]{penStroke(side*(half+41),0,side*57,ivory)}
                    seal(-half,0,18)
                    ctx.setFillColor(cinnabar.cgColor)
                    ctx.fillEllipse(in:NSRect(x:-half-12,y:-12,width:24,height:24))
                    ctx.restoreGState()
                    write("E",-half,-1.4,20,ivory,0.5,0,.caps)
                    write(name,29,0,20,ivory,0.5,1.3,.title,shadow:true,limit:2*half)
                }
            }
            if intro>0 || !captured {
                compose(captured ? intro:1){
                    write(captured ? "W A S D  Walk      Mouse  Look":"W A S D  Walk      Click to look around",w-edge,80*s,15.5*s,ivory,1,0.6*s,.title,shadow:true)
                }
            }
            write("G  Destinations      Esc  Journal",w-edge,48*s,16*s,gilt,1,0.91*s,.title,shadow:true)
        }
        if game.msgTime>0 {
            let opacity=game.reduceMotion ? 1:CGFloat(min(ease(game.msgTime*2.17),ease((game.messageLife-game.msgTime)*6)))
            compose(opacity){
                place(w/2,h-64*s,s) {
                    wash(max(203,CGFloat(game.language.text(game.message).count)*(game.english ? 7:15)),0.61)
                    write(game.message,0,0,19,ivory,0.5,1.35,.title,shadow:true)
                    blossom(0,-24,154)
                }
            }
        }
    }
}
