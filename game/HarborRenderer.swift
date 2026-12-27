import Foundation
import MetalKit
import simd
import AppKit

typealias P = SIMD3<Float>
typealias F = SIMD4<Float>
typealias M = simd_float4x4
let axisY = P(0,1,0)
func direction(_ yaw:Float,_ pitch:Float) -> P {
    P(sin(yaw)*cos(pitch),sin(pitch),-cos(yaw)*cos(pitch))
}
struct Frame {
    var pv = matrix_identity_float4x4
    var sunPV = matrix_identity_float4x4
    var eye = F.zero
    var forward = F.zero
    var right = F.zero
    var up = F.zero
    var sun = F.zero
    var sunColor = F.zero
    var fog = F.zero
    var options = F.zero
    var screen = F.zero
    var lamp0 = F.zero
    var lamp1 = F.zero
    var lamp2 = F.zero
    var voyage = F.zero
    var region=F(0,0,100,0)
}
func viewPV(_ eye:P, _ dir:P,_ x:P,_ y:P, _ nearZ:Float, _ farZ:Float,_ ortho:Bool=false) -> M {
    let a=ortho ? 1/(farZ-nearZ):farZ/(farZ-nearZ)
    let X=x/simd_length_squared(x),Y=y/simd_length_squared(y)
    return M(rows:[F(X,-simd_dot(X,eye)),F(Y,-simd_dot(Y,eye)),F(a*dir,-a*(simd_dot(dir,eye)+nearZ)),ortho ? F(0,0,0,1):F(dir,-simd_dot(dir,eye))])
}
func setLens(_ u:inout Frame,_ e:P,_ f:P,_ r:P,_ up:P) {
    u.eye=F(e,u.eye.w);u.forward=F(f,0);u.right=F(r,0);u.up=F(up,0)
    u.pv=viewPV(e,f,r,up,0.095,1800)
}
func makeFrame(eye:P, yaw:Float, pitch:Float, fov:Float, time:Float, weather:Int, width:Int, height:Int, stage:Int, goals:[P]) -> Frame {
    var u=Frame()
    let f=direction(yaw,pitch),r=normalize(cross(f,axisY)),w=Float(width),h=Float(height)
    let scale=tan(fov * .pi / 360)
    setLens(&u,eye,f,r*scale*w/h,cross(r,f)*scale)
    u.eye.w=time;u.screen=F(w,h,1/w,1/h)
    let day=weather==0,night=weather==4,rain=weather==3,mist=weather==2
    let light=normalize(day ? P(0.78,1.14,-0.49):night ? P(0.035,0.215,-1):P(0.204,0.292,-1))
    let target=P(0,16,-30)
    let sx=normalize(cross(-light,axisY)),sy=cross(sx,-light)
    u.sunPV=viewPV(target+light*250,-light,sx*107,sy*104,0.45,555,true)
    u.sun=F(light, Float(weather))
    u.options=F(day ? 1:0,night ? 1:0,mist ? 1 : rain ? 0.83:0,rain ? 1:0)
    u.sunColor=day ? F(1.06,0.992,0.856,0) : night ? F(0.111,0.16,0.296,0) : mist ? F(0.32,0.29,0.26,0) : rain ? F(0.149,0.154,0.164,0) : F(1.34,0.827,0.435,0)
    u.fog=day ? F(0.29,0.471,0.642,0.00147) : night ? F(0.041,0.075,0.162,0.00231) : mist ? F(0.54,0.621,0.694,0.0143) : rain ? F(0.195,0.255,0.32,0.009) : F(0.306,0.323,0.391,0.00142)
    u.lamp0=F(goals[0],stage>0 ? 1:0);u.lamp1=F(goals[1],stage>1 ? 1:0);u.lamp2=F(goals[2],stage>2 ? 1:0)
    return u
}
struct BootFailure:LocalizedError {
    let text:String
    init(_ text:String){self.text=text}
    var errorDescription:String?{text}
}
final class Renderer {
    let device:MTLDevice,queue:MTLCommandQueue
    let solid:MTLRenderPipelineState, foliage:MTLRenderPipelineState, sky:MTLRenderPipelineState
    let motes:MTLRenderPipelineState
    let shadow:MTLRenderPipelineState, sea:MTLRenderPipelineState, finish:MTLRenderPipelineState
    struct Layer {
        let world:MTLBuffer, leaves:MTLBuffer
        let indexStart:Int,indexCount:Int,leafCount:Int
    }
    private let levels:[Layer]
    private var selected=0
    var indexCount:Int {levels[selected].indexCount}
    var leafCount:Int {levels[selected].leafCount}
    let shadowTex:MTLTexture, maps:[MTLTexture], depth:MTLDepthStencilState, readDepth:MTLDepthStencilState
    let encoderLimit=DispatchSemaphore(value:3)
    var mainColor:MTLTexture!,mainDepth:MTLTexture!,refColor:MTLTexture!,refDepth:MTLTexture!
    private var wetColor: MTLTexture?, wetDepth: MTLTexture?
    private let dryFallback: MTLTexture
    let chamber:MTLTexture, chamberDepth:MTLTexture, emptyCube:MTLTexture
    var chamberLighting = -1
    var lastWeather:Float = -1
    var lastReflection:Frame?
    static func texture(_ device:MTLDevice,_ width:Int,_ height:Int,_ format:MTLPixelFormat)->MTLTexture {
        let d=MTLTextureDescriptor.texture2DDescriptor(pixelFormat:format,width:width,height:height,mipmapped:false)
        d.storageMode = .private;d.usage=[.shaderRead,.renderTarget]
        return device.makeTexture(descriptor:d)!
    }
    init(device d:MTLDevice, assets:URL) throws {
        device=d
        guard let q=d.makeCommandQueue() else {throw BootFailure("Could not create the Metal command queue.")}
        queue=q
        let code=try String(contentsOf:assets.appendingPathComponent("Light.metal"),encoding:.utf8)
        let lib=try d.makeLibrary(source:code,options:nil)
        func pipeline(_ vertex:String,_ fragment:String?, _ format:MTLPixelFormat = .rgba16Float) throws -> MTLRenderPipelineState {
            let def=MTLRenderPipelineDescriptor()
            def.label=fragment ?? "Shadow map"
            def.vertexFunction=lib.makeFunction(name:vertex)
            if let fn=fragment {def.fragmentFunction=lib.makeFunction(name:fn);def.colorAttachments[0].pixelFormat=format}
            if vertex=="moteVS"{
                let a=def.colorAttachments[0]!
                a.isBlendingEnabled=true
                a.sourceRGBBlendFactor = .one;a.destinationRGBBlendFactor = .one
                a.sourceAlphaBlendFactor = .zero;a.destinationAlphaBlendFactor = .one
            }
            if vertex != "postVS" {def.depthAttachmentPixelFormat = .depth32Float}
            return try d.makeRenderPipelineState(descriptor:def)
        }
        motes=try pipeline("moteVS","moteFS")
        solid=try pipeline("coastVS","coastFS");foliage=try pipeline("treeVS","treeFS")
        sky=try pipeline("skyVS","skyFS");sea=try pipeline("seaVS","seaFS")
        shadow=try pipeline("shadowVS",nil);finish=try pipeline("postVS","postFS",.bgra8Unorm)
        let z=MTLDepthStencilDescriptor();z.depthCompareFunction = .lessEqual;z.isDepthWriteEnabled=true
        depth=d.makeDepthStencilState(descriptor:z)!
        z.isDepthWriteEnabled=false;readDepth=d.makeDepthStencilState(descriptor:z)!
        shadowTex=Self.texture(d,4096,4096,.depth32Float)
        dryFallback=Self.texture(d,1,1,.rgba16Float)
        let cube=MTLTextureDescriptor.textureCubeDescriptor(pixelFormat:.rgba16Float,size:384,mipmapped:false)
        cube.storageMode = .private
        cube.usage=[.renderTarget,.shaderRead]
        chamber=d.makeTexture(descriptor:cube)!
        chamberDepth=Self.texture(d,384,384,.depth32Float)
        cube.height=1;cube.width=1;emptyCube=d.makeTexture(descriptor:cube)!
        func mesh(_ name:String) throws -> (MTLBuffer,Int,Int) {
            let data=try Data(contentsOf:assets.appendingPathComponent(name+".mesh"),options:.mappedIfSafe)
            let a=Int(data.withUnsafeBytes{$0.loadUnaligned(as:UInt32.self)})
            let b=Int(data.withUnsafeBytes{$0.loadUnaligned(fromByteOffset:4,as:UInt32.self)})
            guard (!name.hasSuffix("Leaves") ? 8+32*a+b*4 : 4+20*a)==data.count else {throw BootFailure("The model file is incomplete.")}
            let m=data.withUnsafeBytes{d.makeBuffer(bytes:$0.baseAddress!,length:data.count,options:.storageModeShared)}!
            m.label=name;return(m,a,b)
        }
        try Vista.installRoad(assets)
        let names=Region.allCases.map{$0.meshName} + Road.stops.map{"Road"+String($0.number)}
        levels=try names.map{ name in
            let (m,n,count)=try mesh(name),(l,ln,_)=try mesh(name == "Coast" ? "Leaves":name+"Leaves")
            return Layer(world:m,leaves:l,indexStart:8+n*32,indexCount:count,leafCount:ln)
        }
        let loader=MTKTextureLoader(device:d)
        maps=try ["marble-diff","marble-nor_gl","marble-rough","rock-diff","rock-nor_gl","wood-diff","wood-nor_gl"].map{
            try loader.newTexture(URL:assets.appendingPathComponent($0+".jpg"),options:[.SRGB:false,.generateMipmaps:true,.textureUsage:MTLTextureUsage.shaderRead.rawValue])
        }
    }
    private func meshDraw(_ e:MTLRenderCommandEncoder) {
        let world=levels[selected].world,indexStart=levels[selected].indexStart
        e.setVertexBuffer(world,offset:8,index:0)
        e.drawIndexedPrimitives(type:.triangle,indexCount:indexCount,indexType:.uint32,indexBuffer:world,indexBufferOffset:indexStart)
    }
    private func bind(_ f:inout Frame,_ e:MTLRenderCommandEncoder){
        e.setVertexBytes(&f,length:MemoryLayout<Frame>.stride,index:1)
        e.setFragmentBytes(&f,length:MemoryLayout<Frame>.stride,index:1)
    }
    private func pass(_ c:MTLCommandBuffer, _ tex:MTLTexture?, _ z:MTLTexture?,slice:Int=0) -> MTLRenderCommandEncoder {
        let rp=MTLRenderPassDescriptor()
        if let t=tex {
            rp.colorAttachments[0].texture=t;rp.colorAttachments[0].slice=slice;rp.colorAttachments[0].loadAction = .dontCare;rp.colorAttachments[0].storeAction = .store
        }
        if let t=z {
            rp.depthAttachment.texture=t;rp.depthAttachment.loadAction = .clear;rp.depthAttachment.clearDepth=1
            rp.depthAttachment.storeAction = .store
        }
        let e=c.makeRenderCommandEncoder(descriptor:rp)!
        if z != nil {e.setDepthStencilState(depth)}
        return e
    }
    func encode(_ frame:Frame, into target:MTLTexture, on cmd:MTLCommandBuffer) {
        let w=target.width,h=target.height
        if selected != Int(frame.region.x){
            selected=Int(frame.region.x)
            lastWeather = -1;lastReflection=nil
        }
        var f=frame
        var changed=false
        if mainColor?.width != w || mainColor?.height != h {
            mainColor=Self.texture(device,w,h,.rgba16Float)
            mainDepth=Self.texture(device,w,h,.depth32Float)
            refColor=Self.texture(device,max(w/2,1),max(h/2,1),.rgba16Float)
            refDepth=Self.texture(device,max(w/2,1),max(h/2,1),.depth32Float)
            wetColor=nil;wetDepth=nil
            changed=true
        }
        if lastWeather != f.sun.w || lastReflection?.voyage != f.voyage {
            let e=pass(cmd,nil,shadowTex)
            e.setRenderPipelineState(shadow);e.setDepthBias(0.000035,slopeScale:1.25,clamp:0.00041)
            e.setVertexBytes(&f,length:MemoryLayout<Frame>.stride,index:1)
            meshDraw(e);e.endEncoding()
            lastWeather=f.sun.w;changed=true
        }
        if selected == 2 {
            // Reflection probe in the seeing-stone. Repaint only on a lighting
            // change. The view-dependent reflection itself is evaluated each frame.
            let lighting=Int(f.sun.w)*10 + Int(f.region.y)
            if chamberLighting != lighting {
                let px=P(1,0,0),py=axisY,pz=P(0,0,1)
                let directions:[(P,P,P)]=[(px,-pz,py),(-px,pz,py),(py,px,-pz),(-py,px,pz),(pz,px,py),(-pz,-px,py)]
                for (slice,(d,x,y)) in directions.enumerated(){
                    var probe=f
                    probe.region.w = -1
                    setLens(&probe,P(0,14,-5.5),d,x,y)
                    probe.screen=F(384,384,1.0/384,1.0/384)
                    renderScene(&probe,cmd,chamber,chamberDepth,true,slice:slice)
                }
                chamberLighting=lighting
            }
            lastReflection=f
        }
        else if selected>2 && f.region.y<0.5 { lastReflection=f }
        else if let old=lastReflection, old.forward==f.forward && old.right==f.right && old.eye.xyz==f.eye.xyz && old.lamp0==f.lamp0 && old.lamp1==f.lamp1 && old.lamp2==f.lamp2 && abs(f.eye.w-old.eye.w)<0.18 && !changed {}else{
            lastReflection=f
            var m=f
            let sign=P(1,-1,1)
            setLens(&m,m.eye.xyz*sign,m.forward.xyz*sign,m.right.xyz*sign,m.up.xyz*sign)
            m.sunColor.w=1
            m.screen=F(Float(refColor.width),Float(refColor.height),1/Float(refColor.width),1/Float(refColor.height))
            renderScene(&m,cmd,refColor,refDepth,true)
        }
        // A rain film reflects a different plane from the river or sea.
        // Only render it near a wet paved terrace, at one ninth of the pixels.
        if selected < 2 && f.options.w > 0.5 {
            let floor:Float = selected == 1 ? 8.6 : (f.eye.z > 49 ? 12.15 : 2.15)
            if f.eye.y > floor && f.eye.y < floor+12 {
                if wetColor == nil {
                    wetColor=Self.texture(device,max(1,w/3),max(1,h/3),.rgba16Float)
                    wetDepth=Self.texture(device,max(1,w/3),max(1,h/3),.depth32Float)
                }
                if let color=wetColor, let depth=wetDepth {
                    var m=f
                    let sign=P(1,-1,1)
                    setLens(&m,f.eye.xyz*sign+P(0,2*floor,0),f.forward.xyz*sign,
                            f.right.xyz*sign,f.up.xyz*sign)
                    m.sunColor.w=1+floor+0.055
                    m.screen=F(Float(color.width),Float(color.height),1/Float(color.width),1/Float(color.height))
                    renderScene(&m,cmd,color,depth,true)
                    f.up.w=floor
                }
            }
        }
        renderScene(&f,cmd,mainColor,mainDepth,false)
        let e=pass(cmd,target,nil);e.setRenderPipelineState(finish);bind(&f,e)
        e.setFragmentTexture(mainColor,index:0);e.setFragmentTexture(mainDepth,index:1)
        e.setFragmentTexture(shadowTex,index:7)
        e.drawPrimitives(type:.triangle,vertexStart:0,vertexCount:3)
        e.endEncoding()
    }
    private func renderScene(_ f:inout Frame,_ cmd:MTLCommandBuffer,_ target:MTLTexture,_ z:MTLTexture,_ mirror:Bool,slice:Int=0){
        let e=pass(cmd,target,z,slice:slice)
        bind(&f,e)
        e.setRenderPipelineState(solid)
        for (i,m) in maps.enumerated(){e.setFragmentTexture(m,index:i)}
        e.setFragmentTexture(shadowTex,index:7)
        e.setFragmentTexture(f.region.w<0 ? emptyCube:chamber,index:9)
        e.setFragmentTexture(mirror ? dryFallback:(wetColor ?? dryFallback),index:10)
        meshDraw(e)
        if !mirror {
            e.setRenderPipelineState(foliage)
            e.setVertexBuffer(levels[selected].leaves,offset:4,index:0)
            e.drawPrimitives(type:.point,vertexStart:0,vertexCount:leafCount)
            if selected<2 || (selected>2 && f.region.y>0.5){
                e.setRenderPipelineState(sea);e.setFragmentTexture(refColor,index:8)
                e.drawPrimitives(type:.triangle,vertexStart:0,vertexCount:240*240*6)
            }
        }
        e.setRenderPipelineState(sky)
        e.drawPrimitives(type:.triangle,vertexStart:0,vertexCount:3)
        if !mirror {
            e.setDepthStencilState(readDepth)
            e.setRenderPipelineState(motes)
            e.drawPrimitives(type:.point,vertexStart:0,vertexCount:1550)
        }
        e.endEncoding()
    }
}
extension SIMD4 where Scalar == Float {
    var xyz:P { P(x,y,z) }
}
