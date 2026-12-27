import Foundation
import simd

// The second volume is a set of observation points. Nothing in this list
// can become a walking region or a new save slot.
struct Road {
    let number:Int
    let country:String
    let name:String
    let detail:String
    let ambient:Region
    init(_ number:Int,_ country:String,_ name:String,_ detail:String,_ ambient:Region){
        self.number=number;self.country=country;self.name=name
        self.detail=detail;self.ambient=ambient
    }
    static let itineraries=["The Western Road","Woods and Plains","Gondor and Mordor"]
    static let stops=[
        Road(13,"The Shire","Hobbiton","Beyond the rose hedge, a flagstone path leads to a round green door.",.valley),
        Road(14,"Bree-land","Bree","A cart stands in the lane. A light comes on above the inn.",.valley),
        Road(15,"The Weather Hills","Weathertop","One arch still stands, framing the hills beyond the ruin.",.tower),
        Road(16,"The Misty Mountains","The Doors of Durin","Silver lines trace a door between two old trees at the water’s edge.",.tower),
        Road(17,"Lothlórien","Caras Galadhon","A narrow bridge runs from tree to tree among the golden leaves.",.valley),
        Road(18,"Fangorn","Fangorn Forest","The stream threads its way between roots and mossy stones.",.valley),
        Road(19,"Rohan","Edoras","Two carved horses look out from opposite ends of the Golden Hall.",.tower),
        Road(20,"Rohan","Helm’s Deep","The wall crosses the valley floor to meet the keep below the cliff.",.tower),
        Road(21,"Gondor","Minas Tirith","Follow the ridge past seven walls to the foot of the White Tower.",.tower),
        Road(22,"The Anduin","Osgiliath","The river passes under a broken bridge. Ruins line both banks.",.havens),
        Road(23,"The Mountains of Shadow","Minas Morgul","At dusk the tower in the pass takes on a cold green light.",.tower),
        Road(24,"Mordor","Mount Doom","A gust tears the smoke away. The rim of the crater glows red.",.tower)
    ]
    struct Camera:Decodable {
        let eye:[Float],focus:[Float],slide:[Float]
        let lens:Float,light:Int,sea:Bool
        func vector(_ a:[Float])->P{P(a[0],a[1],a[2])}
        var valid:Bool{
            [eye,focus,slide].allSatisfy{$0.count==3 && $0.allSatisfy{$0.isFinite}}
            && skies.indices.contains(light) && (15...95).contains(lens) && eye != focus
        }
    }
    static func load(_ root:URL)throws->[Vista]{
        try stops.map{ entry in
            let url=root.appendingPathComponent("Road\(entry.number).json")
            let cam=try JSONDecoder().decode(Camera.self,from:Data(contentsOf:url))
            guard cam.valid else{throw BootFailure("Invalid camera data · "+entry.name)}
            return Vista(nil,entry.name,entry.detail,cam.vector(cam.eye),cam.vector(cam.focus),cam.lens,cam.light,cam.vector(cam.slide),entry,cam.sea)
        }
    }
}
extension Vista {
    var country:String{road?.country ?? site?.title ?? ""}
    var cameraName:String{road.map{"Road"+String($0.number)} ?? site?.meshName ?? "Vista"}
    var ambience:Region{road?.ambient ?? site ?? .valley}
    var soundscape:Int{road?.number ?? ambience.rawValue}
    func landscape(_ f:inout Frame,_ weather:Int){
        guard let r=road else{return}
        f.region=F(Float(r.number-10),sea ? 1:0,Float(r.number),0)
        let faraway = [15,19,20,21,22,23,24].contains(r.number)
        let sun=(weather==0 && r.number != 24) ? normalize(P(-0.72,0.83,0.42)) : f.sun.xyz
        let sx=normalize(cross(-sun,axisY)),sy=cross(sx,-sun)
        let span:Float=faraway ? 202:(r.number==17 ? 116:84)
        f.sun=F(sun,Float(weather))
        f.sunPV=viewPV(focus+sun*365,-sun,sx*span,sy*span,0.6,805,true)
        f.lamp0=F(0,-500,0,0);f.lamp1=f.lamp0;f.lamp2=f.lamp0
        if weather==0{f.sunColor=F(1.217,1.076,0.899,0)}
        if r.number==18 {f.fog.w*=1.53}
        if r.number==23 {
            f.fog=F(0.061,0.131,0.134,weather==2 ? 0.009:0.00265)
        }
        if r.number==24 {
            f.fog=F(0.238,0.16,0.155,weather==2 ? 0.006:0.0019)
            f.sunColor*=0.66
        }
    }
}
