import AppKit
import MetalKit
import QuartzCore

final class HUD: NSView {
    weak var host: GameView?
    override var isOpaque:Bool {false}
    override func hitTest(_ point:NSPoint)->NSView?{nil}
    override func draw(_ dirtyRect:NSRect){
        guard let v=host else{return}
        NSGraphicsContext.current?.cgContext.clear(dirtyRect)
        if !v.game.paused { Pen(v.game,bounds.size).draw(v.lastFrame,captured:v.captured) }
    }
}

final class GameView: MTKView, MTKViewDelegate {
    let rt:Renderer
    let game:Game
    let audio:HarborAudio?
    let testing:Bool
    let hud=HUD()
    let leaf:Illumination
    var scrollStep:CGFloat=0
    var lastScroll:Double=0,lastStep:Double=0
    var lastFrame=Frame()
    var captured=false,decoupled=false
    var lastDraw:Double=0
    var count=0
    var limit=3_850_000.0
    var photoRequested=false
    var commandError:String?
    var renderStateChanged=true
    private var restingPage:Int?
    override var acceptsFirstResponder:Bool {true}
    override func acceptsFirstMouse(for event:NSEvent?) -> Bool{true}
    required init(coder:NSCoder){fatalError("GameView requires a Metal renderer")}
    init(frame:NSRect,renderer:Renderer,testing:Bool) {
        rt=renderer
        self.testing=testing;leaf=Illumination(audio:!testing)
        game=Game(testing ? nil : .standard)
        audio=testing ? nil : HarborAudio()
        super.init(frame:frame,device:renderer.device)
        colorPixelFormat = .bgra8Unorm;depthStencilPixelFormat = .invalid
        framebufferOnly=true;sampleCount=1;autoResizeDrawable=false
        preferredFramesPerSecond=60;enableSetNeedsDisplay=false;isPaused=true
        hud.frame=bounds;hud.autoresizingMask=[.width,.height]
        hud.wantsLayer=true;hud.layer?.isOpaque=false
        hud.layerContentsRedrawPolicy = .onSetNeedsDisplay
        hud.host=self;addSubview(hud)
        hud.layer?.addSublayer(leaf.root)
        game.onPause={ [weak self] flag in
            guard let v=self else{return}
            v.lastDraw=0;v.renderStateChanged=true
            if flag {v.releaseMouse();v.quietAudio()}
            else if v.window?.isKeyWindow==true {NSCursor.arrow.set();v.captureMouse()}
            v.hud.needsDisplay=true
        }
        game.onChime={ [weak self] in self?.audio?.chime() }
        game.onFullscreen={ [weak self] in self?.window?.toggleFullScreen(nil) }
        game.onQuit={ NSApp.terminate(nil) }
        game.onScreenshot={ [weak self] in self?.photoRequested=true }
        delegate=self
    }
    func layoutCanvas(){
        guard bounds.width>0,bounds.height>0 else{return}
        let ratio=min(window?.backingScaleFactor ?? 1.0,sqrt(limit/(bounds.width*bounds.height)))
        let next=CGSize(width:max(10,(bounds.width*ratio).rounded()),height:max(10,(bounds.height*ratio).rounded()))
        if next != drawableSize {drawableSize=next;renderStateChanged=true}
    }
    override func layout(){super.layout();layoutCanvas()}
    override func viewDidChangeBackingProperties(){super.viewDidChangeBackingProperties();layoutCanvas()}
    func mtkView(_ view:MTKView,drawableSizeWillChange size:CGSize){renderStateChanged=true}
    func quietAudio(){audio?.update(x:0,y:0,z:0,weather:0,speed:0,wood:false,enabled:false)}
    func suspend(){
        game.closeTour(resume:false);game.pause(true);game.keys.removeAll()
        quietAudio();leaf.silence();releaseMouse();game.save()
    }
    func captureMouse(){
        guard !testing,!captured,!game.paused,game.tour?.reading != true,window?.isKeyWindow==true else{return}
        if CGAssociateMouseAndMouseCursorPosition(0) == .success{
            decoupled=true;NSCursor.hide();captured=true
        }
        hud.needsDisplay=true
    }
    func releaseMouse(){
        if decoupled{CGAssociateMouseAndMouseCursorPosition(1);decoupled=false}
        if captured{NSCursor.unhide();captured=false}
    }
    override func keyDown(with event:NSEvent){
        if event.modifierFlags.contains(.command){super.keyDown(with:event);return}
        if event.isARepeat && !game.paused && game.tour?.reading != true{return}
        if event.isARepeat && ![123,124,125,126,13,1,0,2].contains(event.keyCode){return}
        let paused=game.paused,weather=game.weather
        let wasReading=game.tour?.reading==true
        game.keyDown(event.keyCode)
        if wasReading && [48,11].contains(event.keyCode) {leaf.turnLeaf(game.mute)}
        if wasReading != (game.tour?.reading==true){
            if !testing{NSCursor.arrow.set()}
            leaf.turnLeaf(game.mute)
            if wasReading{captureMouse()}else{releaseMouse()}
        }
        if !paused || !game.paused || weather != game.weather {renderStateChanged=true}
        hud.needsDisplay=true
    }
    override func keyUp(with event:NSEvent){game.keys.remove(event.keyCode)}
    override func mouseDown(with e:NSEvent){
        window?.makeFirstResponder(self)
        if let v=game.tour,v.reading{
            let p=convert(e.locationInWindow,from:nil)
            let pen=Pen(game,bounds.size)
            if let next=pen.volumeAt(p) {
                if next != v.page/12{
                    v.point(next*12,game.reduceMotion);leaf.turnLeaf(game.mute)
                }
                return
            }
            let i=pen.plateAt(p)
            if let row=i {v.point(row,game.reduceMotion)}
            guard i != nil || pen.printArea.contains(p) || pen.closeIndex.contains(p) else{return}
            v.fold(accept:!pen.closeIndex.contains(p),reduce:game.reduceMotion)
            leaf.turnLeaf(game.mute)
            if !testing{NSCursor.arrow.set()}
            captureMouse()
            return
        }
        if game.paused{
            let p=convert(e.locationInWindow,from:nil)
            let pen=Pen(game,bounds.size)
            if pen.vistaButton.contains(p) && !game.guide && !game.confirm {game.beginTour();return}
            if game.mapOpen{
                if let i=pen.mapAt(p),let to=Region(rawValue:i){game.travel(to);renderStateChanged=true}
                else if pen.returnArea.contains(p){game.openMap()}
                else if pen.mapGo.contains(p),let to=Region(rawValue:game.card){game.travel(to);renderStateChanged=true}
                hud.needsDisplay=true;return
            }
            if pen.guideArea.contains(p) && !game.confirm {game.guide.toggle()}
            else if p.x>pen.spine && p.x<pen.spine+166*pen.scribe && pen.guideArea.minY...pen.guideArea.maxY ~= p.y {game.keyDown(53)}
            else if let i=pen.menuAt(p) {
                game.menuRow=i
                let back = p.x<pen.spine/2+pen.valueX*pen.bindingScale
                game.choose(i,game.adjustable(i) && back && p.x>pen.spine/2 ? -1:1)
            }
            renderStateChanged=true;hud.needsDisplay=true
        }else{captureMouse()}
    }
    override func mouseDragged(with e:NSEvent){
        if !game.paused{game.turn(Float(e.deltaX),Float(e.deltaY))}
    }
    override func mouseMoved(with e:NSEvent){
        if let v=game.tour,v.reading{
            let p=convert(e.locationInWindow,from:nil)
            let pen=Pen(game,bounds.size)
            let row=pen.plateAt(p)
            if let i=row {v.point(i,game.reduceMotion)}
            let active=row != nil || pen.volumeAt(p) != nil || pen.printArea.contains(p) || pen.closeIndex.contains(p)
            if !testing{(active ? NSCursor.pointingHand:NSCursor.arrow).set()}
            return
        }
        if game.paused{
            let pen=Pen(game,bounds.size)
            let p=convert(e.locationInWindow,from:nil)
            let i=game.mapOpen ? pen.mapAt(p):pen.menuAt(p)
            let hand = game.mapOpen ? pen.mapGo.contains(p) || pen.returnArea.contains(p) :
                (pen.guideArea.contains(p) && !game.confirm) || (p.x>pen.spine && p.x<pen.spine+166*pen.scribe && pen.guideArea.minY...pen.guideArea.maxY ~= p.y)
            if !testing {(hand || i != nil || (pen.vistaButton.contains(p) && !game.confirm && !game.guide) ? NSCursor.pointingHand:NSCursor.arrow).set()}
            if let i=i {
                if game.mapOpen { game.card=i }else { game.menuRow=i }
            }
        }else if captured{game.turn(Float(e.deltaX),Float(e.deltaY))}
    }
    override func scrollWheel(with event:NSEvent){
        guard game.paused || game.tour?.reading==true else{game.zoom(Float(event.scrollingDeltaY)*(event.hasPreciseScrollingDeltas ? 0.32:2.8));return}
        guard event.momentumPhase.isEmpty else{return}
        stepInMenu(deltaX:event.scrollingDeltaX,deltaY:event.scrollingDeltaY,time:event.timestamp,
                   trackpad:event.hasPreciseScrollingDeltas,began:event.phase == .began)
    }
    func stepInMenu(deltaX:CGFloat,deltaY:CGFloat,time:Double,trackpad:Bool,began:Bool){
        if time-lastScroll>0.28 || began {scrollStep=0}
        lastScroll=time
        let delta=abs(deltaX)>abs(deltaY) ? deltaX:deltaY
        if delta*scrollStep<0{scrollStep=0}
        scrollStep+=delta
        if abs(scrollStep)>=(trackpad ? 36:1) && time-lastStep>0.095 {
            game.keyDown(scrollStep<0 ? 125:126)
            lastStep=time;scrollStep=0
        }
    }
    func photo() {
        photoRequested=false
        let fm=FileManager.default
        guard let library=fm.urls(for:.picturesDirectory,in:.userDomainMask).first else{return}
        let album=library.appendingPathComponent("Westlands",isDirectory:true)
        do{
            try fm.createDirectory(at:album,withIntermediateDirectories:true)
            let date=DateFormatter();date.dateFormat="yyyyMMdd-HHmmss-SSS"
            let place=game.tour?.current.cameraName ?? game.region.meshName
            let path=album.appendingPathComponent("Mithlond-"+place+"-"+date.string(from:Date())+".png")
            let w=3072,h=min(3072,max(960,Int(Double(w)*bounds.height/max(1,bounds.width))))
            var photo=game.frame(width:w,height:h)
            photo.voyage.w=0
            try capture(rt,photo,path)
            if let v=game.tour {v.message("Photo saved in Pictures / Westlands")}else{game.toast("Photo saved in Pictures / Westlands")}
        }catch{
            let note="Check write access to your Pictures folder."
            if let v=game.tour{v.message(note)}else{game.toast(note)}
        }
        lastDraw=0
    }
    func draw(in view:MTKView){
        let now=CACurrentMediaTime()
        let dt:Float=lastDraw==0 ? 0 : Float(min(0.082,max(0,now-lastDraw)));lastDraw=now
        game.reduceMotion=NSWorkspace.shared.accessibilityDisplayShouldReduceMotion
        if game.paused || leaf.moving || leaf.visible {
            leaf.sync(game,bounds.size,window?.backingScaleFactor ?? 1,now,reduce:game.reduceMotion)
        }
        if game.paused && !renderStateChanged { return }
        game.tick(dt,fast:NSEvent.modifierFlags.contains(.shift))
        // An opaque index needs no geometry passes behind the paper. Redraw
        // the type only while the selection moves or the window is resized.
        if let v=game.tour,v.reading,v.leafOpacity==1,!photoRequested {
            if restingPage != v.page || v.ink<1 || renderStateChanged {hud.needsDisplay=true}
            restingPage=v.ink==1 ? v.page:nil
            renderStateChanged=false
            return
        }
        restingPage=nil
        let player=game.walk
        let pos=game.tour?.pose(reduce:game.reduceMotion)
        let p=pos?.0 ?? game.flight ?? player.eye
        audio?.listenerYaw=pos?.1 ?? player.yaw
        audio?.update(x:p.x,y:p.y,z:p.z,weather:game.tour?.sky ?? game.weather,speed:game.tour != nil || game.aboard||game.inFlight ? 0:player.speed,wood:player.wood,enabled:!game.paused && !game.mute,environment:game.tour?.current.soundscape ?? game.region.rawValue,sailing:game.tour==nil && game.aboard)
        guard let d=currentDrawable,let cmd=rt.queue.makeCommandBuffer() else{return}
        rt.encoderLimit.wait()
        lastFrame=game.frame(width:d.texture.width,height:d.texture.height)
        rt.encode(lastFrame,into:d.texture,on:cmd)
        cmd.present(d)
        let ticket=rt.encoderLimit
        cmd.addCompletedHandler{ [weak self] cb in
            ticket.signal()
            if let err=cb.error{DispatchQueue.main.async{self?.commandError=err.localizedDescription}}
        }
        cmd.commit()
        count+=1
        if !game.paused || renderStateChanged {hud.needsDisplay=true}
        renderStateChanged=false
        if photoRequested && !testing {photo()}
    }
}

