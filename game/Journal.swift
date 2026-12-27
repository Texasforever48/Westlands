import AppKit

extension Pen {
    var scribe:CGFloat{ min((w-spine)/826,h/800) }
    var valueX:CGFloat { 63 }
    var guideArea:NSRect {
        NSRect(x:w-183*scribe,y:16*scribe,width:163*scribe,height:61*scribe)
    }
    func rowY(_ i:Int)->CGFloat {
        if game.confirm{return -38-67*CGFloat(i)}
        return [107,54,12,-30,-72,-114,-156,-210,-257][i]
    }
    func menuRect(_ i:Int)->NSRect {
        let s=bindingScale
        return NSRect(x:spine*0.5-167*s,y:h/2+(rowY(i)-20.7)*s,width:334*s,height:41.4*s)
    }
    func menuAt(_ p:NSPoint)->Int?{game.rows.indices.first{menuRect($0).contains(p)}}
    func pauseScene(){
        let s=scribe
        let rect=NSRect(x:spine,y:0,width:w-spine,height:h)
        if game.guide {
            // A second, printed leaf folds over the frozen view.
            fill(rect,vellum)
            mark("paper",rect.midX,h/2,rect.width,h,1,true)
            let col=pigment(0x644c2d,0.81)
            for pad:CGFloat in [14,18]{
                ctx.setStrokeColor(col.cgColor);ctx.setLineWidth((pad==14 ? 1.3:0.7)*s)
                ctx.stroke(rect.insetBy(dx:pad*s,dy:pad*s))
            }
            place(rect.midX,h/2,s){
                mark("City"+game.region.meshName,0,280,166,139)
                let guideWidth=write("A Traveller’s Guide",0,182,34,umber,0.5,8,.initial)
                for side:CGFloat in [-1,1]{penStroke((guideWidth/2+22)*side,182,94*side,cinnabar)}
                write(game.english ? "KEYS AND CONTROLS":"A TRAVELLER’S GUIDE",0,139,14,cinnabar,0.5,3.4,.caps)
                let entries=[("Walk","W A S D"),("Run","Shift"),("Look around","Mouse / Arrows"),("Zoom","Scroll"),("Interact","E"),("Map","G"),("Quick travel","1   2   3"),("Change weather","Tab"),("Ambience","M"),("Toggle flight","C"),("Descend / Rise","Q  /  E"),("Return to start","R"),("Hide interface","H"),("Photograph","P"),("Full Screen","F"),("Pause / Back","Esc")]
                rule(0,84,0,-239,col,0.8)
                for (i,pair) in entries.enumerated(){
                    let x:CGFloat=i<8 ? -329:37
                    let y=CGFloat(82-45*(i%8))
                    write(pair.0,x,y,19,umber,0,1,.title)
                    write(pair.1,x+291,y,19,cinnabar,1,0.5,pair.1=="Mouse / Arrows" || pair.1=="Scroll" ? .title:.caps)
                    if i%8 != 7{rule(x,y-21,x+291,y-21,col.withAlphaComponent(0.34),0.73)}
                }
                write("V opens the first volume, B the second. Press Return for the index and Tab to change volumes.",0,-298,17,umber,0.5,1,.text,limit:710)
            }
        }else{
            // No frosted overlay. Leave the live view completely exposed above
            // the caption, with only a photographic burn at the foot of the shot.
            shadowEdge(NSRect(x:spine,y:0,width:w-spine,height:352*s),false,0.91)
            shadowEdge(NSRect(x:spine,y:0,width:w-spine,height:230*s),false,0.57)
        }
    }
    func pauseFocus(_ y:CGFloat) {
        for d:CGFloat in [-1,1] {
            penStroke(d*135,y,d*49,gilt)
            spark(d*127,y,5,gilt,0.72)
        }
    }
    func menu(_ focus:Bool=true){
        let site=game.region,s=scribe
        place(spine/2,h/2,bindingScale){
            mark("Mark"+site.meshName,0,284,127,127)
            write(site.title,0,186,37,ivory,0.5,6,.initial)
            write(game.english ? site.captionInk.uppercased():site.caption,0,149,14,gilt,0.5,4.2,.caps)
            if game.confirm{
                blossom(0,98,224)
                write("Begin again?",0,52,26,ivory,0.5,2,.title)
                write("Your progress here will be lost.",0,8,16,vellum,0.5,0.7)
            }else{
                for y:CGFloat in [81,-183] {
                    rule(-90,y,90,y,dimGold.withAlphaComponent(0.5),0.8)
                    spark(0,y,5,gilt)
                }
            }
            let values=["",skies[game.weather],game.mute ? "Off":"On",["Low","Medium","High"][game.sensitivity],game.english ? "English" : "Simplified Chinese"]
            for (i,title) in game.rows.enumerated(){
                let y=rowY(i)
                let sel=i==game.menuRow
                let col=sel ? ivory:pigment(0xe2d5b5)
                if sel && focus {pauseFocus(y)}
                if game.adjustable(i){
                    write(title,-110,y,sel ? 21:19,col,0,1.4,.title,limit:110)
                    write(values[i],valueX,y,19,gilt,0.5,1.4,.title,limit:84)
                    for d:CGFloat in [-1,1]{
                        let x=valueX+d*52
                        for v:CGFloat in [-1,1] {rule(x, y, x-4*d,y+v*4.5,sel ? ivory:dimGold,1.15)}
                    }
                }else{
                    write(title,0,y,sel ? 23:20,col,0.5,sel ? 2.4:1.7,.title,limit:220)
                }
            }
            blossom(0,-309,227)
            write("↑ ↓   Choose      ← →   Change      ↵   Select",0,-349,15.5,gilt,0.5,0.62,.title,limit:298)
        }
        if !game.guide {
            place(mapMid,0,s){
                blossom(0,215,238)
                let text=game.aboard ? "Into the West":game.vision != nil ? "The Vision":game.walk.stage==4 ? site.endTitle:site.story
                write(text,0,166,35,ivory,0.5,7,.initial,shadow:true)
                let line=game.aboard ? "Press C to change the view or E to return to the harbour.":game.vision != nil ? "Press E to return to the tower.":game.inFlight ? "Use Q to descend, E to rise and C to return.":game.walk.stage==4 ? "The road is yours to wander.":game.walk.objective
                write(line,0,114,21,ivory,0.5,1.5,.title,shadow:true,limit:740)
            }
        }
        vistaLink(false)
        let c=game.guide ? umber:gilt
        write("Esc   Back",spine+50*s,guideArea.midY,16*s,c,0,1*s,.title,shadow:!game.guide)
        if !game.confirm {write(game.guide ? "Tab   Close Guide":"Tab   Controls",guideArea.midX,guideArea.midY,16*s,c,0.5,1*s,.title,shadow:!game.guide)}
    }
}
