import AppKit
import simd

struct Vista {
    let site:Region?
    let road:Road?
    let sea:Bool
    let title:String
    let note:String
    let eye:P
    let focus:P
    let lens:Float
    let light:Int
    let slide:P
    init(_ site:Region?,_ name:String,_ note:String,
         _ eye:P,_ focus:P,_ lens:Float,_ light:Int,_ slide:P = .zero,_ road:Road?=nil,_ sea:Bool=false){
        self.road=road;self.sea=sea
        self.site=site;title=name;self.note=note
        self.eye=eye;self.focus=focus;self.lens=lens;self.light=light;self.slide=slide
    }
    static private(set) var all:[Vista]=local
    static func installRoad(_ assets:URL)throws{all=local+(try Road.load(assets))}
    static let local:[Vista]=[
        Vista(.havens,"West Terrace","Sunlight reaches through the cleft in the hills to the White Ship.",
              P(-3.74,15.89,57.32),P(-1.7,7.74,1.24),53,1,P(1.38,-0.31,-1.42)),
        Vista(.havens,"At the Quay","The lines lie coiled. The gangplank still rests on the rail.",
              P(5.85,3.87,14.17),P(0.93,4.79,3.3),57,0,P(-0.62,0.09,-1.43)),
        Vista(.havens,"The Harbour Steps","Lamps burn on either side of the steps in the morning mist.",
              P(12.57,5.44,-13.02),P(-1.73,10.45,28.66),45,2,P(2.52,0.35,-0.69)),
        Vista(.havens,"The Western Passage","The bow swings west. Ahead lies the open sea.",
              P(-11.84,13.12,-30.16),P(-2.9,8.55,-65.82),49,1,P(1.72,-0.57,-6.8)),
        Vista(.valley,"The Valley of the Bruinen","A small waterfall hides beneath the houses on the cliff.",
              P(-5.28,19.64,41.76),P(-19.8,16.45,-2.72),57,0,P(2.1,0.65,-2.2)),
        Vista(.valley,"The Bridge of Imladris","The bridge lamps are lit. Daylight lingers on the high peaks.",
              P(22.8,11.14,27.65),P(-4.2,12.07,22.1),56,1,P(-0.72,0.75,-2.61)),
        Vista(.valley,"The Last Homely House","The stair beside the golden tree winds up to the great hall.",
              P(-8.29,12.72,27.86),P(1.82,17.82,-8.8),57,0,P(-1.52,-0.2,-1.63)),
        Vista(.valley,"The Hall of Books","Firelight falls on an open book and the lowest rows of bindings.",
              P(4.58,14.35,-18.82),P(-0.66,14.10,-21.91),51,4,P(-0.68,0.03,-0.49)),
        Vista(.tower,"Isengard Road","At the foot of the tower the stone road rises in a steep stair.",
              P(3.06,3.24,99.21),P(-1.93,45.08,-1),62,0,P(1.42,0,-3.85)),
        Vista(.tower,"The Pinnacles of Orthanc","A terrace lies open to the wind between four jagged peaks.",
              P(57.4,127.82,22.85),P(0,86.45,0),44,1,P(-6.54,2.2,5.88)),
        Vista(.tower,"The Wizard’s Study","A quill stands in its inkpot beside an unfolded map.",
              P(-4.89,14.35,4.78),P(-7.12,13.68,0.45),53,0,P(-0.75,0.1,0)),
        Vista(.tower,"The Seeing-stone","The tower gate and the snowy peaks lie reflected in the stone.",
              P(-1.45,14.40,-3.39),P(0.13,13.97,-5.49),47,0,P(0.68,-0.18,-0.29))
    ]
}

