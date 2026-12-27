import AppKit
import QuartzCore
import AVFoundation

// The gilding and type are rendered at display resolution. Core Animation
// only moves already-drawn leaves while switching a destination or a command.
final class Illumination {
    let root=CALayer()
    private let oldPaper=CALayer(),paper=CALayer(), oldInk=CALayer(), ink=CALayer(), nib=CALayer()
    private(set) var visible=false
    private(set) var moving=false
    private var page=0
    private var language: Language?
    private var state=""
    private var canvas=CGSize.zero
    private var density:CGFloat=0
    private var start:Double = -10,turn:Double = -10,imprint:Double = -10,stroke:Double = -10
    private var opacity:Float=0
    private var origin:CGFloat=0, dest:CGFloat=0
    private var reduced=false
    private var inkCache=[String:CGImage]()
    private var paperSound:AVAudioPlayer?
    private var lastSound:Double = -10
    private var hasAudio:Bool
    init(audio:Bool){
        hasAudio=audio
        root.opacity=0
        root.masksToBounds=true
        root.allowsGroupOpacity=true
        for l in [oldPaper,paper,oldInk,ink,nib] {root.addSublayer(l)}
    }
    func silence(){paperSound?.stop()}
    func turnLeaf(_ muted:Bool){
        if !muted{rustle(CACurrentMediaTime())}
    }
    private func rustle(_ t:Double){
        guard hasAudio,t-lastSound>0.18,NSApp.isActive else{return}
        if paperSound==nil,let url=Bundle.main.url(forResource:"leaf",withExtension:"wav") {
            paperSound=try? AVAudioPlayer(contentsOf:url)
            paperSound?.volume=0.15
        }
        paperSound?.currentTime=0;paperSound?.play();lastSound=t
    }
    private func impression(_ size:CGSize,_ scale:CGFloat,_ draw:()->Void)->CGImage? {
        let width=Int(ceil(size.width*scale)),height=Int(ceil(size.height*scale))
        guard let g=CGContext(data:nil,width:width,height:height,bitsPerComponent:8,bytesPerRow:0,
                              space:CGColorSpace(name:CGColorSpace.sRGB)!,
                              bitmapInfo:CGBitmapInfo.byteOrder32Little.rawValue|CGImageAlphaInfo.premultipliedFirst.rawValue) else{return nil}
        g.scaleBy(x:scale,y:scale)
        g.interpolationQuality = .high
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current=NSGraphicsContext(cgContext:g,flipped:false)
        draw()
        NSGraphicsContext.restoreGraphicsState()
        return g.makeImage()
    }
    // Reversals start at the currently painted position, even during key repeat.
    func sync(_ game:Game,_ bounds:CGSize,_ backing:CGFloat,_ now:Double,reduce:Bool){
        if !game.paused && !moving && !visible{return}
        guard bounds.width>0,bounds.height>0 else{return}
        CATransaction.begin()
        CATransaction.setDisableActions(true)
        defer {CATransaction.commit()}
        if game.mute{silence()}
        reduced=reduce
        let scale=min(backing,sqrt(5_100_000/(bounds.width*bounds.height)))
        let newSize=bounds != canvas || abs(scale-density)>0.001
        let opening=game.paused && !visible
        if game.paused != visible {
            visible=game.paused; start=now;opacity=root.opacity
            if !game.mute && visible {rustle(now)}
            moving=true
        }
        if !visible {
            animate(now)
            return
        }
        let p=Pen(game,bounds)
        let next=game.mapOpen ? 2:game.guide ? 3:1
        let nextState="\(next),\(game.region.rawValue),\(game.menuRow),\(game.card),\(game.weather),\(game.mute),\(game.sensitivity),\(game.confirm)"
        let turning=page != next || language != game.language
        language=game.language
        if opening || turning || newSize {
            if turning && !opening && !game.mute {rustle(now)}
            canvas=bounds;density=scale
            root.bounds=CGRect(origin:.zero,size:bounds)
            root.anchorPoint = .zero
            for l in [oldPaper,paper,oldInk,ink]{
                l.bounds=root.bounds;l.anchorPoint = .zero;l.contentsScale=scale
            }
            let s=p.bindingScale
            nib.bounds=NSRect(x:0,y:0,width:384*s,height:28*s)
            nib.contentsScale=scale
            nib.contents=impression(nib.bounds.size,scale){p.place(192*s,14*s,s){p.pauseFocus(0)}}
            oldPaper.contents=opening || newSize ? nil:paper.contents
            paper.contents=impression(bounds,scale){p.pageBase()}
            turn=opening || newSize ? now-1:now
            page=next;state=""
            inkCache.removeAll()
        }
        if nextState != state {
            oldInk.contents=opening || newSize ? nil:ink.contents
            if let existing=inkCache[nextState]{ink.contents=existing}
            else{
                let image=impression(bounds,scale){if game.mapOpen{p.atlas()}else{p.menu(false)}}
                ink.contents=image
                if game.mapOpen {inkCache[nextState]=image}
            }
            imprint=opening || newSize ? now-1:now
            nib.isHidden=game.mapOpen
            dest=p.menuRect(game.menuRow).midY
            origin=turning || opening || newSize ? dest:nib.position.y
            stroke=now
            state=nextState
            moving=true
        }
        if moving {animate(now)}
    }
    private func animate(_ now:Double){
        func ramp(_ begin:Double,_ duration:Double)->CGFloat{
            if reduced {return 1}
            let t=min(1,max(0,(now-begin)/duration))
            return 1-pow(1-t,3)
        }
        let open=ramp(start,visible ? 0.30:0.21)
        let pageTurn=ramp(turn,0.326)
        let writing=ramp(imprint,page==2 ? 0.244:0.152)
        let pen=ramp(stroke,0.172)
        let a=Float(open)
        root.opacity=opacity*(1-a)+(visible ? a:0)
        let left=page==2 ? 0.5:1
        root.position=CGPoint(x:(CGFloat(root.opacity)-1)*21*left,y:0)
        paper.opacity=Float(pageTurn);oldPaper.opacity=Float(1-pageTurn)
        paper.position=CGPoint(x:(1-pageTurn)*8,y:0)
        oldPaper.position=CGPoint(x:-pageTurn*6,y:0)
        let amount:CGFloat=page==2 ? 4.3:0
        oldInk.opacity=Float(1-writing);ink.opacity=Float(writing)
        ink.position=CGPoint(x:0,y:(writing-1)*amount)
        oldInk.position=CGPoint(x:0,y:writing*amount)
        let edge=Pen.width(canvas,map:false)
        nib.position=CGPoint(x:edge/2,y:origin+(dest-origin)*pen)
        nib.opacity=Float(pageTurn)
        if pageTurn==1 {oldPaper.contents=nil}
        if writing==1 {oldInk.contents=nil}
        moving=open<1 || pageTurn<1 || writing<1 || pen<1
        if !visible && open==1 {
            moving=false;paper.contents=nil;ink.contents=nil;oldPaper.contents=nil;oldInk.contents=nil
            inkCache.removeAll()
        }
    }
}
