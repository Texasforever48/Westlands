import Foundation
import simd

private struct Memory: Codable {
    let stage:Int, x:Float, z:Float, yaw:Float, pitch:Float, weather:Int
    let muted:Bool, sensitivity:Int
    var valleyLayout:Int? = nil
}
let skies = ["Daylight","Sunset","Mist","Rain","Starlight"]
func ease(_ t:Float)->Float {
    let s=max(0,min(1,t))
    return s*s*(3-2*s)
}
func clampedPitch(_ v:Float)->Float{max(-1.466,min(1.466,v))}
func wrap(_ v:Float)->Float{atan2(sin(v),cos(v))}

final class Game {
    let walk=Journey()
    var keys=Set<UInt16>()
    var paused=false,menuRow=0,confirm=false,quiet=false
    var weather=1, mute=false, sensitivity=1
    var time:Float=0,elapsed:Float=0,fov:Float=58
    var flight:P?,flyStart=(Float(0),Float(0))
    var tour:VistaTour?
    var vision:Float?
    var sailing:Float?=nil, boatCamera=0
    var message="",msgTime:Float=0
    var arrivalFade:Float=0
    var activation:Float = -100
    var lastSave:Float=0
    var memory:UserDefaults?
    private(set) var language:Language = .english
    var onLanguage:((Language)->Void)?
    var english:Bool {language == .english}
    func changeLanguage(){
        language = english ? .chinese : .english
        memory?.set(language.rawValue,forKey:Language.preference)
        onLanguage?(language)
    }
    var onChime:(()->Void)?
    var onFullscreen:(()->Void)?
    var onQuit:(()->Void)?
    var onPause:((Bool)->Void)?
    var onScreenshot:(()->Void)?
    var region:Region {walk.region}
    var guide=false
    private(set) var destinationsOpen=false
    var selection=Destination.journey(.havens)
    private var backToMenu=false
    var messageLife:Float=0
    var reduceMotion=false
    var promptLife:Float=0, visibility:Float=1
    var previousPrompt=""
    var saveKey:String {slot(region)}
    func slot(_ site:Region)->String{site == .havens ? "Westward-1":"Westward-"+site.meshName}
    private func read(_ site:Region)->Memory?{
        guard let data=memory?.data(forKey:slot(site)) else{return nil}
        return try? JSONDecoder().decode(Memory.self,from:data)
    }
    func cleared(_ site:Region)->Int {site==region ? walk.stage : (read(site)?.stage ?? 0)}
    var currentDestination:Destination {
        if let v=tour { return .view(v.pending ?? v.index) }
        return .journey(region)
    }