// A separate camera and clock. The player's save, weather, time aboard ship,
// reading state and position are never lent to the sightseeing camera.
final class VistaTour {
    let returnToMenu:Bool,returnToMap:Bool,returnToGuide:Bool,returnRow:Int,returnCard:Int
    var index:Int, pending:Int?
    var reading=false,leafOpacity:Float=0
    var page=0,previous=0
    var ink:Float=1
    func openBook(_ reduce:Bool){
        page=pending ?? index;previous=page;ink=1;reading=true;timer=0
        if reduce{leafOpacity=1}
    }
    func point(_ dest:Int,_ reduce:Bool){
        let n=Vista.all.count
        let next=(dest%n+n)%n
        if next==page{return}
        previous=page;page=next;ink=reduce ? 1:0
    }
    func fold(accept:Bool,reduce:Bool){
        reading=false
        if accept{
            // Conceal the camera cut behind the leaf being closed.
            if page != index || pending != nil{
                pending=page;commit();fade=0
            }
            stepTime=0
        }
        if reduce{leafOpacity=0}
    }
    var sky:Int
    var age:Float=0, stepTime:Float=0, clock:Float=0, fade:Float=0
    var pans=false, hidden=false
    var flying=false
    var excursion=P.zero
    var velocity=P.zero
    func move(_ dt:Float,keys:Set<UInt16>,fast:Bool,reduce:Bool){
        guard flying && !reading && pending==nil else{velocity = .zero;return}
        let (point,yaw,pitch)=pose(reduce:reduce)
        func held(_ key:UInt16)->Float{keys.contains(key) ? 1:0}
        let forward=direction(yaw,pitch)*(held(13)-held(1))
        let lateral=P(cos(yaw),0,sin(yaw))*(held(2)-held(0))
        let vector=forward+lateral+axisY*(held(14)-held(12))
        let span=max(2.5,min(14,distance(current.focus,current.eye)*0.16))
        let target=vector/max(1,length(vector))*(fast ? span*3:span)
        velocity += (target-velocity)*(reduce ? 1:1-exp(-dt*12))
        let next=point+velocity*dt
        let base=point-excursion
        let delta=next-base
        let limit=min(245,max(62,2.18*distance(current.focus,current.eye)))
        excursion=delta/max(1,length(delta)/limit)
        excursion.y=max(0.66-base.y,excursion.y)
    }
    var yawOffset:Float=0,pitchOffset:Float=0,zoom:Float=0
    var current:Vista {Vista.all[index]}
    var timer:Float=0
    var note=""
    init(_ game:Game,start:Int){
        returnToMenu=game.paused;returnToMap=game.mapOpen;returnToGuide=game.guide
        returnRow=game.menuRow;returnCard=game.card
        index=start;sky=Vista.all[start].light
    }
    func reset(){
        flying=false;velocity = .zero;excursion = .zero
        age=0;stepTime=0;yawOffset=0;pitchOffset=0;zoom=0;sky=current.light
        timer=0
    }
    func change(_ step:Int,instant:Bool){
        let n=Vista.all.count
        pending=((pending ?? index)+step+n)%n
        if instant{commit();fade=0}
    }
    private func commit(){
        if let dest=pending {index=dest;pending=nil;reset()}
    }
    func tick(_ dt:Float,reduce:Bool) {
        leafOpacity=reduce ? (reading ? 1:0):min(1,max(0,leafOpacity+(reading ? 5.9:-5.4)*dt))
        ink=reduce ? 1:min(1,ink+dt*6.75)
        if reading{return}
        if !flying{age+=dt}
        clock+=dt;timer=max(0,timer-dt)
        if pans {stepTime+=dt}
        if pans && stepTime>=10 && pending==nil{change(1,instant:reduce)}
        if pending != nil{
            fade=min(1,fade+dt*5.6)
            if fade>=1 || reduce{commit()}
        }else{ fade=reduce ? 0:max(0,fade-dt*3.95) }
    }
    func message(_ str:String){note=str;timer=1.55}
    func pose(reduce:Bool)->(P,Float,Float){
        let drift:Float=reduce ? 0:0.47*sin(min(age,10)*0.15708)
        let v=current
        let e=v.eye+drift*v.slide
        let target=v.focus-e
        return (e+excursion,atan2(target.x,-target.z)+yawOffset,clampedPitch(asin(normalize(target).y)+pitchOffset))
    }
}

