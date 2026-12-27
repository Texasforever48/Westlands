import AppKit
import MetalKit
import CoreGraphics
import ImageIO

func capture(_ rt:Renderer, _ frame:Frame, _ output:URL, _ overlay:((CGSize)->Void)?=nil) throws {
    let w=Int(frame.screen.x),h=Int(frame.screen.y)
    let d=MTLTextureDescriptor.texture2DDescriptor(pixelFormat:.bgra8Unorm,width:w,height:h,mipmapped:false)
    d.storageMode = .shared;d.usage=[.renderTarget,.shaderRead]
    let target=rt.device.makeTexture(descriptor:d)!
    let cmd=rt.queue.makeCommandBuffer()!
    rt.encode(frame,into:target,on:cmd)
    cmd.commit();cmd.waitUntilCompleted()
    if let error=cmd.error{throw error}
    let ctx=CGContext(data:nil,width:w,height:h,bitsPerComponent:8,bytesPerRow:4*w,space:CGColorSpaceCreateDeviceRGB(),bitmapInfo:CGImageAlphaInfo.premultipliedFirst.rawValue|CGBitmapInfo.byteOrder32Little.rawValue)!
    target.getBytes(ctx.data!,bytesPerRow:w*4,from:MTLRegionMake2D(0,0,w,h),mipmapLevel:0)
    if let paint=overlay {
        NSGraphicsContext.saveGraphicsState()
        NSGraphicsContext.current=NSGraphicsContext(cgContext:ctx,flipped:false)
        paint(CGSize(width:w,height:h))
        NSGraphicsContext.restoreGraphicsState()
    }
    let dest=CGImageDestinationCreateWithURL(output as CFURL,"public.png" as CFString,1,nil)!
    CGImageDestinationAddImage(dest,ctx.makeImage()!,nil)
    guard CGImageDestinationFinalize(dest) else {throw BootFailure("Could not save the photograph.")}
    print(output.lastPathComponent,Int((cmd.gpuEndTime-cmd.gpuStartTime)*1000),"ms")
}
#if TEST_METAL
@main
struct PreviewRunner {
 static func main(){
 do{
  let game=Journey()
  guard let d=MTLCreateSystemDefaultDevice() else {throw BootFailure("Metal is unavailable.")}
  let base=URL(fileURLWithPath:FileManager.default.currentDirectoryPath).appendingPathComponent("build")
  let rt=try Renderer(device:d,assets:base.appendingPathComponent("Assets"))
  print(d.name,rt.indexCount/3,rt.leafCount)
  let poses:[(P,Float,Float,Float,Int)]=[
    (game.eye,0,-0.17,58,0),(game.eye,0,-0.17,58,1),(game.eye,0,-0.17,58,4),
    (P(5.6,3.85,13),-0.19,0.077,63,0),(P(5.23,3.84,17.5),-0.14,-0.86,56,0),
    (P(4.61,3.85,6),-1.52,-0.13,62,1),
    (P(1.2,3.85,26.7),Float.pi,0.32,67,0),
    (P(-1.4,3.89,7),0.1,0.14,65,1),
    (P(-17,96,116),0.104,-0.43,56,0),
    (P(5.6,3.85,13),-0.19,0.077,63,3),
    (P(0.38,16.2,57.8),0,-0.095,49,1),
    (P(0.38,16.2,57.8),0,-0.095,49,0),
    (P(-7.1,11.6,-55),0.17,-0.12,60,1)]
  for a in CommandLine.arguments.dropFirst() {
    let k=Int(a)!,pose=poses[k]
    var f=makeFrame(eye:pose.0,yaw:pose.1,pitch:pose.2,fov:pose.3,time:2.41,weather:pose.4,width:1440,height:864,stage:k==0 ? 0:3,goals:game.goals)
    if k==12 {f.voyage=F(86,1,0,0)}
    try capture(rt,f,base.appendingPathComponent("view\(k).png"))
  }
 } catch {print(error.localizedDescription);exit(1)}
 }
}
#endif