    // Browsing suspends the original camera, including a flight or a voyage.
    // Only a committed destination changes the scene or replaces a camera.
    func toggleDestinations(){
        if destinationsOpen {
            destinationsOpen=false
            if !backToMenu {pause(false)}
            return
        }
        backToMenu=paused
        selection=currentDestination
        pause(true)
        destinationsOpen=true
    }
    func visit(_ target:Destination){
        switch target {
        case .journey(let site): travel(site)
        case .view(let index): visitView(index)
        }
    }
    private func navigate(_ c:UInt16){
        switch c {
        case 53:toggleDestinations()
        case 123,0:selection=selection.moved(column:-1)
        case 124,2:selection=selection.moved(column:1)
        case 126,13:selection=selection.moved(row:-1)
        case 125,1:selection=selection.moved(row:1)
        case 48:selection=selection.nextGroup
        case 9:selection=selection.nearby
        case 11:selection=selection.distant
        case 36,76,49,14:visit(selection)
        case 3:onFullscreen?()
        default:break
        }
    }
    func travel(_ site:Region) {
        closeTour(resume:false)
        if site==region{pause(false);return}
        save()
        keys.removeAll();sailing=nil;vision=nil;flight=nil;boatCamera=0
        walk.region=site;walk.reset();elapsed=0;time=0;activation = -100
        load()
        previousPrompt="";promptLife=0;visibility=1
        fov=site.wide;quiet=false;arrivalFade=0.79;msgTime=0
        pause(false);save();toast(site.origin,duration:2.4)
    }
    init(_ memory:UserDefaults?=nil){
        self.memory=memory
        language=Language.read(memory)
        walk.region=Region(rawValue:memory?.integer(forKey:"Westward-Region") ?? 0) ?? .havens
        walk.reset();load()
        if let data=memory?.data(forKey:"Westward-Preferences"),data.count==2{mute=data[0]>0;sensitivity=min(2,Int(data[1]))}
    }
    private func load(){
        weather=region.sky;fov=region.wide
        guard let s=read(region),
              skies.indices.contains(s.weather),(0...4).contains(s.stage), (0...2).contains(s.sensitivity) else{return}
        walk.eye=P(s.x,13.85,s.z); walk.yaw=s.yaw;walk.pitch=clampedPitch(s.pitch)
        if region == .valley && s.valleyLayout == nil {
            // Migrate the original straight bridge and low hall only once.
            walk.eye.x+=Imladris.offset(s.z)
            if walk.valleySurface(SIMD2(walk.eye.x,s.z)) == nil {
                walk.eye.x=Imladris.offset(s.z)
                if s.z < -20.64 {walk.eye.z = -20.35}
            }
        }
        walk.stage=s.stage;weather=s.weather
        walk.tick(dt:1/60,forward:0,right:0,fast:false)
        toast("Your journey continues",duration:2.5)
    }
    func save(){
        guard let prefs=memory else {return}
        prefs.set(region.rawValue,forKey:"Westward-Region")
        prefs.set(Data([mute ? 1:0,UInt8(sensitivity)]),forKey:"Westward-Preferences")
        let a=flight == nil ? (walk.yaw,walk.pitch):flyStart
        let s=Memory(stage:walk.stage,x:walk.eye.x,z:walk.eye.z,yaw:a.0,pitch:a.1,weather:weather,muted:mute,sensitivity:sensitivity,
                     valleyLayout:region == .valley ? 1:nil)
        if let data=try? JSONEncoder().encode(s){ prefs.set(data,forKey:saveKey) }
        lastSave=elapsed
    }
    func toast(_ text:String,duration:Float=2) {message=text;messageLife=duration;msgTime=duration}
    var inFlight:Bool {flight != nil}
    var aboard:Bool {sailing != nil}
    var activeGoal:P? {
        if region != .havens{return walk.inlandRoute()}
        let p=walk.eye
        switch walk.stage {
        case 0: return walk.goals[0]
        case 1:
            if p.z>=54.11 && abs(p.x)>4.44 {return P(2.3,13.35,53.4)}
            if p.z>34.6 {return P(3.43,3.45,33.5)}
            return walk.goals[1]
        case 2:
            if p.z>25.23 {return P(2.54,3.54,24)}
            if p.z>16.4 {return P(4.79,3.54,15.6)}
            return walk.goals[2]
        case 3:
            if p.x>3.29 && abs(p.z-6) > 0.83 {return P(4.66,3.31,6)}
            return walk.goals[3]
        default:return nil
        }
    }
    var interact:Bool {
        if region != .havens{return walk.canInteract || (walk.stage==4 && distance(walk.eye,walk.goals[3])<2.32)}
        return walk.canInteract || (walk.stage==4 && hypot(walk.eye.x+1.86,walk.eye.z-6)<1.85 && walk.eye.x<0.18)
    }
    func pause(_ flag:Bool){
        if paused==flag{return}
        if !flag{destinationsOpen=false;guide=false}
        keys.removeAll();paused=flag;confirm=false;menuRow=0;onPause?(flag)
        if flag{save()}
    }
    // Shared by keyboard navigation, pointer hit testing and journal lettering.
    func adjustable(_ index:Int)->Bool { !confirm && (1...4).contains(index) }

