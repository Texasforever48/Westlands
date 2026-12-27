import Foundation
import simd

enum Imladris {
    static let centre:Float = -6
    static let floor:Float = 15.84
    static func offset(_ z:Float)->Float {
        if z>12 && z<46 {
            let bend=sin(.pi*(z-12)/34)
            return 3.4*bend*bend
        }
        return centre*min(1,max(0,(3-z)/11))
    }
}

enum Region:Int, CaseIterable {
    case havens, valley, tower
    var title:String { ["The Grey Havens","Rivendell","Orthanc"][rawValue] }
    var caption:String { ["MITHLOND","RIVENDELL","ORTHANC"][rawValue] }
    var story:String { ["The Harbour Lights","The Book of the Evenstar","The Seeing-stone"][rawValue] }
    var origin:String { ["West Terrace","Woodland Terrace","Isengard Road"][rawValue] }
    var tagline:String { ["Light three lamps and sail into the West.","Pass the falls and read the Book of the Evenstar.","Enter Saruman’s tower and look into the distance."][rawValue] }
    var meshName:String { ["Coast","Valley","Tower"][rawValue] }
    var start:P { [P(0,13.85,54),P(0,10.3,51),P(0,3.70,91)][rawValue] }
    var pitch:Float { [-0.17,0.139,0.388][rawValue] }
    var wide:Float { [58,61,61][rawValue] }
    var sky:Int { [1,0,0][rawValue] }
    var endTitle:String { ["The Lamps Are Lit","The Evenstar Returns","Far Sight"][rawValue] }
    var replay:String { ["Sail Again","Read again","Look again"][rawValue] }
    var marks:[P] {
        switch self{
        case .havens: return [P(5.43,15.42917,53),P(7.1,4.9436,25.72),P(3.9948,4.9436,-5.19),P(-1.86,3.16,6)]
        case .tower:return [P(-3.78,3.983,64),P(3.82,3.983,41.2),P(-3.41,13.983,10.52),P(0,14,-5.5)]
        case .valley:return [P(Imladris.offset(27.5)-2.89,13.009,27.5),P(-7.26,10.77,5.08),
                             P(-3.15,17.87,-9.56),P(-6,17.17,-21.67)]
        }
    }
}

extension Journey {
    func valleySurface(_ p:SIMD2<Float>)->Float?{
        let x=p.x,z=p.y,a=abs(x)
        // A continuous walking surface follows the tread noses to the east gallery.
        if x>=15 && x<=42.1 && abs(z-9.25)<1.05 {
            return 8.61+5.65*min(1,max(0,(x-15.65)/9.95))
        }
        if z>=46 && z<=63.47 && a<16.33{
            if z<46.52 && a>2.55{return nil}
            if hypot(x+8,z-50)<2.54 || hypot(x-8,z-49)<2.54 || hypot(a-12.9,z-60)<2.39{return nil}
            return 8.61
        }
        let local=x-Imladris.offset(z)
        if z>12 && z<46 && abs(local)<2.52{return 8.6+2.2*sin(.pi*(z-12)/34)}
        if z<=12 && z>=3 && a<15.42{
            if z>11.47 && a>2.55{return nil}
            if hypot(x+9.8,z-4)<2.8 || hypot(x-10,z-5.6)<2.35 || hypot(x+7.26,z-5.08)<0.54{return nil}
            if hypot(a-4.29,z-3.18)<0.59{return nil}
            return 8.61
        }
        if z<3 && z > -8 && abs(local)<=3.42{
            if z < -7.21 && abs(local)>1.66{return nil}
            return 8.6+7.2*(3-z)/11
        }
        if z <= -8 && z >= -21.84 && abs(local)<6.84{
            if z > -8.83 && abs(local)>1.66{return nil}
            if z < -20.64 && abs(local)<1.36{return nil}
            if hypot(local-2.85,z+9.56)<0.54{return nil}
            for k:Float in [-11.62,-16,-20.38] {if hypot(abs(local)-5.23,z-k)<0.72{return nil}}
            return Imladris.floor
        }
        return nil
    }
    func towerSurface(_ p:SIMD2<Float>)->Float?{
        let x=p.x,z=p.y,a=abs(x)
        if a>43.3 || z > 107.7 || z < -31.4{return nil}
        if z>=97 && z<=104 && a>5.17 && a<21.91{return nil}
        if z < 39.55 && z>12.95 && a>4.78 && a<6.99{return nil}
        if z <= 39 && z>13 && a<=4.78 {
            if z<14.22 && a>3.93{return nil}
            return 2+10*(39-z)/26
        }
        if z<=13 && z >= -8.96 && a<5.91 {
            if z>9.31 && a>3.93{return nil}
            if hypot(x+3.41,z-10.52)<0.977 || hypot(x,z+5.5)<1.43{return nil}
            return 12.029
        }
        if a<19.55 && z >= -19.9 && z<19.1{return nil}
        if hypot(x+3.78,z-64)<0.977 || hypot(x-3.82,z-41.2)<0.977{return nil}
        for o in meadow {
            if abs(x-o.x)<o.z && length_squared(p-SIMD2(o.x,o.y))<o.z*o.z{return nil}
        }
        return a<5.51 && z>=39 ? 2.002:1.94
    }
    func inlandRoute()->P?{
        if stage>=4{return nil}
        let x=eye.x,z=eye.z
        if region == .tower {
            if z<19.1 && (z < -9 || abs(x)>16) {
                let side:Float=x<0 ? -23:23
                return z < -19 && abs(x)<21 ? P(side,2.91,-24):P(side,2.91,23)
            }
            if stage<=1 && z<39 && abs(x)<6 {return P(0,3.04,40.92)}
            if stage>=2 && (z>39.7 || abs(x)>6) {return P(0,3.04,39.5)}
            if stage>=2 && z>13.2 {return P(0,13.03,12.62)}
            return goals[stage]
        }
        if z>46.7 && (abs(x)>2.45 || z>56){return P(0,9.56,46.29)}
        if x>15.3 && z<11{return P(14,9.54,9.25)}
        if stage<2 && z < -8.61{return P(-6,16.74,-8.3)}
        if stage<2 && z<3{return P(0,9.54,3.4)}
        if stage==0 && z<11.17{return P(0,9.5,11.5)}
        if stage>0 && z>12.65{
            let next=max(11.4,z-5.5)
            return P(Imladris.offset(next),9.56+2.2*sin(.pi*(next-12)/34),next)
        }
        if stage==1 && z>9.5 {return P(-1.18,9.73,8.98)}
        if stage>=2 && z>=3 && abs(x)>3.35{return P(0,9.54,4.8)}
        if stage>=2 && z > -8.5{return P(-6,16.8,-8.79)}
        return goals[stage]
    }
}
