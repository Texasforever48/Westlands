import AppKit

extension Pen {
    var scribe:CGFloat{ min((w-spine)/826,h/800) }
    var guideArea:NSRect {
        NSRect(x:w-183*scribe,y:16*scribe,width:163*scribe,height:61*scribe)
    }
    func rowY(_ i:Int)->CGFloat {
        if game.confirm{return -38-67*CGFloat(i)}
        return [103,41,-6,-53,-100,-147,-209,-261][i]
    }
    func menuRect(_ i:Int)->NSRect {
        let s=bindingScale
        return NSRect(x:spine*0.5-167*s,y:h/2+(rowY(i)-22.8)*s,width:334*s,height:45.6*s)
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
                write("旅人须知",0,182,34,umber,0.5,8,.initial)
                for side:CGFloat in [-1,1]{penStroke(115*side,182,94*side,cinnabar)}
                write("A TRAVELLER’S GUIDE",0,139,14,cinnabar,0.5,3.4,.caps)
                let entries=[("行走","W A S D"),("快跑","Shift"),("转动视角","鼠标 / 方向键"),("拉近与拉远","滚轮"),("与物件互动","E"),("打开地图","G"),("直达三地","1   2   3"),("切换光景","Tab"),("环境声","M"),("航拍与返回","C"),("降低与升高","Q  /  E"),("回到起点","R"),("藏起界面","H"),("拍照","P"),("切换全屏","F"),("暂停与返回","Esc")]
                rule(0,84,0,-239,col,0.8)
                for (i,pair) in entries.enumerated(){
                    let x:CGFloat=i<8 ? -329:37
                    let y=CGFloat(82-45*(i%8))
                    write(pair.0,x,y,19,umber,0,1,.title)
                    write(pair.1,x+291,y,19,cinnabar,1,0.5,pair.1.last?.isASCII==true ? .caps:.title)
                    if i%8 != 7{rule(x,y-21,x+291,y-21,col.withAlphaComponent(0.34),0.73)}
                }
                write("V 打开图志上卷，B 直达远行下卷。按回车选景，Tab 换卷。",0,-298,16,umber,0.5,1,.text)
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
            penStroke(d*100,y,d*67,gilt)
            spark(d*91,y,5,gilt,0.72)
        }
    }
    func menu(_ focus:Bool=true){
        let site=game.region,s=scribe
        place(spine/2,h/2,bindingScale){
            mark("Mark"+site.meshName,0,284,127,127)
            write(site.title,0,186,37,ivory,0.5,6,.initial)
            write(site.caption,0,149,14,gilt,0.5,4.2,.caps)
            if game.confirm{
                blossom(0,98,224)
                write("从头开始？",0,52,26,ivory,0.5,2,.title)
                write("此地的任务与位置将被重置。",0,8,16,vellum,0.5,0.7)
            }else{
                for y:CGFloat in [73,-178] {
                    rule(-90,y,90,y,dimGold.withAlphaComponent(0.5),0.8)
                    spark(0,y,5,gilt)
                }
            }
            let values=["",skies[game.weather],game.mute ? "关":"开",["低","中","高"][game.sensitivity]]
            for (i,title) in game.rows.enumerated(){
                let y=rowY(i)
                let sel=i==game.menuRow
                let col=sel ? ivory:pigment(0xe2d5b5)
                if sel && focus {pauseFocus(y)}
                if !game.confirm && (1...3).contains(i){
                    write(title,-74,y,sel ? 21:19,col,0,1.4,.title)
                    write(values[i],52,y,19,gilt,0.5,1.4,.title)
                    for d:CGFloat in [-1,1]{
                        let x=52+d*31
                        for v:CGFloat in [-1,1] {rule(x, y, x-4*d,y+v*4.5,sel ? ivory:dimGold,1.15)}
                    }
                }else{
                    write(title,0,y,sel ? 23:20,col,0.5,sel ? 2.4:1.7,.title)
                }
            }
            blossom(0,-309,227)
            write("↑ ↓   选择      ↵   确认",0,-349,15.5,gilt,0.5,0.62,.title)
        }
        if !game.guide {
            place(mapMid,0,s){
                blossom(0,215,238)
                let text=game.aboard ? "西渡":game.vision != nil ? "远见":game.walk.stage==4 ? site.endTitle:site.story
                write(text,0,166,35,ivory,0.5,7,.initial,shadow:true)
                let line=game.aboard ? "按 C 切换镜头，按 E 返回港口":game.vision != nil ? "按 E 回到塔心":game.inFlight ? "按 Q 下降，按 E 上升，再按 C 返回原处":game.walk.stage==4 ? "旅程已毕，可在此自由漫游":game.walk.objective
                write(line,0,114,21,ivory,0.5,1.5,.title,shadow:true)
            }
        }
        vistaLink(false)
        let c=game.guide ? umber:gilt
        write("Esc   返回",spine+50*s,guideArea.midY,16*s,c,0,1*s,.title,shadow:!game.guide)
        if !game.confirm {write(game.guide ? "Tab   合上手札":"Tab   操作指南",guideArea.midX,guideArea.midY,16*s,c,0.5,1*s,.title,shadow:!game.guide)}
    }
}