final class Delegate:NSObject,NSApplicationDelegate,NSWindowDelegate {
    var window:NSWindow!
    var scene:GameView?
    let smoke=CommandLine.arguments.contains("--smoke")
    func appMenu(_ language:Language){
        window.title=language.text("Westlands")
        let bar=NSMenu()
        let item=NSMenuItem();let sub=NSMenu(title:language.text("Westlands"))
        bar.addItem(item);item.submenu=sub
        sub.addItem(withTitle:language.text("About Westlands"),action:#selector(NSApplication.orderFrontStandardAboutPanel(_:)),keyEquivalent:"")
        sub.addItem(.separator())
        sub.addItem(withTitle:language.text("Hide Westlands"),action:#selector(NSApplication.hide(_:)),keyEquivalent:"h")
        sub.addItem(withTitle:language.text("Quit Westlands"),action:#selector(NSApplication.terminate(_:)),keyEquivalent:"q")
        let wi=NSMenuItem();let wm=NSMenu(title:language.text("Window"));bar.addItem(wi);wi.submenu=wm
        wm.addItem(withTitle:language.text("Minimise"),action:#selector(NSWindow.performMiniaturize(_:)),keyEquivalent:"m")
        wm.addItem(withTitle:language.text("Full Screen"),action:#selector(NSWindow.toggleFullScreen(_:)),keyEquivalent:"f").keyEquivalentModifierMask=[.command,.control]
        wm.addItem(withTitle:language.text("Close Window"),action:#selector(NSWindow.performClose(_:)),keyEquivalent:"w")
        NSApp.windowsMenu=wm;NSApp.mainMenu=bar
    }
    func applicationDidFinishLaunching(_ notification:Notification) {
        do{
            guard let d=MTLCreateSystemDefaultDevice(),let assets=Bundle.main.resourceURL else {throw BootFailure("No Metal device is available.")}
            let rt=try Renderer(device:d,assets:assets)
            if let k=CommandLine.arguments.firstIndex(of:"--frames"),CommandLine.arguments.indices.contains(k+1){
                try validationFrames(rt,URL(fileURLWithPath:CommandLine.arguments[k+1]))
                exit(0)
            }

            let area=NSScreen.main?.visibleFrame ?? NSRect(x:0,y:0,width:1440,height:900)
            let w=floor(min(1620,area.width*0.91,area.height*1.438))
            let rect=NSRect(x:0,y:0,width:w,height:floor(w*0.615))
            let win=NSWindow(contentRect:rect,styleMask:[.titled,.closable,.miniaturizable,.resizable],backing:.buffered,defer:false)
            window=win
            win.isReleasedWhenClosed=false
            win.title="Westlands";win.appearance=NSAppearance(named:.darkAqua)
            win.backgroundColor=NSColor(srgbRed:0.04,green:0.075,blue:0.092,alpha:1)
            win.collectionBehavior=[.fullScreenPrimary]
            win.contentMinSize=NSSize(width:790,height:495)
            win.acceptsMouseMovedEvents=true;win.delegate=self
            let v=GameView(frame:rect,renderer:rt,testing:smoke);scene=v
            if !smoke {appMenu(v.game.language)}
            v.game.onLanguage={ [weak self] language in
                guard let self=self else{return}
                if self.smoke {self.window.title=language.text("Westlands")}
                else {self.appMenu(language)}
            }
            win.contentView=v;win.center();win.makeFirstResponder(v)
            if smoke {win.alphaValue=0.01;win.orderBack(nil)}
            else {win.makeKeyAndOrderFront(nil);NSApp.activate(ignoringOtherApps:true)}
            v.layoutCanvas();v.isPaused=false
            if smoke{self.checkWindow(v)}
        }catch{
            if smoke || CommandLine.arguments.contains("--frames"){ print(error.localizedDescription);exit(1) }
            let box=NSAlert();let language=Language.read(.standard)
            box.messageText=language.text("Westlands could not start");box.informativeText=language.text(error.localizedDescription)
            box.runModal();NSApp.terminate(nil)
        }
    }
    func checkWindow(_ v:GameView){
        DispatchQueue.main.asyncAfter(deadline:.now()+0.55){ [self] in
            v.draw()
            let initial=v.game.walk.eye
            func tap(_ k:UInt16,_ name:String, up:Bool=false){
                let ev=NSEvent.keyEvent(with:up ? .keyUp:.keyDown, location:.zero,modifierFlags:[],timestamp:CACurrentMediaTime(),windowNumber:window.windowNumber,context:nil,characters:name,charactersIgnoringModifiers:name,isARepeat:false,keyCode:k)!
                window.sendEvent(ev)
            }
            tap(13,"w")
            v.game.tick(0.16)
            tap(13,"w",up:true)
            let moved=v.game.walk.eye.z<initial.z
            tap(53,"\u{1b}")
            tap(125,"\u{f701}")
            tap(36,"\r")
            v.draw()
            let pause=v.game.paused && v.game.weather==2
            tap(53,"\u{1b}")
            tap(8,"c");tap(14,"e");v.game.tick(0.12);tap(14,"e",up:true)
            let rose=(v.game.flight?.y ?? 0)>initial.y
            tap(8,"c")
            tap(48,"\t")
            let controls=v.game.weather==3 && !v.game.inFlight && !v.game.keys.contains(13)
            tap(5,"g");tap(124,"→");tap(36,"\r");v.draw()
            let river=v.game.region == .valley && !v.game.paused
            tap(20,"3");v.draw()
            let tower=v.game.region == .tower
            tap(18,"1");v.draw()
            let travels=river && tower && v.game.region == .havens
            window.setContentSize(NSSize(width:996,height:603))
            v.layoutCanvas();v.draw()
            let book=v.checkBook()
            DispatchQueue.main.asyncAfter(deadline:.now()+0.48){
                print("Metal window frames",v.count,"moved",moved,"paused",pause,"flight",rose,"key map",controls,"travel",travels,"book",book,"size",v.drawableSize,"error",v.commandError ?? "none")
                exit(v.count>=3 && moved && pause && rose && controls && travels && book && v.commandError==nil ? 0:1)
            }
        }
    }
    func windowDidResignKey(_ notification:Notification){if !smoke{scene?.suspend()}}
    func windowDidBecomeKey(_ notification:Notification){ if let v=scene{window.makeFirstResponder(v);v.lastDraw=0;v.renderStateChanged=true} }
    func windowDidMiniaturize(_ notification:Notification){scene?.suspend();scene?.isPaused=true}
    func windowDidDeminiaturize(_ notification:Notification){scene?.isPaused=false}
    func windowWillClose(_ notification:Notification){scene?.suspend();scene?.isPaused=true}
    func applicationWillResignActive(_ notification:Notification){if !smoke{scene?.suspend()}}
    func applicationShouldTerminateAfterLastWindowClosed(_ sender:NSApplication)->Bool{true}
    func applicationWillTerminate(_ notification:Notification){scene?.suspend()}
}

@main struct HarborApp {
    static func main(){
        let app=NSApplication.shared,delegate=Delegate()
        let test=CommandLine.arguments.contains("--frames")||CommandLine.arguments.contains("--smoke")
        app.setActivationPolicy(test ? .accessory:.regular)
        app.delegate=delegate
        withExtendedLifetime(delegate){app.run()}
    }
}

extension GameView {
    /// Uses only the hidden smoke window and the isolated Game(nil). No global
    /// mouse events, cursor movement, audio output or writes to player saves.
    func checkBook()->Bool{
        guard testing,let win=window else{return false}
        let safe=bounds.size
        let key=game.region
        func mouse(_ p:NSPoint,_ click:Bool) {
            guard let ev=NSEvent.mouseEvent(with:click ? .leftMouseDown:.mouseMoved,
                location:convert(p,to:nil),modifierFlags:[],timestamp:CACurrentMediaTime(),
                windowNumber:win.windowNumber,context:nil,eventNumber:1,
                clickCount:click ? 1:0,pressure:0) else{return}
            if click {mouseDown(with:ev)}else{mouseMoved(with:ev)}
        }
        let now=CACurrentMediaTime()
        func paint(_ seconds:Double,_ reduce:Bool=false){
            leaf.sync(game,safe,win.backingScaleFactor,now+seconds,reduce:reduce)
        }
        game.keyDown(53)
        let menu=Pen(game,safe)
        paint(0)
        guard leaf.visible && leaf.moving else{return false}
        paint(0.12)
        guard leaf.root.opacity>0 && leaf.root.opacity<1 else{return false}
        paint(0.4)
        guard !leaf.moving && leaf.root.opacity==1 else{return false}
        mouse(NSPoint(x:menu.guideArea.midX,y:menu.guideArea.midY),true)
        paint(0.42);paint(0.79)
        guard game.guide else{return false}
        game.keyDown(53)
        for i in 0..<8 {stepInMenu(deltaX:0,deltaY:-5,time:now+0.9+Double(i)*0.013,trackpad:true,began:i==0)}
        guard game.menuRow==1 else{return false}
        for (step,i) in [2,3,1,7].enumerated() {
            let r=menu.menuRect(i)
            mouse(NSPoint(x:r.midX,y:r.midY),false)
            paint(1.2+Double(step)*0.014)
            guard game.menuRow==i else{return false}
        }
        let option=menu.menuRect(4)
        mouse(NSPoint(x:option.midX,y:option.midY),true)
        paint(1.34,true)
        guard !game.english && game.menuRow==4 && win.title==game.language.text("Westlands") else{return false}
        mouse(NSPoint(x:option.midX,y:option.midY),true)
        paint(1.38,true)
        guard game.english && win.title=="Westlands" else{return false}
        let go=menu.menuRect(7)
        mouse(NSPoint(x:go.midX,y:go.midY),true)
        paint(1.61);paint(2.05)
        guard game.mapOpen && game.paused && game.card==key.rawValue else{return false}
        let chart=Pen(game,safe)
        let place=chart.pin(.valley)
        mouse(place,false);paint(2.15);paint(2.46)
        guard game.card==1 && game.region==key && !leaf.moving else{return false}
        stepInMenu(deltaX:-1,deltaY:0,time:now+2.47,trackpad:false,began:false)
        paint(2.48,true)
        guard game.card==2 && !leaf.moving else{return false}
        game.keyDown(53);paint(2.9,true)
        guard !game.mapOpen && game.paused && game.menuRow==7 else{return false}
        game.keyDown(5);paint(3.1)
        mouse(place,true);paint(3.25);paint(3.65)
        guard game.region == .valley && !game.paused && !leaf.visible && !leaf.moving && leaf.root.opacity==0 else{return false}
        game.keyDown(5);game.keyDown(123);paint(3.8,true)
        mouse(NSPoint(x:chart.mapGo.midX,y:chart.mapGo.midY),true);paint(3.91,true)
        game.keyDown(53)
        mouse(NSPoint(x:menu.vistaButton.midX,y:menu.vistaButton.midY),false)
        mouse(NSPoint(x:menu.vistaButton.midX,y:menu.vistaButton.midY),true)
        guard let v=game.tour,!game.paused else{return false}
        game.keyDown(36)
        let second=menu.volumeRect(1)
        mouse(NSPoint(x:second.midX,y:second.midY),true)
        guard v.page==12 else{return false}
        let plate=menu.plateArea(10)
        let center=NSPoint(x:plate.midX,y:plate.midY)
        mouse(center,false);game.tick(0.3)
        guard v.reading && v.page==22 else{return false}
        let before=count
        draw();draw()
        guard count==before && restingPage==22 else{return false}
        mouse(center,true)
        guard v.index==22 && !v.reading else{return false}
        game.keyDown(53);game.keyDown(5)
        let r=Pen(game,safe).vistaButton
        mouse(NSPoint(x:r.midX,y:r.midY),true)
        guard game.tour?.returnToMap==true else{return false}
        game.keyDown(53);game.keyDown(53);game.keyDown(53)
        return game.region==key && !game.paused && game.tour==nil
    }
}
