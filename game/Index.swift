import AppKit

extension Pen {
    private func plateY(_ index:Int)->CGFloat{
        216-193*CGFloat((index%12)/4)-36*CGFloat(index%4)
    }
    func plateArea(_ i:Int)->NSRect{
        let s=bindingScale
        return NSRect(x:spine/2-166*s,y:h/2+(plateY(i)-18)*s,width:332*s,height:36*s)
    }
    var volumeStart:Int {((game.tour?.page ?? 0)/12)*12}
    func plateAt(_ p:NSPoint)->Int?{
        (volumeStart..<(volumeStart+12)).first{plateArea($0).contains(p)}
    }
    func volumeRect(_ n:Int)->NSRect{
        let s=bindingScale,mid=spine/2+(n==0 ? -68.0:68.0)*s
        return NSRect(x:mid-61*s,y:h/2+281*s,width:122*s,height:46*s)
    }
    func volumeAt(_ p:NSPoint)->Int?{(0...1).first{volumeRect($0).contains(p)}}
    var printArea:NSRect{
        let s=scribe
        return NSRect(x:mapMid-361*s,y:h/2-153*s,width:722*s,height:406.125*s)
    }
    var closeIndex:NSRect{
        let s=scribe
        return NSRect(x:mapMid-85*s,y: h/2-377*s,width:170*s,height:52*s)
    }
    func contents(_ v:VistaTour){
        let s=scribe
        let sheet=NSRect(x:spine,y:0,width:w-spine,height:h)
        fill(sheet,vellum)
        mark("paper",mapMid,h/2,sheet.width,h,1,true)
        bind()
        for t:CGFloat in [13,17]{
            ctx.setStrokeColor(pigment(0x664123,0.65).cgColor)
            ctx.setLineWidth(s*(t==13 ? 1.1:0.7))
            ctx.stroke(sheet.insetBy(dx:t*s,dy:t*s))
        }
        place(spine/2,h/2,bindingScale){
            write("山河图志",0,351,32,ivory,0.5,6,.initial)
            let volume=volumeStart/12
            for i in 0...1{
                let x:CGFloat=i==0 ? -68:68
                write(i==0 ? "上卷  故地":"下卷  远行",x,304,17.5,i==volume ? ivory:dimGold,0.5,1.1,.title)
                if i==volume{
                    rule(x-45,286,x+45,286,gilt,0.74)
                    spark(x,286,4.2,gilt)
                }
            }
            spark(0,304,6,dimGold)
            for j in 0..<3{
                let y=plateY(4*j)+41
                let heading=volume==0 ? Region.allCases[j].title:Road.itineraries[j]
                write(heading,0,y,21,gilt,0.5,4.2,.initial)
                let length=CGFloat(heading.count)*13+17
                for dir:CGFloat in [-1,1] {
                    rule(dir*length,y,dir*137,y,dimGold.withAlphaComponent(0.65),0.85)
                    spark(dir*length,y,4.5,gilt)
                }
            }
            for i in volumeStart..<volumeStart+12{
                let plate=Vista.all[i]
                let y=plateY(i),chosen=i==v.page
                let color=chosen ? ivory:vellum
                if chosen {
                    let jump=abs(v.previous-v.page)
                    let turn=CGFloat(ease(v.ink))
                    let travel=jump==1 && v.previous/12==volume ? (1-turn)*(plateY(v.previous)-y):0
                    spark(-146,y+travel,8,gilt,0.88)
                    penStroke(100,y+travel,43+12*turn,gilt)
                }
                write(String(format:"%02d",i+1),-105,y,16.5,chosen ? gilt:dimGold,0.5,1.1,.caps)
                write(plate.title,-68,y,chosen ? 21:19.5,color,0,1.9,chosen ? .initial:.text)
            }
            blossom(0,-317,191)
            write("Tab  换卷     ↑ ↓  择景     ↵  前往",0,-356,15.5,gilt,0.5,0.4,.title)
        }
        let area=printArea
        fill(area,forest)
        for edge:CGFloat in [2.5,6] {
            ctx.setLineWidth(s*(edge>4 ? 1.6:0.65))
            ctx.setStrokeColor(pigment(0x6c5234,0.91).cgColor)
            ctx.stroke(area.insetBy(dx:-edge*s,dy:-edge*s))
        }
        let t=CGFloat(ease(v.ink))
        func printAt(_ i:Int,_ strength:CGFloat){
            mark(String(format:"View%02d",i+1),area.midX,area.midY,area.width,area.height,strength)
        }
        if t<1 { printAt(v.previous,1) }
        printAt(v.page,t)
        let plate=Vista.all[v.page]
        place(mapMid,h/2,s){
            let line=CGFloat(plate.title.count)*19+15
            for d:CGFloat in [-1,1] {penStroke(line*d,312,d*86,cinnabar)}
            write(plate.title,0,312,32,umber,0.5,5.3,.initial)
            write(plate.caption,0,-196,25,cinnabar,0.5,0.35,.italic)
            write(plate.note,0,-248,20,umber,0.5,1.12,.text)
            rule(-114,-301,114,-301,umber.withAlphaComponent(0.44),0.92)
            spark(0,-301,7,cinnabar,0.91)
            write("Esc    合上目录",0,-350,16.5,umber,0.5,1.1,.title)
            if let r=plate.road{write(r.country,322,-350,16.5,cinnabar,1,2.2,.title)}
        }
    }
}