    var rows:[String]{
        if confirm{return ["Keep Progress","Begin Again"]}
        var a=["Continue","Weather","Ambience","Sensitivity","Language","Full Screen","Begin Anew","Destinations","Save and Quit"]
        if vision != nil {a[6]="Leave Vision"}
        else if aboard {a[6]="Return to Port"}
        else if inFlight {a[6]="End Flight"}
        return a
    }
    func changeSky(_ dir:Int){
        weather=(weather+dir+skies.count)%skies.count
        if !paused{toast(skies[weather])}
    }
    func toggleAudio(){mute.toggle();if !paused{toast(mute ? "Sound off":"Sound on")}}
    func choose(_ i:Int,_ dir:Int=1) {
        if confirm{
            confirm=false;menuRow=0
            if i==1 {walk.reset();time=0;activation = -100;quiet=false;elapsed=0;fov=region.wide;save();pause(false);toast(region.origin)}
            return
        }
        switch i{
        case 0:pause(false)
        case 1:changeSky(dir)
        case 2:toggleAudio()
        case 3:sensitivity=(sensitivity+dir+3)%3
        case 4:changeLanguage()
        case 5:onFullscreen?()
        case 6:
            if vision != nil {endVision();pause(false)}
            else if aboard {endSailing();pause(false)}
            else if inFlight {toggleFlight();pause(false)}
            else{guide=false;confirm=true;menuRow=0}
        case 7:menuRow=7;toggleDestinations()
        case 8:save();onQuit?()
        default:break
        }
    }
    func toggleFlight(){
        if inFlight{
            (walk.yaw,walk.pitch)=flyStart;flight=nil;fov=region.wide;toast("Back on foot");return
        }
        flyStart=(walk.yaw,walk.pitch)
        flight=walk.eye
        toast("Flight    Q  Descend    E  Rise    C  Return",duration:3)
    }
    func endSailing(){
        sailing=nil;boatCamera=0;walk.eye=P(-1.43,3.86,6.6)
        walk.yaw=0.11;walk.pitch=0.093;fov=58;keys.removeAll()
        toast("Journey’s end    ·    Back aboard the White Ship",duration:3.2);save()
    }
    func endVision(){
        vision=nil;keys.removeAll();arrivalFade=0.82
        toast("The vision fades    ·    Back in Orthanc");save()
    }
    func trigger(){
        if aboard{endSailing();return}
        let replay=walk.stage==4 && interact
        if walk.interact() || replay {
            activation=time;onChime?()
            if region == .tower {
                if walk.stage==4 {
                    walk.yaw=atan2(-walk.eye.x,walk.eye.z+5.5);walk.pitch=0.129
                    vision=0;quiet=false;msgTime=0;keys.removeAll()
                }else{toast(["","The first star shines beside the road","A star shines below the stair","The tower stirs"][walk.stage])}
            }else if region == .valley{
                if walk.stage==4 {
                    weather=4;walk.yaw=atan2(Imladris.centre-walk.eye.x,walk.eye.z+21.67);walk.pitch = -0.27
                    toast("Stars appear above the valley",duration:4.4)
                }else{toast(["","The bridge lamp is lit","Light glimmers beneath the tree","The Hall of Books is lit"][walk.stage])}
            }else if walk.stage==4{
                sailing=0;boatCamera=0;walk.yaw=0.11;walk.pitch=0.10;fov=58
                msgTime=0;keys.removeAll();quiet=false
            }else {toast(["","The terrace lamp is lit","The pavilion lamp is lit","All three lamps are lit"][walk.stage])}
            save()
        }else {
            toast(walk.stage==4 ? (region == .havens ? "Stand amidships to sail again":"Return to the last stop to play it again") : "Step a little closer",duration:1.4)
        }
    }
    func keyDown(_ c:UInt16){
        if c==5 {toggleDestinations();return}
        if !destinationsOpen,let v=tour {handleTour(c,v);return}
        if (18...20).contains(c),let site=Region(rawValue:Int(c)-18){travel(site);return}
        if destinationsOpen {navigate(c);return}
        if c==9 || c==11 {beginTour(far:c==11);return}
        if c==53 {
            if guide{guide=false}
            else if confirm {confirm=false;menuRow=6}
            else {pause(!paused)}
            return
        }
        if paused{
            if c==48 && !confirm {guide.toggle();return}
            switch c{
            case 126,13: menuRow=(menuRow+rows.count-1)%rows.count
            case 125,1: menuRow=(menuRow+1)%rows.count
            case 123,0: if adjustable(menuRow){choose(menuRow,-1)}
            case 124,2: if adjustable(menuRow){choose(menuRow)}
            case 36,76,49,14: choose(menuRow)
            case 3:onFullscreen?()
            default:break
            }
            return
        }
        if vision != nil {
            switch c {
            case 14:endVision()
            case 4:quiet.toggle()
            case 35:onScreenshot?()
            case 3:onFullscreen?()
            case 46:toggleAudio()
            default:break
            }
            return
        }
        keys.insert(c)
        switch c{
        case 48: changeSky(1)
        case 46: toggleAudio()
        case 4: quiet.toggle()
        case 3: onFullscreen?()
        case 35: onScreenshot?()
        case 8:
            if aboard{boatCamera=(boatCamera==0 ? ((sailing ?? 0)<7.9 ? 2:1) : 3-boatCamera);walk.yaw=0.11;walk.pitch=0.10;fov=58}
            else{toggleFlight()}
        case 14: if !inFlight{trigger()}
        case 15:
            if !aboard && !inFlight{
                let s=walk.stage
                walk.reset();walk.stage=s;fov=region.wide;toast(region.origin)
            }
        default:break
        }
    }
    func turn(_ dx:Float,_ dy:Float) {
        if paused || (vision != nil && tour==nil){return}
        let rates:[Float]=[0.00135,0.00224,0.0035]
        if let v=tour{
            v.yawOffset=wrap(v.yawOffset+rates[sensitivity]*dx)
            v.pitchOffset=min(1.42,max(-1.42,v.pitchOffset-dy*rates[sensitivity]))
            return
        }
        let k=rates[sensitivity]*fov/58
        walk.yaw=wrap(walk.yaw+min(0.45,max(-0.45,dx*k)))
        walk.pitch=clampedPitch(walk.pitch-dy*k)
    }
    func zoom(_ dy:Float){
        guard !paused else{return}
        if let v=tour {v.zoom=max(22-v.current.lens,min(86-v.current.lens,v.zoom-dy*0.58));return}
        fov=max(25,min(83,fov-dy*0.58))
    }
    func tick(_ dt:Float,fast:Bool=false){
        if paused{return}
        if let v=tour{
            v.tick(dt,reduce:reduceMotion)
            v.move(dt,keys:keys,fast:fast,reduce:reduceMotion)
            if !v.flying{keys.removeAll()}
            return
        }
        elapsed+=dt;time+=dt;arrivalFade=max(0,arrivalFade-dt*1.44);msgTime=max(0,msgTime-dt)
        if elapsed-lastSave>6 {save()}
        visibility=reduceMotion ? (quiet ? 0:1):min(1,max(0,visibility+(quiet ? -6:6)*dt))
        defer {
            let canPrompt=interact && !inFlight && !aboard && vision==nil
            if canPrompt {previousPrompt=walk.stage==4 ? region.replay:walk.actionName}
            promptLife=reduceMotion ? (canPrompt ? 1:0):min(1,max(0,promptLife+(canPrompt ? 6.5:-9)*dt))
        }
        if let timer=vision{
            vision=timer+dt
            if timer+dt >= 23 {endVision()}
            return
        }
        func down(_ k:UInt16)->Float {keys.contains(k) ? 1:0}
        let f=down(13)-down(1),r=down(2)-down(0)
        walk.yaw=wrap(walk.yaw+(down(124)-down(123))*1.68*dt)
        walk.pitch=clampedPitch(walk.pitch+(down(126)-down(125))*1.36*dt)
        if let s=sailing{
            sailing=s+dt
            if s+dt>=43{endSailing();arrivalFade=1}
        }else if var eye=flight {
            let dv=direction(walk.yaw,walk.pitch)*f+P(cos(walk.yaw),0,sin(walk.yaw))*r+axisY*(down(14)-down(12))
            eye+=dv/max(1,length(dv))*(dt*(fast ? 24.6:7.8))
            flight=simd_clamp(eye,P(-124,0.66,-194),P(124,157,135))
        }else{
            walk.tick(dt:dt,forward:f,right:r,fast:fast)
        }
    }
    func frame(width:Int,height:Int) ->Frame {
        if let v=tour{return viewFrame(v,width,height)}
        if let v=vision,v>=2 {return distantView(v,width,height)}
        var eye=flight ?? walk.eye
        var yaw=walk.yaw,pitch=walk.pitch
        var lens=fov
        var voyage=F.zero
        if let s=sailing {
            let q=max(0,s-2.45)
            let z=5.07*(q-3.04*(1-exp(-q/3.04)))
            let heave=0.042*sin(s*1.55)*ease(q/2.8)
            voyage=F(z,ease(s/2.33),heave,ease((s-41.7)/1.3))
            let view=boatCamera==0 ? (s<7.9 ? 1:2):boatCamera
            if view==1 {eye=P(-1.34,3.89+heave,7.18-z)}
            else {
                let drift=ease((s-8)/29)
                eye=P(-7.35+11.3*drift,10.81+6.87*drift,36.5-z+drift*8.2)
                let a=normalize(P(-1.86,6.3,3.6-z)-eye)
                yaw=atan2(a.x,-a.z)+wrap(walk.yaw-0.11)
                pitch=clampedPitch(asin(a.y)+walk.pitch-0.10)
                lens=0.925*fov
            }
        }
        if let v=vision {
            lens=53-18*ease(v/2);voyage.w=ease((v-1.38)/0.62)
        }
        let ar=Float(width)/Float(height)
        if ar<1.37{lens=min(90,lens*sqrt(1.37/ar))}
        var frame=makeFrame(eye:eye,yaw:yaw,pitch:pitch,fov:lens,time:time,weather:weather,width:width,height:height,stage:walk.stage,goals:walk.goals)
        voyage.w=max(voyage.w,ease(arrivalFade))
        frame.voyage=voyage
        frame.region=F(Float(region.rawValue),Float(walk.stage),time-activation,0)
        lightLocation(region,&frame,weather:weather)
        return frame
    }
}


