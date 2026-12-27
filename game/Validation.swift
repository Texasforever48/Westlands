import Foundation
import simd
import AppKit

func validationFrames(_ rt:Renderer,_ folder:URL)throws{
    try FileManager.default.createDirectory(at:folder,withIntermediateDirectories:true)
    let memory=TestSlot()
    let game=Game(memory)
    // Saves made before the change to the bridge and the high hall have no layout key.
    for (x,z): (Float,Float) in [(-1.1,29),(0,-2.5),(0,-20.35)] {
        let legacy=TestSlot()
        legacy.set(Region.valley.rawValue,forKey:"Westward-Region")
        let record:[String:Any]=["stage":2,"x":x,"z":z,"yaw":0.52,"pitch":0.1,
                                "weather":2,"muted":false,"sensitivity":1]
        legacy.set(try JSONSerialization.data(withJSONObject:record),forKey:"Westward-Valley")
        let restored=Game(legacy)
        restored.save()
        let again=Game(legacy)
        guard abs(restored.walk.eye.x-x-Imladris.offset(z))<0.01,
              abs(restored.walk.eye.z-z)<0.01,restored.weather==2,restored.walk.stage==2,
              length(again.walk.eye-restored.walk.eye)<0.01 else {throw BootFailure("Legacy Rivendell save")}
    }
    func shot(_ name:String,_ ui:Bool=true,_ w:Int=1440,_ h:Int=864) throws {
        let f=game.frame(width:w,height:h)
        let url=folder.appendingPathComponent(name+".png")
        if ui{
            try capture(rt,f,url){bounds in Pen(game,bounds).draw(f,captured:false)}
        }else{try capture(rt,f,url)}
    }
    func requireTranslation(_ source: String) throws {
        if Language.chinese.text(source) == source {
            throw BootFailure("Missing translation for " + source)
        }
    }
    for source in game.rows + skies + Road.itineraries { try requireTranslation(source) }
    for vista in Vista.all {
        for source in [vista.country,vista.title,vista.note] { try requireTranslation(source) }
    }
    let journey=Game()
    for site in Region.allCases {
        journey.travel(site)
        for source in [site.story,site.origin,site.endTitle,site.replay,site.chapterNote] {
            try requireTranslation(source)
        }
        for stage in 0..<4 {
            journey.walk.stage=stage
            try requireTranslation(journey.walk.objective)
            try requireTranslation(journey.walk.actionName)
        }
    }
    print("Both atlas volumes and all journey objectives have translations")
    let trip=Game(TestSlot())
    for i in Vista.all.indices{
        let v=VistaTour(trip,start:i)
        v.age=2;v.clock=2
        trip.tour=v
        let index=String(format:"%02d",i+1)
        let f=trip.frame(width:2560,height:1440)
        try capture(rt,f,folder.appendingPathComponent("View"+index+".png"))
        if [0,5,10,11,12,15,16,20,23].contains(i){
            let size=(i==5 || i==16) ? (790,495):(1600,960)
            let overlay=trip.frame(width:size.0,height:size.1)
            try capture(rt,overlay,folder.appendingPathComponent("Legend"+index+".png")){ Pen(trip,$0).draw(overlay,captured:true) }
        }
        trip.tour=nil
    }
    let origin=trip.walk.eye, hour=trip.weather, yaw=trip.walk.yaw
    trip.keyDown(9);trip.tick(1)
    guard let vt=trip.tour,vt.index==0 else{throw BootFailure("Cannot open views")}
    trip.keyDown(123);trip.tick(0.2);trip.tick(0.34)
    guard vt.index==23 && vt.fade==0 else{throw BootFailure("Plate wrap")}
    trip.keyDown(11);trip.tick(0.2);trip.tick(0.34)
    guard vt.index==11 else{throw BootFailure("Switch volumes")}
    trip.keyDown(48);trip.turn(44,-94);trip.zoom(15);trip.keyDown(4)
    guard vt.sky==1 && vt.yawOffset != 0 && vt.hidden && vt.zoom<0 else{throw BootFailure("Camera input")}
    trip.keyDown(4);trip.keyDown(15)
    guard vt.sky==0 && vt.yawOffset==0 && vt.zoom==0 else{throw BootFailure("Framing reset")}
    trip.keyDown(49);trip.tick(9)
    trip.keyDown(36);trip.tick(14)
    guard trip.destinationsOpen && trip.paused && vt.index==11 && trip.selection == .view(11) && vt.stepTime==9
        else{throw BootFailure("Clock ran while choosing a destination")}
    for text in ["Destinations","Journeys","Nearby Views","Far Afield","Visit","You are here","Walking route","Scenic view","G  Destinations",
                 "G  Destinations      Esc  Journal","G  Destinations     Tab  Weather     H  Hide     P  Photo",
                 "Click a name or use the arrow keys and Return.","Press G to see every destination. Click a name or use the arrow keys and Return."] {
        try requireTranslation(text)
    }
    let destinations=Destination.all
    guard destinations.count==Region.allCases.count+Vista.all.count,
          Vista.all.indices.allSatisfy({destinations.contains(.view($0))}),
          Region.allCases.allSatisfy({destinations.contains(.journey($0))})
        else{throw BootFailure("Incomplete destinations")}
    for (w,h,i,name) in [(1660,1000,16,"Destinations"),(790,495,21,"SmallDestinations"),
                           (2060,940,12,"WideDestinations"),(1200,1024,7,"TallDestinations"),
                           (790,495,9,"LongTitle"),(1920,1080,6,"NearbyDestinations")]{
        trip.selection = .view(i)
        let pen=Pen(trip,CGSize(width:w,height:h))
        let box=NSRect(x:0,y:0,width:w,height:h)
        let spots=destinations.map{pen.destinationRect($0)}
        for (target,r) in zip(destinations,spots) {
            guard pen.destinationAt(NSPoint(x:r.midX,y:r.midY))==target,box.contains(r),r.minX>pen.spine,
                  !pen.returnArea.intersects(r),spots.filter({$0.intersects(r)}).count==1,
                  Pen.prints[target.image] != nil else{throw BootFailure("Destination layout at "+name+" / "+target.title)}
            for (dx,dy) in [(1,0),(0,1)] {
                guard target.moved(column:dx,row:dy).moved(column:-dx,row:-dy)==target
                    else{throw BootFailure("Destination navigation")}
            }
        }
        let f=trip.frame(width:w,height:h)
        try capture(rt,f,folder.appendingPathComponent(name+".png")){ Pen(trip,$0).draw(f,captured:false) }
        if name=="Destinations" || name=="SmallDestinations" {
            trip.changeLanguage()
            try capture(rt,f,folder.appendingPathComponent("Chinese"+name+".png")){ Pen(trip,$0).draw(f,captured:false) }
            trip.changeLanguage()
        }
    }
    trip.keyDown(126);trip.keyDown(125);trip.keyDown(36);trip.tick(1)
    guard !trip.paused && vt.index==6 else{throw BootFailure("View did not change")}
    trip.tick(9.01);trip.tick(0.5)
    guard vt.index==7 else{throw BootFailure("Automatic viewing")}
    trip.keyDown(53)
    guard trip.tour==nil && trip.walk.eye==origin && trip.weather==hour && trip.walk.yaw==yaw && trip.walk.stage==0 && trip.time==0 else{throw BootFailure("Tour modified journey")}
    trip.reduceMotion=true
    trip.keyDown(5);trip.keyDown(124);trip.keyDown(125);trip.keyDown(36)
    guard trip.tour?.index==4 else{throw BootFailure("Wrong chapter")}
    trip.keyDown(20);trip.keyDown(36);trip.keyDown(125);trip.keyDown(36)
    guard trip.tour?.index==9 && trip.tour?.fade==0 else{throw BootFailure("Reduced motion")}
    trip.keyDown(5);trip.keyDown(13);trip.keyDown(0);trip.keyDown(53)
    guard !trip.paused && trip.tour?.index==9 else{throw BootFailure("Destination cancellation")}
    trip.keyDown(9)
    trip.keyDown(11)
    guard trip.tour?.index==12 else{throw BootFailure("Direct route")}
    let arrival=trip.tour!.pose(reduce:true).0
    trip.keyDown(8);trip.keyDown(13);trip.tick(0.35);trip.keys.remove(13)
    guard trip.tour!.flying, distance(trip.tour!.pose(reduce:true).0,arrival)>0.35 else{throw BootFailure("Road flight")}
    let camera=trip.tour!.pose(reduce:true).0
    trip.keyDown(5);trip.keyDown(0);trip.tick(4);trip.turn(12,21);trip.zoom(4);trip.keyDown(53)
    guard trip.tour!.flying,trip.tour!.pose(reduce:true).0==camera,trip.tour!.zoom==0
        else{throw BootFailure("Cancelling moved the flight camera")}
    trip.keyDown(8)
    guard !trip.tour!.flying && distance(trip.tour!.pose(reduce:true).0,arrival)<0.001 else{throw BootFailure("Road recenter")}
    trip.keyDown(36);trip.keyDown(48)
    guard trip.selection == .journey(.havens) else{throw BootFailure("Destination tab")}
    trip.keyDown(0);trip.keyDown(48);trip.keyDown(48);trip.keyDown(36)
    guard trip.tour?.index==20 else{throw BootFailure("Sixth chapter")}
    trip.keyDown(49)
    for i in 1...24{
        trip.tick(10.01)
        guard trip.tour?.index==(20+i)%24 else{throw BootFailure("Automatic route")}
    }
    trip.keyDown(9)
    guard trip.tour==nil && trip.region == .havens && trip.walk.eye==origin && trip.weather==hour && trip.walk.stage==0 else{throw BootFailure("Return from road")}
    trip.keyDown(8);trip.keyDown(13);trip.tick(0.12)
    let flight=trip.flight
    trip.keyDown(5);trip.keyDown(11);trip.tick(0.5);trip.keyDown(53)
    guard !trip.paused && trip.inFlight && trip.flight==flight && trip.keys.isEmpty
        else{throw BootFailure("Walking flight changed on cancel")}
    print("27 destinations, shortcuts, automatic viewing and return validated")
    try shot("Arrival")
    try shot("West",false,2560,1440)
    guard game.english && Language.chinese.text("Language") != "Language" else{throw BootFailure("Language resources")}
    game.keyDown(53);try shot("Pause")
    game.menuRow=4
    game.keyDown(124)
    guard !game.english && !Game(memory).english else{throw BootFailure("Chinese preference")}
    try shot("ChinesePause")
    game.keyDown(48);try shot("ChineseGuide");game.keyDown(53)
    let progress=memory.data(forKey:game.saveKey)
    game.keyDown(48);game.keyDown(123)
    guard game.guide && game.english else{throw BootFailure("Guide language change")}
    game.keyDown(124);game.keyDown(53)
    guard !game.english && progress==memory.data(forKey:game.saveKey) else{throw BootFailure("Language changed travel state")}
    game.keyDown(5);try shot("ChineseMap");game.keyDown(53)
    game.menuRow=4;game.keyDown(123)
    guard game.english && Game(memory).english else{throw BootFailure("English preference")}
    try shot("Language",true,790,495)
    print("English and Chinese preferences validated")
    game.keyDown(48);try shot("Guide");game.keyDown(53)
    guard !game.guide && game.paused else{throw BootFailure("Guide dismissal")}
    game.choose(6);try shot("Restart",true,940,612);game.keyDown(53)
    game.keyDown(5);try shot("WestChart",true,1800,1080)
    game.keyDown(123);try shot("TowerChart",true,1440,810)
    game.keyDown(123);try shot("SmallChart",true,790,495)
    try shot("WideChart",true,2100,900)
    game.keyDown(53)
    game.keyDown(53)
    guard game.region == .havens && !game.paused else{throw BootFailure("Closing destinations moved the player")}
    game.weather=0
    try shot("Morning",false,2560,1440)
    func travel(_ x:Float,_ z:Float)throws{
        let j=game.walk
        let dest=SIMD2<Float>(x,z)
        for _ in 0..<730{
            let d=dest-SIMD2<Float>(j.eye.x,j.eye.z)
            if length(d)<0.019 {game.keys.remove(13);return}
            j.yaw=atan2(d.x,-d.y)
            game.keys.insert(13)
            game.tick(min(1/42,length(d)/4.86),fast:true)
        }
        throw BootFailure("Path blocked at \(j.eye)")
    }
    func advance(_ goal:Int)throws{
        game.keyDown(14);game.keys.remove(14)
        guard game.walk.stage==goal else{throw BootFailure("Interaction \(goal) failed")}
    }
    try travel(4.31,54.05);game.walk.pitch=0.26;try shot("Prompt",true,1024,640)
    try advance(1)
    let saved=Game(memory)
    guard saved.walk.stage==1, saved.weather==0, abs(saved.walk.eye.x-4.31)<0.021 else{
        throw BootFailure("Restore failed")
    }
    print("Save and restore validated using an isolated slot")
    try travel(3.6,34);try travel(6.25,26.75);try advance(2)
    try travel(2.35,26.1);try travel(3.08,22);try travel(4.69,16)
    game.walk.yaw = -0.14;game.walk.pitch=0.04
    try shot("Quay",false,2048,1280)
    game.walk.pitch = -0.92
    try shot("Stone",false)
    try travel(5.57,10);try travel(5.76,6);try travel(5.50,0);try travel(5.204,-3)
    try travel(4.57,-3.95);try advance(3)
    game.walk.pitch=0.13;game.walk.yaw = .pi
    try shot("QuayReturn")
    try travel(5.204,-3);try travel(5.6,1);try travel(5.79,6);try travel(3.48,6)
    try travel(1.38,6);try travel(0.12,6);try travel(-1.86,6)
    game.weather=1;try advance(4)
    game.tick(3);try shot("CastingOff")
    let deck=game.sailing
    game.keyDown(5);game.keyDown(48);game.tick(9);game.keyDown(53)
    guard !game.paused && game.sailing==deck else{throw BootFailure("Menu advanced the ship")}
    game.keyDown(9);game.keyDown(20);game.tick(2);game.keyDown(53)
    guard game.sailing==deck && game.aboard else{throw BootFailure("Tour changed the voyage")}
    game.tick(19);try shot("Sailing",false,2048,1280)
    game.tick(14);try shot("OpenSea")
    game.tick(10)
    guard !game.aboard && game.walk.stage==4 else{throw BootFailure("Closing sequence failed")}
    for _ in 0..<60 { game.tick(1/60) }
    guard game.arrivalFade==0,game.interact else{throw BootFailure("Return to deck failed")}
    game.keyDown(15);game.keyDown(8)
    game.flight=P(-17,96,116);game.walk.pitch = -0.43;game.walk.yaw=0.104
    game.weather=0;try shot("Coast",false,1920,1080)
    game.keyDown(8);game.weather=4;try shot("Stars",false,1920,1080)
    game.weather=2;try shot("Mist",false)
    game.weather=3;try shot("Rain",false)
    game.keyDown(53);game.choose(6);game.choose(0)
    guard game.walk.stage==4,game.paused else{throw BootFailure("Reset cancel failed")}
    game.choose(6);game.choose(1)
    guard game.walk.stage==0,!game.paused else{throw BootFailure("Reset failed")}
    game.keyDown(19);game.tick(1.0);game.msgTime=0
    try shot("Valley",false,2400,1440);game.keyDown(53);try shot("ValleyPause",true,1280,800);game.keyDown(53)
    try travel(0,46);try travel(1.75,37.5);try travel(1.73,27.5);try advance(1)
    game.walk.yaw = -0.88;game.walk.pitch=0.157;try shot("Bridge",false,2048,1280)
    game.walk.yaw=0.03;try shot("House",false,2048,1280)
    try travel(1.75,20.5);try travel(0,11.3);try travel(0,9.25);try travel(16.1,9.25)
    try travel(26.25,9.25);game.walk.yaw = .pi/2;game.walk.pitch=0.09
    try shot("Gallery",false,2048,1280)
    try travel(41.8,9.25)
    guard abs(game.walk.eye.y-15.96)<0.1,game.walk.stage==1,
          game.walk.valleySurface(SIMD2<Float>(35,11))==nil else {throw BootFailure("Gallery boundary")}
    game.save()
    guard abs(Game(memory).walk.eye.x-41.8)<0.04 else {throw BootFailure("Gallery resume")}
    try travel(14,9.25);try travel(0,9.25);try travel(-6.24,5.49);try advance(2)
    try travel(0,4.75);try travel(0,3);try travel(-6,-8.94);try travel(-4.39,-9.53);try advance(3)
    try travel(-6,-13.67);game.walk.yaw=0;game.walk.pitch=0.097
    try shot("Archive",false,2048,1280)
    try travel(-6,-20.35);try advance(4);game.tick(1)
    try shot("Book",false)
    game.keyDown(5);try shot("Map");game.keyDown(53)
    game.keyDown(18);game.tick(1);precondition(game.walk.stage==0)
    game.keyDown(19);game.tick(1)
    let recovered=Game(memory)
    guard recovered.region == .valley && recovered.walk.stage==4 && recovered.weather==4 && abs(recovered.walk.eye.z+20.35)<0.1 else {throw BootFailure("Valley resume")}
    print("Bridge, courtyard, stairway, book and independent saves verified")
    game.keyDown(5);game.keyDown(124);game.keyDown(36);game.tick(1);game.msgTime=0
    guard game.region == .tower && !game.paused && game.walk.stage==0 else{throw BootFailure("Map travel")}
    try shot("Tower",false,2560,1440);game.keyDown(53);try shot("TowerPause",true,1120,760);game.keyDown(53)
    game.flight=P(0,3.7,96);game.walk.pitch=0.462;game.fov=69
    try shot("TowerCover",false,2000,1670)
    game.flight=nil;game.fov=61
    game.walk.yaw = .pi;game.walk.pitch=0.19;try shot("Gates",false)
    try travel(-2.21,64.2);try advance(1)
    game.walk.pitch=0.408;game.walk.yaw=0;try shot("Path",false)
    try travel(2.43,41.64);try advance(2)
    try travel(0,39.71);game.walk.pitch=0.47;game.walk.yaw=0;try shot("Ascent",false)
    try travel(0,14);try travel(-2.05,10.76);try advance(3)
    try travel(0,8.54);game.walk.pitch=0.161;game.walk.yaw=0
    try shot("Hall",false,2400,1440)
    try travel(0,0.4);game.walk.yaw = -1.47;game.walk.pitch=0.11;try shot("Study",false,1920,1080)
    try travel(0,-3.6);game.walk.yaw=0;game.walk.pitch=0.132;try shot("Palantir",false,1920,1080)
    try advance(4)
    guard game.vision != nil else{throw BootFailure("Vision start")}
    game.keyDown(5);game.keyDown(1);game.tick(15);game.keyDown(53)
    guard !game.paused && game.vision==0 else{throw BootFailure("Menu advanced the vision")}
    game.keyDown(9);game.keyDown(18);game.tick(6);game.keyDown(53)
    guard game.vision==0 && game.walk.stage==4 else{throw BootFailure("Tour changed the vision")}
    game.tick(5.5);try shot("FarWest",false)
    game.tick(7);try shot("FarValley",false)
    game.tick(7);try shot("FarTower",false,2400,1440)
    game.tick(5);game.tick(1);try shot("Return")
    guard game.vision==nil && game.interact else {throw BootFailure("Vision return")}
    try advance(4);game.keyDown(14)
    guard game.vision==nil && game.walk.stage==4 else {throw BootFailure("Vision skip")}
    game.keyDown(15);game.tick(2)
    try travel(0,78);try travel(10,78)
    guard abs(game.walk.eye.y-3.64)<0.05 else{throw BootFailure("Meadow")}
    try travel(0,78);try travel(0,98.5);try travel(0,105)
    game.walk.pitch=0.32;game.walk.yaw=0;try shot("FromGate",false)
    game.keyDown(18);game.tick(1);game.keyDown(20);game.tick(1)
    let last=Game(memory)
    guard last.region == .tower && last.walk.stage==4 && abs(last.walk.eye.z-105)<0.032 && last.cleared(.valley)==4 && last.cleared(.havens)==0 else {throw BootFailure("Tower save")}
    print("Destinations, three seals, ascent, study, visions, meadow, individual progress and replay verified")
    print("Walk, three lights, boarding, voyage, return and replay complete")
}


private final class TestSlot: UserDefaults {
    private var entries:[String:Any]=[:]
    override func set(_ value: Any?, forKey key:String){entries[key]=value}
    override func set(_ value: Int, forKey key:String){entries[key]=value}
    override func data(forKey key:String)->Data? {entries[key] as? Data}
    override func integer(forKey key:String)->Int {entries[key] as? Int ?? 0}
}
