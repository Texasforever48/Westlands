import Foundation
import simd

// The second volume is a set of observation points. Nothing in this list
// can become a walking region or a new save slot.
struct Road {
    let number:Int
    let country:String
    let name:String
    let subtitle:String
    let detail:String
    let ambient:Region
    init(_ number:Int,_ country:String,_ name:String,_ subtitle:String,_ detail:String,_ ambient:Region){
        self.number=number;self.country=country;self.name=name
        self.subtitle=subtitle;self.detail=detail;self.ambient=ambient
    }
    static let itineraries=["西境与山口","林地与洛汗","刚铎与魔多"]
    static let stops=[
        Road(13,"夏尔","霍比屯","Hobbiton","穿过蔷薇花篱，沿石板路走到绿圆门前。",.valley),
        Road(14,"布理乡","布理镇","Bree","街上还停着一辆木车，旅店楼上已经点灯了。",.valley),
        Road(15,"风云丘陵","风云顶","Weathertop","断墙间还立着一道石拱，透过去能看见远山。",.tower),
        Road(16,"迷雾山脉","莫瑞亚西门","The Doors of Durin","湖水漫到石壁下。两棵老树之间，银线勾出了门。",.tower),
        Road(17,"洛丝萝林","卡拉斯加拉松","Caras Galadhon","金叶深处，一座吊桥从这棵树通向另一棵树。",.valley),
        Road(18,"法贡森林","法贡林深处","Fangorn Forest","树根扎进两岸的石缝里，溪水从苔石间绕过。",.valley),
        Road(19,"洛汗","伊多拉斯","Edoras","金殿的屋脊上，一对木雕马首各望一方。",.tower),
        Road(20,"洛汗","圣盔谷","Helm’s Deep","长墙横过谷底，在岩壁边和石堡接在一起。",.tower),
        Road(21,"刚铎","米那斯提力斯","Minas Tirith","顺着石脊向上数，到了第七层才是白塔。",.tower),
        Road(22,"安都因河","奥斯吉力亚斯","Osgiliath","河水从断桥下穿过，两岸都能看见旧都的残墙。",.havens),
        Road(23,"黯影山脉","米那斯魔窟","Minas Morgul","入夜后，山口那座塔亮起了青绿色的冷光。",.tower),
        Road(24,"魔多","末日火山","Mount Doom","一阵风把黑烟吹向山背，露出火红的山口。",.tower)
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
            guard cam.valid else{throw BootFailure("取景数据有误 · "+entry.name)}
            return Vista(nil,entry.name,entry.subtitle,entry.detail,cam.vector(cam.eye),cam.vector(cam.focus),cam.lens,cam.light,cam.vector(cam.slide),entry,cam.sea)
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