extension Game {
    func beginTour(far:Bool=false){
        guard tour==nil && !confirm else{return}
        let site=mapOpen ? (Region(rawValue:card) ?? region):region
        let i=far ? 12:Vista.local.firstIndex(where:{$0.site==site})!
        let v=VistaTour(self,start:i)
        keys.removeAll()
        if paused {pause(false)}
        tour=v
        v.fade=reduceMotion ? 0:1
    }
    func closeTour(resume:Bool=true) {
        guard let v=tour else{return}
        tour=nil;keys.removeAll()
        if resume && v.returnToMenu{
            pause(true);menuRow=v.returnRow;mapOpen=v.returnToMap;guide=v.returnToGuide;card=v.returnCard
        }else if resume && !reduceMotion{arrivalFade=0.69}
    }
    private func chapter(_ key:UInt16)->Int{
        ([18,19,20,21,23,22] as [UInt16]).firstIndex(of:key)! * 4
    }
    func handleTour(_ key:UInt16,_ v:VistaTour){
        if v.reading {
            switch key{
            case 36,76,49,14:v.fold(accept:true,reduce:reduceMotion)
            case 53,34:v.fold(accept:false,reduce:reduceMotion)
            case 9:closeTour()
            case 126,13:v.point(v.page-1,reduceMotion)
            case 125,1:v.point(v.page+1,reduceMotion)
            case 123,0:v.point(v.page-4,reduceMotion)
            case 124,2:v.point(v.page+4,reduceMotion)
            case 48,11:v.point((v.page+12)%24,reduceMotion)
            case 18,19,20,21,23,22:v.point(chapter(key),reduceMotion)
            case 3:onFullscreen?()
            default:break
            }
            return
        }
        if v.flying && [0,1,2,12,13,14].contains(key){keys.insert(key);return}
        switch key {
        case 8:
            keys.removeAll()
            if v.flying{v.reset()}
            else{v.pans=false;v.flying=true;v.message("Free flight")}
        case 36,76,34:keys.removeAll();v.openBook(reduceMotion)
        case 18,19,20,21,23,22:v.change(chapter(key)-(v.pending ?? v.index),instant:reduceMotion)
        case 11:v.change((v.pending ?? v.index)<12 ? 12:-12,instant:reduceMotion)
        case 53,9:closeTour()
        case 123,0,126:v.change(-1,instant:reduceMotion)
        case 124,2,125:v.change(1,instant:reduceMotion)
        case 48:v.sky=(v.sky+1)%skies.count;v.message(skies[v.sky])
        case 49:if v.flying{v.reset();keys.removeAll()};v.pans.toggle();v.stepTime=0;v.message(v.pans ? "A new view every ten seconds":"Tour paused")
        case 4:v.hidden.toggle()
        case 3:onFullscreen?()
        case 35:onScreenshot?()
        case 46:mute.toggle();v.message(mute ? "Sound off":"Sound on")
        case 15:keys.removeAll();v.reset()
        case 5:
            let place=v.current.site ?? region
            closeTour(resume:false);openMap();card=place.rawValue
        default:break
        }
    }
    func viewFrame(_ v:VistaTour,_ width:Int,_ height:Int)->Frame{
        let scene=v.current
        let (e,yaw,pitch)=v.pose(reduce:reduceMotion)
        let ar=Float(width)/Float(height)
        let lens=max(22,min(86,scene.lens+v.zoom))*sqrt(max(1,1.32/ar))
        var f=makeFrame(eye:e,yaw:yaw,pitch:pitch,fov:min(95,lens),time:v.clock+13.1,weather:v.sky,width:width,height:height,stage:4,goals:scene.ambience.marks)
        if let site=scene.site {
            f.region=F(Float(site.rawValue),4,100,0)
            lightLocation(site,&f,weather:v.sky)
        }else{scene.landscape(&f,v.sky)}
        if v.sky==2{f.fog.w*=0.61}
        if v.index==3{f.voyage=F(69+min(v.age,10)*0.69,1,0.058*sin(v.clock),0)}
        f.voyage.w=ease(v.fade)
        return f
    }
    func lightLocation(_ site:Region,_ f:inout Frame,weather:Int) {
        if site == .tower {towerLight(&f,weather:weather)}
        else if site == .valley {
            f.fog.w *= 1.18
            if weather==0 {
                let light=normalize(P(-0.65,0.94,0.54))
                let sx=normalize(cross(-light,axisY)),sy=cross(sx,-light)
                f.sun=F(light,0);f.sunColor=F(1.14,1.006,0.816,0)
                f.sunPV=viewPV(P(0,18,-11)+light*250,-light,sx*100,sy*102,0.45,555,true)
            }
        }
    }
}

extension Pen {
    var vistaButton:NSRect{
        let s=game.mapOpen ? mapScale:scribe
        let x=game.mapOpen ? spine+s*142:mapMid
        return NSRect(x:x-94*s,y:16*s,width:188*s,height:56*s)
    }
    func vistaLink(_ paper:Bool){
        if game.guide || game.confirm{return}
        let r=vistaButton,s=r.width/188
        write("V   Atlas",r.midX,r.midY,17.3*s,paper ? umber:gilt,0.5,1.8*s,.title,shadow:!paper)
    }
    func tourHUD(_ v:VistaTour){
        let leaf=CGFloat(ease(v.leafOpacity))
        if leaf<1 {compose(1-leaf){tourText(v)}}
        if leaf>0 {compose(leaf){contents(v)}}
    }
    private func tourText(_ v:VistaTour){
        if v.hidden && v.timer<=0{return}
        let s=min(size,w/1186),x=s*48,site=v.current.country
        let opacity=1-CGFloat(ease(v.fade))
        compose(opacity){
            if !v.hidden {
                shadowEdge(NSRect(x:0,y:0,width:w,height:237*s),false,0.84)
                shadowEdge(NSRect(x:0,y:0,width:w,height:106*s),false,0.41)
                place(x,0,s){
                    let a=write(site,0,144,17,gilt,0,3,.title,shadow:true)+13
                    rule(a,144,a+30,144,gilt,0.8)
                    write(String(format:"%02d   /   %02d",v.index+1,Vista.all.count),a+42,144,14,gilt,0,1,.caps,shadow:true)
                    write(v.current.title,0,102,33,ivory,0,3.3,.initial,shadow:true)
                    write(v.current.note,0,53,18,ivory,0,0.45,.text,shadow:true,limit:610)
                }
                let play=v.pans ? "Pause":"Tour"
                let line=v.flying ? "W A S D  Move     Q  Down    E  Up     C  Reset" : game.language.text("← →  View      Space  ")+game.language.text(play)+game.language.text("      C  Flight      Esc  Back")
                write(line,w-x,53*s,16*s,ivory,1,0.38*s,.title,shadow:true)
                write("↵  Index     B  Volume     Tab  Weather     H  Hide     P  Photo",w-x,87*s,15*s,gilt,1,0.51*s,.title,shadow:true)
            }
            if v.timer>0{place(w/2,h-53*s,s){wash(197,0.61);write(v.note,0,0,18,ivory,0.5,1,.title,shadow:true)}}
        }
    }
}