extension Game {
    func towerLight(_ f:inout Frame,weather:Int){
        let key=weather==0 ? normalize(P(-0.89,0.71,0.45)):P(f.sun.x,f.sun.y,f.sun.z)
        let sx=normalize(cross(-key,axisY)),sy=cross(sx,-key)
        f.sun=F(key,Float(weather))
        f.sunPV=viewPV(P(0,34,22)+key*248,-key,sx*116,sy*116,0.45,556,true)
        if weather==0 {
            f.sunColor=F(1.106,1.03,0.956,0)
            f.fog=F(0.261,0.357,0.45,0.00113)
        }
    }
    // These are live camera paths through the other worlds. No progress changes.
    func distantView(_ t:Float,_ w:Int,_ h:Int)->Frame {
        let scene=min(2,Int((t-2)/7))
        let phase=t-2-7*Float(scene),q=phase/7
        let eye:P,focus:P,site:Region,sky:Int
        switch scene{
        case 0:
            site = .havens;sky=1
            eye=P(11-16*q,24-6*q,71-17*q)
            focus=P(-3,6,4)
        case 1:
            site = .valley;sky=0
            eye=P(-3+8*q,26-6*q,58-14*q)
            focus=P(4,17.7,-5)
        default:
            site = .tower;sky=0
            let a=1.22-q*0.88
            eye=P(110*sin(a),116-25*q,110*cos(a))
            focus=P(0,54,0)
        }
        let d=normalize(focus-eye)
        var f=makeFrame(eye:eye,yaw:atan2(d.x,-d.z),pitch:asin(d.y),fov:54,time:time,weather:sky,width:w,height:h,stage:3,goals:site.marks)
        f.region=F(Float(site.rawValue),3,100,1)
        lightLocation(site,&f,weather:sky)
        f.voyage.w=1-min(ease(phase/0.68),ease((7-phase)/0.66))
        return f
    }
}
