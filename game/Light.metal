#include <metal_stdlib>
using namespace metal;
struct Frame {
 float4x4 pv, sunPV;
 float4 eye, forward, right, up, sun, sunColor, fog, options, screen, lamp0, lamp1, lamp2, voyage, region;
};
struct Vertex {packed_float3 p;packed_float3 n;uchar4 col;uchar4 tag;};
struct Sprig {packed_float3 p;float radius;uchar4 col;};
struct Surf {float4 pos [[position]];float3 p,n,col;float4 tag;float3 paving;};
struct Sky {float4 pos [[position]];float2 c;};
struct Leaf {float4 pos [[position]];float rad [[point_size]];float3 tint;float3 p;};
struct Ocean {float4 pos [[position]];float3 wp;};
constexpr sampler scan(address::repeat, filter::linear, mip_filter::linear,max_anisotropy(4));
constexpr sampler edge(address::clamp_to_edge,filter::linear);
constexpr sampler depthSampler(address::clamp_to_edge,filter::nearest);
constexpr sampler compareZ(address::clamp_to_edge, filter::linear,compare_func::less_equal);
float hash(float2 p){
 float3 v=fract(p.xyx*.1031f);
 v+=dot(v,v.yzx+33.33f);
 return fract((v.x+v.y)*v.z);
}
float noise2(float2 p){
 float2 i=floor(p),f=fract(p);f=f*f*(3-2*f);
 return mix(mix(hash(i),hash(i+float2(1,0)),f.x),mix(hash(i+float2(0,1)),hash(i+1),f.x),f.y);
}
float fb(float2 p){return .54*noise2(p)+.28*noise2(p*2.16+19)+.13*noise2(p*4.13)+.05*noise2(p*9.21);}
float sq(float t){return t*t;}
float luma(float3 v){return dot(v,float3(.265,.589,.146));}
float3 solar(constant Frame &u){
 return normalize(mix(float3(.012,.055+.105*u.options.y,-1),u.sun.xyz,u.options.x));
}
float3 air(float3 rgb,float3 p,constant Frame &u) {
 float3 delta=p-u.eye.xyz;
 float d=length(delta);
 float path=saturate(dot(normalize(delta),solar(u)));
 float dusk=(1-u.options.x)*(1-u.options.y)*(1-u.options.z);
 float3 vale=mix(u.fog.xyz,float3(.997,.591,.279),powr(path,21.f)*dusk*.74);
 float nearFog=1-exp(-max(0.f,d-7)*u.fog.w*(.72+.45*exp(-max(.0f,p.y)*.035)));
 float farFog=smoothstep(205.f,555.f,d);
 if(u.region.x==1){
  // Cool suspended spray gathers in the gorge below the bridge deck.
  float pool=smoothstep(12.f,61.f,d)*(1-smoothstep(.3f,11.f,p.y));
  nearFog=1-(1-nearFog*.74)*(1-.255*pool);
  vale=mix(vale,float3(.59,.68,.75),pool*.63*(1-u.options.y));
 }
 if((u.region.x>1.5 && u.region.x<2.5)){
  // The band of cool air trapped in the foothills separates the near stone
  // from the receding valley, even looking down from the pinnacles.
  float bank=smoothstep(98.f,237.f,d)*(1-smoothstep(65.f,151.f,p.y));
  nearFog=1.-(1.-nearFog)*(1.-.27*bank);
 }
 float3 shade=mix(rgb,vale,mix(nearFog,1.f,farFog));
 return shade+float3(1,.607,.312)*(.031*powr(path,21.f)+.41*powr(path,127.f))*dusk*smoothstep(4.f,175.f,d);
}
float3 transport(float3 p, float tag, constant Frame &u){
 if(tag>.142&&tag<.18){
  float t=u.eye.w;
  float moored=1-smoothstep(0.f,5.f,u.voyage.x);
  float roll=.0044*sin(t*1.31)+.0029*cos(t*1.83);
  float rise=moored*(.028*sin(1.25*t)+.012*sin(1.91*t));
  p.z-=u.voyage.x;
  p.x+=(p.y-1.9)*roll;
  p.y+=u.voyage.z+rise-(p.x+1.86)*roll+.0031*(p.z+u.voyage.x-6)*sin(.83*t);
 }else if(tag>.105&&tag<.132){
  p.y+=(.028*sin(1.25*u.eye.w)+.012*sin(1.91*u.eye.w))*saturate((3.31-p.x)/2.95)*(1-u.voyage.y);
  p.x+=3.04*u.voyage.y;
 }
 return p;
}
vertex float4 shadowVS(uint id [[vertex_id]],device const Vertex *a [[buffer(0)]],constant Frame &u [[buffer(1)]]){
 return u.sunPV*float4(transport(a[id].p,float(a[id].tag.z)/255,u),1);
}
float sunlight(float3 p,float3 n,constant Frame &u,depth2d<float> shadow){
 float3 sp=(u.sunPV*float4(p+n*.034,1)).xyz;
 float2 uv=sp.xy*float2(.5,-.5)+.5;
 if(any(abs(sp.xy)>.998))return .79;
 // A fixed, circular kernel keeps the penumbra stable during camera pans.
 float sum=0;
 float span=(1.38+.73*u.options.z)/float(shadow.get_width());
 for(int i=0;i<12;i++){
  float angle=float(i)*2.399963;
  float2 shift=float2(cos(angle),sin(angle))*sqrt((float(i)+.5)/12.);
  sum+=shadow.sample_compare(compareZ,uv+shift*span,sp.z-.000085);
 }
 return .065+.935*sum/12;
}
vertex Surf coastVS(uint id [[vertex_id]],device const Vertex *verts [[buffer(0)]],constant Frame &u [[buffer(1)]]) {
 Vertex a=verts[id];float3 p=a.p;float4 tag=float4(a.tag)/255;float t=u.eye.w;
 // Dressed slab tops use the two spare finish bytes for local coordinates.
 // Decode before animation so the far edge never behaves like sailcloth.
 float3 paving=float3(tag.xy,float(a.col.a)/255);
 if(a.tag.z==68||a.tag.z==70)tag.xy=0;
 p=transport(p,tag.z,u);
 if(tag.a>.91){
  float3 roost[9]={float3(-8,18,-23),float3(-11,20,-27),float3(-14,21,-34),float3(15,19,-43),float3(11,17,-39),float3(19,20,-41),float3(-21,23,-20),float3(4,18,-57),float3(-1,15,-52)};
  int k=0;
  for(int j=1;j<9;j++)if(distance(p,roost[j])<distance(p,roost[k]))k=j;
  float3 local=p-roost[k];
  float phase=float(k)*2.37;
  float a=.21*t+.32*sin(phase),bank=.18*cos(a);
  float flap=.85*sin(13.13*t+phase)*smoothstep(-.51f,.41f,sin(.86*t+phase));
  float wing=smoothstep(.11f,.82f,length(local.xz));
  float s=sin(bank),c=cos(bank);
  local.xy=float2(local.x*c-local.y*s,local.x*s+local.y*c);
  local.y+=wing*flap*.32;
  float facing=atan2(-cos(a),sin(a));
  local.xz=float2(local.x*cos(facing)+local.z*sin(facing),-local.x*sin(facing)+local.z*cos(facing));
  p=roost[k]+local+float3(9.5*sin(a),.77*sin(t*.87+phase),8.0*cos(a)-8.0);
 }else if(tag.a>.5){
  p.x+=.029*(1+u.options.w)*sin(p.z*2+p.y*.45+t*.96)*sin(t*.43+p.y*.59);
 }else if(tag.g>.93) {
  p.x+=.026*sin(2.31*t+p.z*.565)*sin((p.y-4.4)*.34);
 }
 Surf q;q.pos=u.pv*float4(p,1);q.p=p;q.n=a.n;q.col=float3(a.col.rgb)/255;q.tag=tag;q.paving=paving;return q;
}
float3 lightLamp(float3 p,float3 n,float4 source,float time){
 float3 d=source.xyz-p;
 return float3(1,.412,.101)*source.w*(.97+.036*sin(time*4.3))*(.15+.93*saturate(dot(n,normalize(d))))*2.1/(.32+dot(d,d));
}

// Integrate each edge over the projected pixel. Subtracting two edges also
// preserves the coverage of a metal band narrower than a pixel.
float inlayEdge(float distance, float width){
 return smoothstep(-width,width,distance);
}
float inlayBand(float r,float low,float high,float width){
 return inlayEdge(r-low,width)-inlayEdge(r-high,width);
}
float kite(float2 p,float start,float waist,float end,float breadth,float width){
 float flank=min((p.x-start)/(waist-start),(end-p.x)/(end-waist))*breadth;
 return inlayEdge(flank-abs(p.y),width);
}

// Both landings share one pattern in local coordinates. The metal, enamel
// and stone use a single depth sample, including where the needles cross a ring.
float2 compassRose(float2 q,float2 dx,float2 dy,float grain,float detail,float rain,
                   float wear,float2 toolMarks,thread float3 &base,thread float3 &n,
                   thread float &rough,thread float3 &glint){
 float r=length(q);
 float2 radial=q/max(r,.001f);
 float2 tangent=float2(-radial.y,radial.x);
 float wr=max(.00045f,.73*(abs(dot(radial,dx))+abs(dot(radial,dy))));
 float wt=max(.00045f,.73*(abs(dot(tangent,dx))+abs(dot(tangent,dy))));
 float wk=max(wt,.48*wr);
 float outer=inlayBand(r,.928,1.,wr), inner=inlayBand(r,.790,.817,wr);
 float bright=inlayBand(r,.967,1.,wr);

 // Fold into a 45 degree sector, with a long point on each cardinal axis.
 float2 a=abs(q);
 float2 sector=float2(max(a.x,a.y),min(a.x,a.y));
 float2 diagonal=float2(sector.x+sector.y,sector.x-sector.y)*.70710678;
 float main=kite(sector,.062,.180,.914,.0746,wt);
 float minor=kite(diagonal,.062,.180,.612,.0746,wt);
 float needle=max(main,minor);
 float side=sector.y<diagonal.y?sector.y:-diagonal.y;
 if(a.y>a.x)side=-side;
 if(q.x*q.y<0)side=-side;
 float facet=inlayEdge(side,wt);

 // The blue lozenges and small gold studs sit halfway between the points.
 float2 jewel=float2(dot(sector,float2(.92387953,.38268343)),
                     dot(sector,float2(-.38268343,.92387953)));
 float mount=kite(jewel,.410,.685,.779,.067,wk);
 float blue=kite(jewel,.451,.677,.776,.0427,wk);
 float stud=kite(jewel,.825,.870,.916,.0529,max(wr,wt));
 float arc=inlayBand(r,.859,.873,wr)*inlayBand(min(sector.y,diagonal.y),.062,.256,wt);
 float hub=1-inlayEdge(r-.084,wr);
 float gem=1-inlayEdge(r-.063,wr);
 float cover=max(max(outer,inner),max(max(needle,hub),max(arc,max(stud,mount))));
 float enamel=saturate(max(blue,max(arc,gem))/max(.001f,cover));
 float polish=mix(.56f,1.f,max(bright,max(stud,mount)));
 polish=mix(polish,.61+.20*minor+.27*facet,needle);
 polish=mix(polish,1.f,hub);
 // Darken the grooves cut into the rim. The rubbed faces keep a warmer sheen.
 float groove=inlayBand(r,.962,.967,wr)+inlayBand(r,.798,.802,wr)*(1-needle);
 float age=smoothstep(.44f,.71f,.53*detail+.47*grain+.53*(.3-wear));
 polish*=1-.51*groove;
 float3 metal=mix(float3(.288,.169,.064)*polish,float3(.046,.107,.097),age*.57);
 float3 glaze=mix(float3(.011,.087,.128),float3(.021,.108,.092),arc);
 float3 finish=mix(metal,glaze,enamel)*(.65+.36*grain+.54*wear);
 float3 reflectance=mix(float3(.56,.371,.15)*polish*(1-.7*age),float3(.044,.055,.061),enamel);
 base=mix(base,finish,cover);
 glint=mix(glint,reflectance,cover);
 rough=mix(rough,.422+.114*age+.054*(grain-.5)-.068*rain+.11*(.3-wear),cover);
 float2 tilt=tangent*((facet-.5)*.056*needle)+radial*(gem*.19*min(1.f,r/.063));
 tilt+=toolMarks*(.047+.043*age)*(1-.72*enamel);
 n=normalize(mix(n,normalize(float3(tilt.x,1,tilt.y)),cover));
 return float2(cover*(1-enamel),cover);
}

// Fold the local angle into a single sector. Widths are measured on the
// unfolded surface so the angular seam never changes the filter footprint.
float2 sectorPoint(float angle,float count,float radius){
 float step=6.28318530718/count;
 float local=angle-round(angle/step)*step;
 return radius*float2(cos(local),sin(local));
}

// The four patterns keep the dimensions of the original metalwork in metres.
// Each sample resolves to one finish, even at crossings of leaves and rings.
float inlandDial(int motif,float2 q,float2 dx,float2 dy,float grain,float wear,float2 marks,
                 thread float3 &base,thread float3 &n,thread float &rough,thread float3 &glint){
 float r=length(q);
 float2 radial=q/max(.0001f,r),tangent=float2(-radial.y,radial.x);
 float a=atan2(q.y,q.x);
 float wr=max(.0005f,.72*(abs(dot(radial,dx))+abs(dot(radial,dy))));
 float wt=max(.0005f,.72*(abs(dot(tangent,dx))+abs(dot(tangent,dy))));
 float ring=0,ray=0,trim=0,vein=0;
 float3 metal=float3(.276,.146,.041),accent=float3(.022,.11,.108);
 float split=0;
 if(motif==1){
  // The ten double leaves around the golden tree.
  float2 s=sectorPoint(a-1.57079633,10,r);
  float reach=cos(5*(a-1.57079633))>0?3.074:2.567;
  ring=inlayBand(r,3.214,3.27,wr)+inlayBand(r,3.051,3.107,wr)+
       inlayBand(r,2.201,2.256,wr)+inlayBand(r,.631,.687,wr);
  ray=kite(s,.239,1.243,reach,.219,wt);
  float phase=saturate((s.x-.696)/(reach-.696));
  float edge=.182+.251*sin(3.14159*phase)-.139*phase;
  vein=inlayBand(abs(s.y)-edge,-.016,.016,wt)*inlayBand(s.x,.694,reach,wr);
  trim=1-inlayEdge(r-.257,wr);
  split=s.y;
 }else if(motif==2){
  // Sixteen looped leaves fitted to the curved deck of the Bruinen bridge.
  float2 s=sectorPoint(a,16,r);
  ring=inlayBand(r,1.101,1.238,wr)+inlayBand(r,.926,.941,wr);
  trim=inlayBand(r,1.127,1.195,wr);
  ray=kite(s,0,.174,cos(8*a)>0?1.092:.773,.035,wt);
  float phase=saturate((r-.286)/.589);
  float curve=abs(s.y)-r*.115*sin(phase*3.14159);
  vein=inlayBand(curve,-.019*r,.019*r,wt)*inlayBand(r,.286,.875,wr);
  split=s.y;
 }else if(motif==3){
  // The green ribbons and eight-pointed stars in the Hall of Books.
  float2 s=sectorPoint(a,8,r);
  ring=inlayBand(r,1.148,1.184,wr);
  trim=inlayBand(r,1.282,1.351,wr);
  ray=kite(s,.126,.312,1.096,.128,wt);
  split=s.y;
 }else{
  // A nickel calendar dial with 64 divisions beneath the Seeing-stone.
  float2 s=sectorPoint(a,32,r);
  ring=inlayBand(r,2.707,2.754,wr)+inlayBand(r,2.876,2.913,wr)+
       inlayBand(r,3.47,3.554,wr)+inlayBand(r,4.22,4.283,wr);
  trim=inlayBand(r,1.36,1.452,wr)+inlayBand(r,3.61,3.647,wr);
  float major=cos(16*a);
  ray=kite(s,1.496,1.76,major>0?2.662:2.191,.162,wt);
  float tick=sectorPoint(a,64,r).y;
  vein=inlayBand(tick,-.03,.03,wt)*inlayBand(r,2.977,cos(16*a)>.92?3.42:3.211,wr);
  float spike=kite(s,3.717,3.824,4.138,.28,max(wt,wr));
  trim=max(trim,spike*inlayEdge(s.y,wt));
  ray=max(ray,spike);
  metal=float3(.207,.248,.308);accent=float3(.304,.162,.055);
  split=s.y;
 }
 float cover=saturate(max(max(ray,ring),max(vein,trim)));
 float facet=inlayEdge(split,wt)-.5;
 float3 tone=mix(metal,accent,saturate(trim/max(.001f,cover)));
 float rub=.68+.37*grain+.44*wear+.53*facet*ray;
 float3 specular=motif==4?float3(.36,.404,.47):float3(.531,.35,.134);
 if(motif!=4)specular=mix(specular,float3(.053,.103,.102),trim);
 base=mix(base,tone*rub,cover);
 glint=mix(glint,specular*rub,cover);
 rough=mix(rough,.387+.115*(1.-grain)+.18*(.35-wear),cover);
 float2 tilt=marks*.055+tangent*(facet*.073*ray);
 n=normalize(mix(n,normalize(float3(tilt.x,1,tilt.y)),cover));
 return cover;
}

fragment float4 coastFS(Surf v [[stage_in]],constant Frame &u [[buffer(1)]],
 texture2d<float> marble [[texture(0)]],texture2d<float> marbleN [[texture(1)]],texture2d<float> marbleR [[texture(2)]],
 texture2d<float> rockD [[texture(3)]],texture2d<float> rockN [[texture(4)]],texture2d<float> oakD [[texture(5)]],texture2d<float> oakN [[texture(6)]],
 depth2d<float> sh [[texture(7)]],texturecube<float> chamber [[texture(9)]],
 texture2d<float> rainMirror [[texture(10)]]){
 float3 p=v.p,base=v.col;
 if(u.sunColor.w>0&&p.y<u.sunColor.w-1.025)discard_fragment();
 float day=u.options.x,night=u.options.y,mist=u.options.z,rain=u.options.w;
 float t=u.eye.w;
 float3 view=normalize(u.eye.xyz-p),sun=u.sun.xyz;
 float dist=distance(u.eye.xyz,p);
 float3 dp=dfdx(p),dq=dfdy(p);
 float3 geom=normalize(cross(dp,dq));
 if(dot(geom,view)<0)geom=-geom;
 float3 n=v.n;
 if(dot(n,view)<0)n=-n;
 if(dot(n,n)<.01||dot(n,geom)<.37)n=geom;
 n=normalize(n);
 int kind=int(v.tag.z*255.f+.5);
 if(kind==145){
  // Amber panes with uneven handmade glass. Each window is lit from inside.
  float2 lead=float2((p.x+.83*p.z)*1.8,p.y*1.84);
  float old=fb(lead+fb(lead*6)*.17);
  float heat=(.27+.68*old+.27*noise2(lead*.87))*(1.-.76*day);
  heat*=.96+.05*sin(t*3.48+floor(lead.x*.19));
  return float4(air(float3(1.53,.602,.119)*heat,p,u),1);
 }
 if(kind==147){
  // Hot fissures showing through the dark skin of the flow.
  float2 w=float2((p.x+.47*p.z)*.46,p.y*.71+.14*p.z+.53*t);
  float coal=fb(w+fb(w*1.42+.17*t)*1.43);
  float seam=abs(fb(w*2.12+coal+float2(0,t*.27))-.48);
  float lava=.16+2.2*smoothstep(.29f,.64f,coal)+1.83*exp(-seam*38);
  float skin=fb(w*.67+float2(coal,t*.12));
  float crust=smoothstep(.47f,.69f,skin)*(1-exp(-seam*29));
  lava*=1-.95*crust;
  return float4(air(float3(1.89,.119,.009)*lava+float3(.66,.41,.044)*max(lava-2.3f,0.f),p,u),1);
 }
 if(kind==146){
  float pulse=.75+.24*sin(.84*t+p.y*.14);
  float3 pale=u.region.x==6 ? float3(.315,.489,.735):float3(.059,.41,.251);
  return float4(air(pale*(.74+1.44*pulse),p,u),1);
 }
 if(kind==148){
  if(u.region.w<0)discard_fragment();
  float3 d=normalize(p-float3(0,14,-5.5));
  float3 refl=reflect(-view,d),down=refract(-view,d,.655f);
  float rim=powr(1-saturate(dot(d,view)),3.7f);
  float3 reflected=chamber.sample(edge,refl).rgb;
  float ready=smoothstep(2.5f,3.f,u.region.y);
  float3 col=float3(.0016,.0031,.0068);
  // Clouds drift in the depth of the polished stone, beneath the windows.
  for(int i=0;i<5;i++){
   float3 q=d+down*(float(i)*.29+.10);
   float2 r=q.xy+.22*q.z;
   float a=length(r)*2.31+t*.097+q.z*1.57;
   r=float2(dot(r,float2(cos(a),-sin(a))),dot(r,float2(sin(a),cos(a))));
   float f=fb(r*2.6+.34*fb(r*6-.054*t)+q.z*.19+.031*t);
   float vapour=exp(-abs(f-.547)*35.)*smoothstep(.35f,.87f,fb(r*2.37+.06*t+q.z));
   float3 tint=mix(float3(.165,.295,.355),float3(1.08,.37,.112),smoothstep(.53f,.87f,noise2(r*1.37-q.z*.62)));
   col+=tint*vapour*(.012+.108*ready);
  }
  col+=reflected*(.26+rim*.59);
  col+=float3(.084,.122,.135)*rim;
  col+=float3(.71,.88,1)*powr(saturate(dot(normalize(float3(-.61,.55,.57)),refl)),460.f)*1.7;
  return float4(air(col,p,u),1);
 }
 if(kind==171||kind==180||kind==190){
  float2 w=kind==171?float2((p.x+.32*p.z)*3.1,p.y*.26+t*1.32):p.xz*1.8+t*.55;
  float soft=fb(w*float2(.23,1.16));
  float ribbons=fb(w+float2(soft*.62,t*.67));
  float spume=fb(w*float2(4.32,1.39)+soft*1.34+t*.42);
  float weight=saturate(.7*ribbons+.74*spume+.62*soft-.57);
  float3 water=mix(float3(.08,.245,.295),float3(1.18,1.325,1.352),weight);
  if(kind==171 && u.region.x==1){
   float plume=fb(float2(p.x*.81+p.z*.18,p.y*.13+t*.84)+soft*.33);
   float lace=fb(float2(p.x*6.2+p.z*.27,p.y*.75+t*5.4)+.36*plume);
   float froth=saturate(.19+.55*plume+.46*lace+.32*(weight-.62));
   froth+=.18*(1-smoothstep(.8f,5.f,p.y));
   water=mix(float3(.116,.19,.235),float3(.99,1.11,1.19),saturate(froth));
  }
  if(kind==190)water=mix(float3(.38,.62,.68),float3(1.24),weight);
  if(kind==180)water=float3(.061,.246,.274)*(.44+weight);
  water*=mix(float3(.91,.95,1),float3(.13,.24,.42),night)*(.62+.41*sunlight(p,geom,u,sh));
  return float4(air(water,p,u),1);
 }
 bool rock=v.tag.z>.92, leafy=v.tag.a>.51&&v.tag.a<.89;
 bool wood=v.tag.g>.1&&v.tag.g<.55, sail=v.tag.g>.9;
 bool brass=v.tag.g>.01&&v.tag.g<.087;
 bool built=v.tag.z>.20&&v.tag.z<.39;
 bool ground=abs(geom.y)>.59;
 bool coast=u.region.x<.5;
 bool valley=u.region.x>.5 && u.region.x<1.5;
 bool quay=coast && built && p.y>2.01 && p.y<2.166 &&
     ((p.z>=-3 && p.z<25.564 && abs(p.x-5.8+.0093*sq(p.z-5))<3.28) ||
      (p.z<=-3 && length(p.xz-float2(5.2048,-3))<3.32));
 bool westStairs=coast && built && abs(p.x)<5.434 && p.z>33.96 && p.z<=53.01 && p.y>=2.14;
 float deckX=valley ? p.x-3.4*sq(sin((p.z-12)*.09239978)):p.x;
 bool bridge=valley && p.z>12 && p.z<46 && abs(deckX)<3.21 &&
     abs(p.y-8.6-2.2*sin((p.z-12)*.09239978))<.05;
 bool flagstone=westStairs||quay||bridge;
 bool stonePath=flagstone || (ground && ((coast && built && (abs(p.y-2.144)<.016 || abs(p.y-12.15)<.038)) ||
     (valley && kind==0 && (abs(p.y-8.60)<.016 || abs(p.y-15.82)<.031 ||
      (abs(p.x+(3-p.z)*6/11)<4.17 && p.z<=3.02 && p.z>=-8.05 && p.y>8.59 && p.y<15.86)))));
 float3 rest=p;
 if(v.tag.z>.142&&v.tag.z<.18)rest.z+=u.voyage.x;
 float2 uv=ground?rest.xz:(abs(geom.z)>.62?rest.xy:rest.zy);
 float2 tc=uv;
 float footprint=max(length(dp),length(dq));
 float closeDetail=1-smoothstep(.012f,.092f,footprint);
 float nearFade=1-smoothstep(8.f,83.f,dist);
 float detail=fb(uv*1.23+.15*fb(uv*1.61));
 float grain=fb(uv*8.73+.42*detail);
 float2 bump=0;float rough=.79, relief=0, film=0;
 float lamp=v.tag.r;
 float3 glint=float3(.032);
 if(u.region.x>.5&&u.region.x<1.5 && abs(p.x+6)<.85 && abs(p.z+21.67)<.514 && p.y>16.96 && p.y<17.3){
  rough=.8;
  base*=.717+.263*grain;
  relief=.00028*grain;
 }else if(kind==72){
  // Continuous world-space calcite follows the folds of the carved ribs.
  float2 q=float2(.53*p.x+.39*p.z+.16*p.y,.96*p.y-.29*p.z+.21*p.x);
  float fold=fb(q*.71+.29*detail);
  float layer=fb(q*float2(.72,2.18)+float2(.23,.62)*fold+.079*grain);
  float vein=abs(layer-.48);
  float band=exp(-17*vein), line=exp(-102*vein)*closeDetail;
  float2 cut=uv*.38;
  float mineral=luma(rockD.sample(scan,cut).rgb);
  float pores=1-smoothstep(.054f,.216f,mineral);
  float bloom=exp(-46*abs(layer-.54));
  base*=mix(float3(1.01,1,.983),float3(.64,.73,.8),.62*band+.31*line);
  base*=.964+.1*bloom+.087*(grain-.44)+.32*(mineral-.26)-.1*pores;
  tc=uv;
  bump=(rockN.sample(scan,cut).xy*2-1)*.154;
  bump+=(marbleN.sample(scan,uv*.175).xy*2-1)*.54;
  bump*=closeDetail;
  rough=.395+.19*detail+.097*band+.08*pores;
  relief=closeDetail*(.002*grain+.0018*mineral-.0011*line+.0006*bloom);
 }else if(kind==130){
  float2 w=uv*float2(.23,.119);
  float pressure=fb(w*4+.175*detail);
  float fault=exp(-abs(fb(w*.83+.38*pressure)-.51)*144.)*closeDetail;
  float strata=fb(w*float2(2.4,27.1)+.48*pressure);
  float inclusion=smoothstep(.53f,.68f,strata)*closeDetail;
  float facets=smoothstep(.56f,.6f,pressure);
  base*=.47+.51*detail+.27*facets+.12*grain;
  base+=float3(.019,.027,.041)*(fault+.31*inclusion);
  tc=w;
  bump=(marbleN.sample(scan,tc).xy*2-1)*.16;
  rough=.215+.22*detail-.05*facets+.079*inclusion;
  glint=float3(.072,.084,.113);
  relief=.00043*grain+.0014*facets-.0009*fault;
  if(p.y>83.68 && p.y<83.71 && ground){
   // Hewn roof flags. An inset double drainage channel follows the parapet.
   float2 q=p.xz*.47;
   q.x+=floor(q.y)*.5;
   float2 edgeDist=.5-abs(fract(q)-.5);
   float seam=smoothstep(.008f,.034f,min(edgeDist.x,edgeDist.y));
   float rim=abs(max(abs(p.x),abs(p.z))-7.21);
   float gutter=1-smoothstep(.02f,.108f,abs(rim-.206));
   base*=.49+.57*seam+.23*hash(floor(q));
   base+=float3(.051,.071,.085)*smoothstep(.44f,.65f,rim)*(.36+detail);
   base*=1-.56*gutter;
   relief+=.028*seam-.049*gutter;
   rough=.32+.32*detail;
  }
 }else if(kind==73 || kind==105){
  float across=abs(geom.x)>abs(geom.z)?p.z:p.x;
  tc=float2(across,p.y);
  if(u.region.x==9){
   float strand=fb(tc*float2(12.3,.68)+.29*detail);
   float reed=fb(tc*float2(71.,1.94)+strand);
   base*=.72+.51*strand+.32*(reed-.52)*closeDetail;
   rough=.79+.15*grain;
   relief=(.008*strand+.0027*reed)*closeDetail;
  }else{
   float row=p.y*3.34;
   float2 q=float2(across*2.74+.5*floor(row),row);
   float2 local=fract(q);
   float edge=min(min(local.x,1-local.x),local.y);
   float joint=1-smoothstep(.009f,.044+footprint*1.1,edge);
   float overlap=exp(-local.y*12);
   float wash=fb(float2(across*.84,p.y*.17)+.18*detail);
   float tile=hash(floor(q));
   float course=1-smoothstep(.04f,.24f,footprint);
   float weather=luma(rockD.sample(scan,tc*.17).rgb);
   base*=.61+detail*.24+.34*wash+.33*weather+course*(.27*(tile-.5)-.21*overlap-.36*joint);
   if(kind==73)base*=float3(.74,.765,.798);
   relief=closeDetail*(.009*local.y-.004*joint+.0013*grain);
   bump=(rockN.sample(scan,tc*.41).xy*2.-1.)*.2*closeDetail;
   rough=.49+.21*wash;
   glint=float3(.056,.062,.069);
  }
 }else if(kind==223){
  base=mix(base,float3(.94,.967,1.),.22f)*(.59+.58*detail+.17*grain);
  relief=.027*grain+.044*detail;
 }else if(kind==157){
  float weft=fb(uv*float2(48,4))-.49;
  float nap=1-smoothstep(.003f,.017f,footprint);
  base*=.73+.48*grain+.26*weft*nap;
  relief=.0009*grain+.0008*weft*nap;
  rough=.87;
 }else if(rock){
  n=normalize(mix(n,geom,.35f));
  float2 q=float2(p.x*.72+p.z*.67+p.y*.32,p.y*.8-p.z*.26+p.x*.21);
  float mid=fb(q*1.52+.66*grain);
  float ridge=abs(fb(q*float2(.51,1.37)+mid+.33*detail)-.49);
  float crack=smoothstep(.001f,.062f,ridge);
  float moss=smoothstep(.695f,.942f,fb(q*.33)+.31*n.y+.25*mid+.19*(grain-.5));
  tc=uv*float2(.096,.119)+.038*q;
  float stone=luma(rockD.sample(scan,tc).rgb);
  float extra=luma(rockD.sample(scan,tc*2.59+.32).rgb);
  bump=(rockN.sample(scan,tc).xy*2-1)*.84;
  float k=.285+(.42+grain*.75)*crack*(.14+mid*1.39);
  base=mix(base,float3(.079,.092,.096),.135f)*clamp(.036+1.68*stone+.95*extra,.29,1.83);
  if(u.region.x<12.5)base=mix(base,float3(.028,.067,.021)*(.29+1.57*grain),moss*.83);
  else base*=.59;
  base*=k*smoothstep(-.94f,.97f,p.y)*(.78+.46*smoothstep(.26f,.79f,fb(uv*.3+mid)));
  if(((u.region.x>1.5 && u.region.x<2.5) || u.region.x==9 || u.region.x==10) && p.y>53){
   float3 drift=p*.14;
   float2 cut=float2(drift.x+.76*drift.z+.22*drift.y,drift.y-.25*drift.x);
   float sheet=fb(cut*.51+fb(cut*1.37)*.21);
   float ice=smoothstep(76.f,118.f,p.y+29*(abs(n.y)-.51)+39*(sheet-.49)+11*(detail-.47));
   ice*=smoothstep(.19f,.57f,.36*grain+.31*sheet+.61*abs(n.y));
   base=mix(base,float3(.71,.81,.895)*(.59+.36*sheet+.31*mid),ice);
  }
  relief=.023*mid+.014*crack+.009*grain;
 }else if(leafy){
  if(valley)base=mix(base,luma(base)*float3(.74,.862,.794),.39)*.78;
  float spray=noise2(float2(p.x+.89*p.z,p.y)*12.7);
  if(spray<.26 && v.tag.a>.59)discard_fragment();
  base*=.26+.83*grain+.34*spray;
 }else if(sail){
  base*=.81+.26*detail+.053*grain;
  relief=noise2(uv*119)*.00065;
 }else if(brass){
  rough=.34+.15*grain;
  base*=.34+.18*grain;
  glint=float3(.54,.35,.145)*(.53+.8*detail);
  relief=.0008*grain;
  {
   // Exposed bronze oxidises along the runoff, leaving polished high points.
   float3 alloy=rockD.sample(scan,uv*.73).rgb;
   float oxide=.81*smoothstep(.635f,.808f,.37*detail+.32*grain+.31*fb(uv*2.24)+.34*luma(alloy));
   float rub=smoothstep(.17f,.52f,alloy.r);
   base=mix(base*(.73+.49*rub),float3(.038,.128,.111)*(.41+grain),oxide*.84);
   rough=clamp(.48-.179*rub+.35*oxide,.28,.84);
   glint=mix(glint,float3(.048,.079,.071),oxide);
   bump=(rockN.sample(scan,uv*.73).xy*2-1)*.14;
   relief+=.00074*oxide;
  }
 }else if(wood){
  tc=(ground?rest.zx:float2(rest.z+.3*rest.x,rest.y))*float2(.31,.178);
  float timber=luma(oakD.sample(scan,tc).rgb);
  bump=(oakN.sample(scan,tc).xy*2-1)*.75;
  rough=.55+.16*grain;
  float oak=fb(tc*float2(4,70)+detail);
  base*=(.66+.49*oak+.23*grain)*(.18+timber*1.94);
  relief=.0024*oak;
  if(!coast){
   float shake=abs(fb(tc*float2(28.,2.4)+.39*detail)-.51);
   float split=exp(-89*shake)*smoothstep(.49f,.71f,grain)*closeDetail;
   base*=1-.27*split;
   relief-=.0029*split;
   rough+=.13*split;
  }
  if(kind==143){
   float2 grainUV=float2((p.x*.73+p.z*.69)*.84,p.y*.11);
   tc=grainUV*float2(.41,.78);
   bump=(rockN.sample(scan,tc).xy*2-1)*.69;
   base=v.col*(.74+.44*grain);
   float grooves=fb(grainUV*6+.53*fb(grainUV*3));
   float ridges=abs(.49-fb(grainUV*11.+.88*grooves));
   float split=smoothstep(.011f,.09f,ridges);
   float moss=smoothstep(.47f,.69f,detail*.31+grooves*.61+.32*max(.0f,n.y));
   base*=.23+.74*grooves+.47*split;
   if(u.region.x>=3 && u.region.x<=8)base=mix(base,float3(.023,.067,.014)*(.45+.9*grain),moss*(u.region.x==8?.71:.37));
   relief+=.014*split+.019*grooves+.008*grain;
  }
 }else if(kind==69){
  base*=.25+.28*grain;
  rough=.94;
 }else if(kind==68 || kind==70 || (stonePath && lamp<.009 && v.tag.a<.5)){
  // Keep each slab's material in world space. Its local coordinates describe
  // edge wear only. Derivatives never cross the random offsets between stones.
  bool laid=kind==68||kind==70;
  bool stair=u.region.x<.5&&p.z>33.97&&p.z<53.02&&abs(p.x)<5.45;
  float2 plane=ground?p.xz:(abs(geom.z)>.62?p.xy:p.zy);
  float2 dx=dfdx(plane),dy=dfdy(plane);
  float pixel=max(length(dx),length(dy));
  float fine=1-smoothstep(.003f,.033f,pixel);
  float mid=1-smoothstep(.021f,.128f,pixel);
  float2 cellSize=float2(1.16,.64);
  float2 grid=plane/cellSize;
  float rowId=floor(grid.y);
  grid.x=grid.x*(.908+.18*hash(float2(rowId,17)))+hash(float2(rowId,41));
  float2 tile=laid?v.paving.xy:fract(grid);
  float seed=laid?v.paving.z:hash(floor(grid));
  float2 offset=float2(seed,hash(float2(seed,20.1)));
  float2 pos=plane+offset*13.12;
  float2 metres=kind==68?float2(stair?1.51:.956,stair?.37:.50):cellSize;
  if(laid && u.region.x==4)metres=float2(.38,.25);
  if(laid && valley && p.x>15.63 && p.x<25.6 && abs(p.z-9.25)<1.6)metres=float2(.31,3.1);
  if(laid && valley && p.z<3 && p.z> -8)metres.y=.275;
  // The photographed marble sheet contains joint lines. Sample inside one
  // unbroken block so only the geometry defines the seams between slabs.
  float2 swatch=seed<.29 ? float2(.021,.015) : seed<.58 ? float2(.487,.24) :
                 seed<.78 ? float2(.341,.468) : float2(.692,.726);
  float2 size=seed<.29 ? float2(.281,.165) : seed<.58 ? float2(.188,.16) :
              seed<.78 ? float2(.29,.156) : float2(.211,.16);
  float2 stoneUV=swatch+size*tile;
  float2 mx=dx*size/metres,my=dy*size/metres;
  float scanTone=luma(marble.sample(scan,stoneUV,gradient2d(mx,my)).rgb);
  float scanRough=marbleR.sample(scan,stoneUV,gradient2d(mx,my)).r;
  float2 chisel=marbleN.sample(scan,stoneUV,gradient2d(mx,my)).xy*2-1;
  float2 margins=min(tile,1-tile)*metres;
  float border=min(margins.x,margins.y);
  bool plain=(!laid&&flagstone);
  if(plain)border=.13;
  float2 detailUV=pos*.78;
  float2 largeUV=pos*.257;
  float stone=luma(rockD.sample(scan,largeUV,gradient2d(dx*.257,dy*.257)).rgb);
  float grit=luma(rockD.sample(scan,detailUV,gradient2d(dx*.78,dy*.78)).rgb);
  float2 pores=rockN.sample(scan,detailUV,gradient2d(dx*.78,dy*.78)).xy*2-1;
  float2 cuts=rockN.sample(scan,largeUV,gradient2d(dx*.257,dy*.257)).xy*2-1;
  float flecks=smoothstep(.26f,.53f,grit);
  float pits=(1-smoothstep(.07f,.225f,grit))*(.38+.62*fine);
  float chip=smoothstep(.36f,.69f,grain+.35*(stone-.31));
  float nick=smoothstep(.27f,.67f,chip+.4*pits);
  float sd=border-.009*nick-.004*(grit-.25);
  float soft=.001+.46*pixel;
  float joint=(laid||plain)?0:(1-smoothstep(.003f-soft,.007f+soft,sd))*mid;
  float bevel=(1-smoothstep(-soft,.021+.8*soft,sd))*mid;
  float rim=(1-smoothstep(.005,.065+soft,sd))*mid;

  // Two scales of folded mineral bands, cut in different directions on each block.
  float2 axis=normalize(float2(1.,(seed-.5)*2.5));
  float2 across=float2(-axis.y,axis.x);
  float2 q=float2(dot(pos,axis),dot(pos,across))*float2(.91,2.36);
  float warp=fb(q*.73+detail*.47);
  float path=fb(q+float2(.39,.83)*warp+.22*grain);
  float fault=abs(path-.496+.085*(stone-.3));
  float vein=(1-smoothstep(.002f,.014+.37*pixel,fault))*mid;
  float cloud=exp(-fault*16.)*mid;
  float calcite=exp(-abs(path-.57)*67.)*mid;
  float cleft=smoothstep(.51f,.70f,warp+.062*grain)*vein;
  float patina=smoothstep(.34f,.74f,detail*.73+.33*grain+.18*(stone-.25));
  float trench=clamp(.118*rim+.125*bevel+.48*joint+.23*cleft,0.f,.79f);
  float3 pearl=mix(float3(.84,.903,.97),float3(1.028,1.,.94),offset.y);
  float3 ash=mix(float3(.57,.645,.684),float3(.805,.804,.761),seed);
  float3 mineral=mix(pearl,ash,cloud*.82+.17*patina);
  float lightness=.847+.22*seed+.30*(detail-.49)+.50*(stone-.30)+.24*(grit-.30);
  lightness+=.165*calcite+.084*flecks-.158*vein-.19*pits-.092*patina;
  lightness+=clamp(1.29*(scanTone-.615),-.22f,.158f)*mid;
  base*=mineral*clamp(lightness,.43,1.34)*(1-trench);
  float moss=rim*patina*smoothstep(.28f,.74f,grain+chip*.16)*(.36+.31*rain);
  base=mix(base,float3(.072,.090,.052)*(.67+.8*grit),moss);
  if(u.region.x<.5&&p.y<2.4)base*=mix(float3(1),float3(.64,.79,.817),patina*.56);

  // Large-scale wear, stone pores and wetness affect the highlights independently.
  tc=plane;
  bump=(cuts*(.191+.21*rim)+pores*(.237+.31*chip+.16*pits)*fine+chisel*1.14)*mid;
  bump.y=-bump.y;
  relief=mid*(.0041*grain+.0019*stone+.0014*detail-.0014*cleft-.0012*pits*fine+.0021*scanTone);
  relief-=.003*bevel+.003*joint+.0024*rim;
  n=normalize(mix(n,geom,kind==70?.68:(laid?.87:.4)));
  if(u.up.w>0 && ground && abs(p.y-u.up.w)<.04){
   float pool=fb(plane*.59+float2(.17,.09)*detail);
   film=smoothstep(.31f,.653f,pool+.143*(grain-.45))*(1-.70*rim);
   base*=1-.32*film;
   bump*=1-.65*film;
   relief*=1-.48*film;
  }
  rough=clamp(.36+.16*offset.y+.16*patina+.16*pits+.14*rim-.092*calcite+.12*(grit-.25)+.38*(scanRough-.39),.35,.91);
  rough=mix(.674f,rough,mid)+rain*(.12+.067*rim-.178*film);
  glint=mix(float3(.034,.036,.038),float3(.054,.056,.058),rain*(1-rim));
 }else if(!coast && v.tag.a<.9 && lamp<.009){
  // Cut ashlar. Stagger the joints without varying the texture derivatives.
  float2 block=ground?float2(1.21,.76):float2(1.08,.49);
  if(u.region.x==10 || u.region.x==12)block*=1.24;
  float2 grid=uv/block;
  grid.x+=.5*floor(grid.y);
  float2 margins=(.5-abs(fract(grid)-.5))*block;
  float cell=hash(floor(grid));
  float2 cut=uv*.34;
  float grit=luma(rockD.sample(scan,cut).rgb);
  float depth=min(margins.x,margins.y)-.012*(grain-.47)-.009*(grit-.28);
  float joint=(1-smoothstep(.001f,.01+.52*footprint,depth))*closeDetail;
  float wear=(1-smoothstep(.003f,.057+footprint,depth))*closeDetail;
  float rainLine=fb(float2((p.x+.81*p.z)*2.51,p.y*.23)+.18*detail);
  float stain=smoothstep(.445f,.798f,.69*rainLine+.34*grain+.14*wear);
  base*=.91+.16*cell+.26*(detail-.49)+.42*(grit-.31);
  base*=1-.49*joint-.15*wear-.21*stain;
  if(valley)base=mix(base,luma(base)*float3(1.038,1.043,1.069),.71);
  if(u.region.x==10 || u.region.x==12)base=mix(base,float3(.043,.067,.041)*(.94+grain),stain*wear*.61);
  bump=(rockN.sample(scan,cut).xy*2-1)*(.31+.23*wear)*closeDetail;
  relief=closeDetail*(.006*grit+.003*grain)-.005*wear-.007*joint;
  rough=.61+.16*stain+.15*wear;
 }else if(v.tag.a<.9&&lamp<.009){
  float2 tile=uv*(ground?float2(1.08,1.74):float2(.92,2.19));
  tile.x+=.5*fmod(floor(tile.y)+256.f,2.f);
  float2 cell=floor(tile),slab=fract(tile);
  float2 span=abs(slab-.5);
  float border=max(span.x,span.y),variation=hash(cell);
  float joint=smoothstep(.476f,.499f,border+.02*(grain-.5))*clamp(1-dist*.011,.18,1.);
  float wear=smoothstep(.414f,.507f,border+.133*(grain-.55));
  tc=variation<.33 ? float2(.027,.016)+slab*float2(.289,.17) :
     variation<.66 ? float2(.48,.23)+slab*float2(.193,.19) :
     variation<.84 ? float2(.34,.467)+slab*float2(.307,.19) :
                     float2(.691,.719)+slab*float2(.223,.187);
  float vein=luma(marble.sample(scan,tc).rgb);
  float gloss=marbleR.sample(scan,tc).r;
  bump=(marbleN.sample(scan,tc).xy*2-1+float2(.02,.023))*1.92;
  bump.y*=-1;
  float fault=abs(fb(uv*float2(1.08,1.69)+.73*detail+.062*grain+variation*4)-.51);
  float trace=.047*exp(-19*fault)+.115*(1-smoothstep(.001f,.015f,fault));
  vein=clamp(.605+2.03*(vein-.607)-trace*nearFade,.24,.822);
  rough=clamp(.076+.89*gloss+.18*wear+.13*joint+(ground?0:.125),.27,.96);
  float runoff=fb(float2((p.x+.867*p.z)*2.61,p.y*.28)+grain*.32);
  float weathering=(.83+.093*variation+.178*grain+.142*(detail-.5))*(1-joint*.59-.164*wear);
  if(!ground)weathering*=.68+.63*runoff;
  if(!ground&&p.y<2.13)weathering*=.39+.61*smoothstep(.35f,2.08f,p.y+runoff*.58);
  float tide=fb(rest.xz*.21+rest.y*.16);
  if(u.region.x<.5){
   float salt=saturate((3.56-p.y)*.46)*smoothstep(.36f,.82f,tide+.14*(grain-.5));
   base*=mix(float3(1),float3(.54,.65,.657),salt);
   rough-=.23*salt;
  }
  base*=weathering*clamp(.065+1.49*vein,.54,1.26)*(ground?.915:1.);
  relief=.004*grain+.001*detail-.008*wear-.008*joint+.006*vein;
 }
 float2 gx=dfdx(tc),gy=dfdy(tc);
 float3 a=cross(dq,geom),b=cross(geom,dp);
 float3 T=a*gx.x+b*gy.x,B=a*gx.y+b*gy.y;
 float inv=rsqrt(max(1e-13f,max(dot(T,T),dot(B,B))));
 float3 mapN=(T*bump.x+B*bump.y)*inv;
 float det=dot(dp,a);
 float3 micro=(a*dfdx(relief)+b*dfdy(relief))/max(1.e-9f,abs(det));
 n=normalize(n+sign(det)*(mapN*.93-clamp(micro,-.44f,.44f)*.61));
 rough=clamp(rough-.31*rain+.115*(grain-.5),.136,1.);
 if(!coast)rough=max(rough,.185+.217*(1-closeDetail));
 if(kind==68 || kind==70 || brass){
  float3 nx=dfdx(n),ny=dfdy(n);
  rough=sqrt(min(1.f,rough*rough+min(.112f,.31*(dot(nx,nx)+dot(ny,ny)))));
 }
 float metalCoverage=brass?1.f:0.f;
 float contact=1;
 float3 shadowNormal=geom;
 if(coast && (kind==69 || kind==70) && view.y>.015){
  float radius=p.y<8?3.13:4.46;
  float2 centre=float2(0,p.y<8?29.41:61.25);
  if(distance(p.xz,centre)<radius+1.35){
   // Project onto the finished surface so the metal bridges recessed joints.
   float2 slope=view.xz/view.y;
   float2 face=p.xz+slope*((p.y<8?2.148:12.152)-p.y);
   float2 dx=dp.xz-slope*dp.y,dy=dq.xz-slope*dq.y;
   float wear=luma(rockD.sample(scan,face*.73,gradient2d(dx*.73,dy*.73)).rgb);
   float2 marks=rockN.sample(scan,face*.73,gradient2d(dx*.73,dy*.73)).xy*2-1;
   float2 inlay=compassRose((face-centre)/radius,dx/radius,dy/radius,grain,detail,rain,
                            wear,marks,base,n,rough,glint);
   metalCoverage=inlay.x;
   shadowNormal=mix(geom,float3(0,1,0),inlay.y);
   contact=1-inlay.y;
   if(u.up.w>0 && abs(p.y-u.up.w)<.04)film=mix(film,.18f,inlay.y);
  }
 }
 if((valley || u.region.x==2) && view.y>.025 && (kind==68 || kind==69 || kind==70 ||
      (bridge && kind==0 && abs(deckX)<1.4 && abs(p.z-29)<1.4))){
  int motif=0;
  float2 centre=0;
  float height=0;
  float grade=0;
  if(valley){
   if(abs(p.z-6.93)<4 && abs(p.x)<4 && abs(p.y-8.60)<.05){
    motif=1;centre=float2(0,6.93);height=8.602;
   }else if(bridge && abs(deckX)<1.6 && abs(p.z-29)<1.6){
    motif=2;centre=float2(3.4,29);
    height=8.60+2.20*sin((p.z-12)*.09239978);
    grade=.2032795*cos((p.z-12)*.09239978);
   }else if(abs(p.x+6)<1.7 && abs(p.y-15.82)<.04 && p.z< -9 && p.z> -19.43){
    motif=3;centre=float2(-6,-10.7-3.53*round((-p.z-10.7)/3.53));height=15.822;
   }
  }else if(abs(p.y-12)<.04 && abs(p.x)<5 && abs(p.z+5.5)<5){
   motif=4;centre=float2(0,-5.5);height=12.002;
  }
  if(motif!=0){
   float2 slope=view.xz/max(.025f,view.y-view.z*grade);
   float2 face=p.xz+slope*(height-p.y);
   float2 dx=dp.xz-slope*(dp.y-grade*dp.z),dy=dq.xz-slope*(dq.y-grade*dq.z);
   float wear=luma(rockD.sample(scan,face*.73,gradient2d(dx*.73,dy*.73)).rgb);
   float2 marks=rockN.sample(scan,face*.73,gradient2d(dx*.73,dy*.73)).xy*2-1;
   float inlay=inlandDial(motif,face-centre,dx,dy,grain,wear,marks,base,n,rough,glint);
   metalCoverage=inlay;
   contact=1-inlay;
   shadowNormal=mix(geom,normalize(float3(0,1,-grade)),inlay);
   film*=1-inlay;
  }
 }
 base*=1-.237*rain;
 float vis=sunlight(p,shadowNormal,u,sh);
 float3 h=normalize(view+sun);
 float nv=saturate(dot(n,view)),nl=saturate(dot(n,sun)),nh=saturate(dot(n,h));
 float alpha=sq(sq(rough));
 float ggx=alpha/(3.14159*sq(nh*nh*(alpha-1)+1)+.00001);
 float k=sq(rough+1)/8;
 float3 fres=glint+(1-glint)*powr(1-saturate(dot(h,view)),5.f);
 float3 spec=fres*ggx/max(.011f,4*(nv*(1-k)+k)*(nl*(1-k)+k));
 float3 hemi=mix(float3(.162,.184,.21),float3(.414,.498,.58),saturate(n.y*.47+.53));
 hemi*=mix(float3(1),float3(.74,.88,1.02),1-day);
 hemi=mix(hemi,float3(.066,.113,.246)*(.57+.44*n.y),night);
 hemi+=float3(.11,.106,.099)*saturate(dot(n,float3(-.38,.39,.81)))*(1-.83*night);

 float3 direct=u.sunColor.xyz*vis*nl;
 if(valley){
  // Steep valley walls block much of the sky along the sides of the ravine.
  float exposed=.52+.48*smoothstep(6.f,32.f,p.y);
  float openSky=exposed*(.68+.32*abs(n.y));
  float occludedSky=mix(.52f,1.f,openSky);
  hemi*=mix(1.f,occludedSky,day);
  direct*=mix(float3(1),float3(1.24,1.18,1.093),day);
 }
 if(u.region.x>.5 && day>.5){
  // Soft cloud shade. Keep the foreground trees and terraces sunlit.
  float shade=fb((p.xz-sun.xz*p.y/max(.22f,sun.y))*.014+float2(t*.0023,1.7));
  direct*=.54+.53*smoothstep(.284f,.606f,shade);
  hemi*=.917;
 }
 float3 color=base*(hemi+direct)+min(spec,3.f)*direct*2.71;
 if(u.region.x>.5&&u.region.x<1.5){
  float hall=smoothstep(6.f,12.f,-p.z)*(1-smoothstep(7.f,12.f,abs(p.x+6)))*(1-smoothstep(24.2f,33.2f,p.y));
  float3 d=p-float3(-6,17.71,-21.67);
  float starlight=1./(.46+dot(d,d)*.54);
  float3 fire=float3(-7.17,16.53,-23.02)-p;
  float flicker=1.+.06*sin(7.6*t)+.035*sin(11.11*t)+.03*cos(17.23*t);
  color+=base*float3(.54,.309,.157)*hall*(.32+.39*night);
  color+=float3(1.,.401,.112)*flicker*hall*(base+.012)*4.25*(.27+.68*saturate(dot(n,normalize(fire))))/(.44+dot(fire,fire)*.61);
  color+=float3(.49,.76,1.)*(base+.064)*starlight*(u.region.y>3.5?0.44:.25);
 }
 if((u.region.x>1.5 && u.region.x<2.5)){
  float room=(1-smoothstep(10.f,13.f,max(abs(p.x),abs(p.z))))*smoothstep(10.4f,12.05f,p.y)*(1-smoothstep(24.f,34.f,p.y));
  float3 d=p-float3(0,14,-5.5);
  float charge=smoothstep(2.5f,3.f,u.region.y);
  float arc=1./(.38+dot(d,d)*.21);
  color*=mix(1.f,.49f,room);
  color+=room*(base+.003)*(float3(.073,.114,.162)+float3(.055,.105,.145)*arc*(.32+charge*.63));
  float3 lamps=float3(abs(p.x)-7.6,p.y-14,fract((p.z+1.77)/4.33)*4.33-2.165);
  float warm=room*(.694+.064*sin(6.2*t+p.x))*3.55/(1.28+.79*dot(lamps,lamps));
  color+=base*float3(1,.493,.189)*warm;
  // Spill from the sconces, strongest on the edges of the parchment and wood.
  float3 deskLight=float3(-7.11,13.57,.94)-p;
  color+=room*base*float3(1.,.48,.16)*(.72+.071*sin(8*t))*
   (.31+.69*saturate(dot(n,normalize(deskLight))))/(.42+dot(deskLight,deskLight)*.49);
  if(kind==130){
   float rimSun=powr(1.f-nv,2.3f)*saturate(dot(n,sun)+.08)*vis;
   color+=u.sunColor.xyz*rimSun*.93*(1-room);
   float3 r=reflect(-view,n);
   float sky=smoothstep(-.36f,.94f,r.y);
   float3 tint=mix(float3(.056,.088,.128),float3(.221,.331,.507),sky)*(1-night*.75);
   color+=tint*(.095+.447*powr(1-nv,3.f))*(1-room*.91)*(.59+.62*detail);
   color+=float3(.004,.011,.018)*charge*exp(-length(p.xz-float2(0,-5.5))*1.71)*room;
  }
  if(lamp>.04&&lamp<.7) color+=float3(.62,.33,.118)*lamp*(.93+.27*sin(t*.8+p.x));
 }
 if(u.region.x==6){
  float light=exp(-abs(p.z-.4)*1.14-abs(p.y-4.)*.41-abs(p.x)*.23);
  color+=float3(.052,.13,.26)*light*(.21+detail);
 }
 if(u.region.x==14){
  float rim=length(p.xz-float2(0,-20));
  float reflectedHeat=exp(-abs(p.y-77.f)*.16-rim*.036);
  color+=float3(.92,.12,.011)*reflectedHeat*(.13+.93*grain)*(1.+.21*sin(t*3.11+p.x));
 }else if(u.region.x==13){
  color+=float3(.006,.068,.058)*(.29+.81*grain)*exp(-abs(p.y-26.f)*.055);
 }
 // Refraction patterns on vertical stones and the lower strakes near the water.
 if(u.region.x<.5 && p.y<2.35 && !ground){
  float2 waterUV=float2(p.x+p.z*.88,p.y)*float2(1.14,2.04);
  float wav=fb(waterUV+float2(.26,-.13)*t+.28*fb(waterUV*3+t*.55));
  float focus=exp(-abs(wav-.52)*39.);
  color+=base*float3(.24,.53,.55)*(.17+focus)*smoothstep(.01f,.24f,p.y)*(1-smoothstep(.2f,2.35f,p.y))*(1-night*.88);
 }
 if(rain>.05 && ground && !leafy){
  float pool=smoothstep(.44f,.74f,detail+.08*grain);
  color+=float3(.062,.093,.12)*pool*(.13+.87*powr(1-nv,2.f));
  if(film>.001){
   float2 reflectedUV=v.pos.xy*u.screen.zw+float2(dot(n,u.right.xyz),dot(n,u.up.xyz))*.19;
   float2 spread=(.002+.013*rough)*float2(.52,1.);
   float3 mirror=rainMirror.sample(edge,reflectedUV).rgb*.40;
   mirror+=rainMirror.sample(edge,reflectedUV+spread).rgb*.15;
   mirror+=rainMirror.sample(edge,reflectedUV-spread).rgb*.15;
   spread.x=-spread.x;
   mirror+=rainMirror.sample(edge,reflectedUV+spread).rgb*.15;
   mirror+=rainMirror.sample(edge,reflectedUV-spread).rgb*.15;
   color=mix(color,min(float3(1.45),mirror),film*(.147+.61*sq(1-nv)));
  }
 }
 if(leafy)color+=base*(.08+.34*saturate(dot(-n,sun)))*vis*(1-night*.9);
 color+=glint*(.06+.39*powr(1-nv,2.f))*(1-night*.71)*metalCoverage;
 if(sail)color+=mix(float3(1,.81,.531),float3(.98,.967,.848),day)*(.062+.285*powr(saturate(dot(-view,solar(u))),19.f))*(1-night)*(.96-.72*mist)*(.54+.61*grain);
 if(lamp>.9){
  float power=(.64+1.93*night+.57*mist)*(1-.91*day);
  if(u.region.x==7)power*=.58-.53*day;
  if(u.region.x==4)power=1.14+.085*sin(t*6.91+p.z*2.37);
  if((u.region.x>1.5 && u.region.x<2.5))power=.68+.061*sin(t*3.71+p.x);
  if(u.region.x>.5&&u.region.x<1.5&&distance(p,float3(-7.17,16.53,-23.02))<1.14)power=1.41+.166*sin(t*8.1+p.x*9.3);
  for(int j=0;j<3;j++){
   float4 light=j==0?u.lamp0:j==1?u.lamp1:u.lamp2;
   if(distance(p,light.xyz)<.49)power=light.w*(3.61+.21*sin(t*4.6));
  }
  color=mix(float3(.092,.121,.129),color,.16f)+float3(1,.659,.21)*power*2.8;
 }else if(lamp>.04) {
  float window=hash(floor(float2(p.x+p.z,p.y*.52)*.31));
  if(valley){
   float3 ray=reflect(-view,n);
   float glazing=fb(ray.xz*3.21+float2(uv.x*.211,uv.y*.132));
   float panes=sin(uv.x*3.71+glazing*.32)*cos(uv.y*2.9);
   float exterior=smoothstep(19.47f,22.48f,p.y)+smoothstep(12.f,19.f,abs(p.x+6));
   float light=.011+.075*smoothstep(.21f,.86f,glazing+.11*panes);
   color+=saturate(exterior)*float3(.51,.768,1)*light*(.81+.94*powr(1-nv,3.f))*(1-night);
  }
  color+=float3(1,.412,.097)*lamp*(.11+night*4.1+.33*mist)*(.31+window);
 }
 color+=base*(lightLamp(p,n,u.lamp0,t)+lightLamp(p,n,u.lamp1,t)+lightLamp(p,n,u.lamp2,t))*(1-.53*day);
 // In the opaque HDR pass, alpha weights the contact shade. A recessed
 // mortar joint should cast no screen-space shadow through a solid inlay.
 return float4(air(color,p,u),contact);
}
vertex Leaf treeVS(uint id [[vertex_id]],device const Sprig *a [[buffer(0)]],constant Frame &u [[buffer(1)]]){
 Sprig l=a[id];Leaf q;float3 p=l.p;
 p.x+=.036*(1+u.options.w)*sin(p.z*2+p.y*.45+u.eye.w*.96)*sin(u.eye.w*.43+p.y*.59);
 q.pos=u.pv*float4(p,1);
 q.rad=clamp(.64*l.radius*u.screen.y/length(u.up.xyz)/max(q.pos.w,.01f),1.3,55.);
 q.p=l.p;q.tint=float3(l.col.rgb)/255;return q;
}
fragment float4 treeFS(Leaf v [[stage_in]],float2 point [[point_coord]],constant Frame &u [[buffer(1)]],depth2d<float> sh [[texture(7)]]){
 float2 xy=point-.5;
 // Keep the leaf mask attached to the original branch as the canopy moves.
 float radius=length(xy);
 float leafDetail=1-smoothstep(.036f,.139f,fwidth(point.x));
 float d=.58*noise2(xy*8+v.p.xy*3.7)+.42*noise2(xy*float2(17,29)+v.p.yz*21);
 d=mix(.51f,d,leafDetail);
 if(d<.293+.72*smoothstep(.12f,.52f,radius))discard_fragment();
 float lit=sunlight(v.p,float3(0,1,0),u,sh);
 float3 rgb=v.tint*(.17+1.4*d)*(.46+.73*lit)*mix(float3(1,1,1),float3(.154,.225,.314),u.options.y);
 if(u.region.x==1)rgb=mix(rgb,luma(rgb)*float3(.74,.862,.794),.39)*.78;
 return float4(air(rgb,v.p,u),1);
}

float2 corner(uint id) { return float2(id==1?3:-1,id==2?3:-1); }
vertex Sky skyVS(uint id [[vertex_id]]) {
 float2 c=corner(id);return {float4(c,1,1),c};
}
float3 skyColor(float3 p,constant Frame &u) {
 float day=u.options.x,night=u.options.y,mist=u.options.z,rain=u.options.w;
 float sun=distance(p,solar(u));
 float y=max(p.y,-.06f);
 float3 col=mix(float3(.912,.557,.293),float3(.132,.238,.337),smoothstep(-.02f,.317f,p.y));
 col=mix(col,float3(.055,.115,.201),smoothstep(.237f,.73f,y));
 float3 blue=mix(float3(.702,.86,.998),float3(.081,.308,.655),smoothstep(-.044f,.363f,y));
 blue=mix(blue,float3(.028,.128,.356),smoothstep(.245f,.81f,y));
 float3 lunar=mix(float3(.166,.178,.297),float3(.012,.027,.096),smoothstep(-.06f,.296f,y));
 lunar=mix(lunar,float3(.003,.009,.038),smoothstep(.23f,.75f,y));
 col=mix(mix(col,blue,day),lunar,night);
 float2 q=p.xz/(.125+y)*float2(3,3.35)+u.eye.w*.003;
 float h=fb(q*.47);
 float layer=fb(q*.96+h*2.6)*.71+fb(q*5.14)*.204+fb(q*22.3)*.086;
 float cloud=smoothstep(.29f,.674f,layer*.71+.29*h)*smoothstep(-.057f,.044f,p.y);
 cloud=mix(cloud,smoothstep(.398f,.723f,layer)*smoothstep(-.04f,.14f,y),day);
 float light=powr(saturate(1-sun*1.05),4.5f);
 float3 halo=mix(float3(1,.65,.274),float3(.36,.59,1.),night);
 float3 clouds=mix(float3(.529,.482,.472),float3(.083,.134,.225),saturate(.23+y*2.39-.81*light+(layer-.48)*3));
 clouds+=halo*light*1.48;
 clouds=mix(clouds,clouds*.156,night);
 clouds=mix(clouds,mix(float3(.97,1,1.04),float3(.38,.545,.72),smoothstep(.455f,.726f,layer))+.37*light,day);
 if((u.region.x>1.5 && u.region.x<2.5) && day>.5){
  col=mix(col,float3(.13,.225,.352),.55f);
  clouds=mix(float3(.96,.997,1.04),float3(.068,.119,.186),smoothstep(.291f,.679f,layer));
  cloud=smoothstep(.28f,.561f,layer*.68+.32*h)*smoothstep(-.064f,.18f,y);
 }
 col=mix(col,clouds,cloud);
 col+=mix(mix(float3(1,.642,.281),float3(.59,.71,.91),day),float3(.43,.46,.53),night)*(.053/(sun+.014))*(1-cloud*.62);
 col+=float3(1,.714,.391)*(1-night)*light*.21;
 col+=mix(float3(1,.796,.536),float3(.709,.825,1),night)*(1-smoothstep(.015f,.0165f,sun))*8*(1-rain);
 float2 s=p.xy*512/(.75+abs(p.z));
 col+=night*step(.995f,hash(floor(s)))*(1-smoothstep(.02f,.318f,length(fract(s)-.5)))*smoothstep(.044f,.32f,y)*1.41;
 if(u.region.x>2.5 && y<.0){
  col=mix(col,u.fog.xyz,.98*smoothstep(.0f,.045f,-y));
 }
 if(u.region.x==14){
  float factor=.36+.44*day+.11*night;
  float3 plume=mix(float3(.055,.047,.073),float3(.314,.256,.23),smoothstep(.26f,.72f,layer));
  col=mix(col*factor,plume,.42+.44*smoothstep(.36f,.64f,layer));
  col+=float3(.31,.06,.017)*exp(-abs(y)*12.);
  col=mix(col,u.fog.xyz,smoothstep(.003f,.053f,-y));
 }
 if(u.region.x==13)col=mix(col,float3(.031,.104,.091),.33*(1.-day));
 return mix(col,float3(.47,.541,.58)*(.94-.43*max(0.f,p.y))*(1.33-.76*rain)*(.86+.33*layer),mist*(.935+.24*rain));
}
fragment float4 skyFS(Sky v [[stage_in]],constant Frame &u [[buffer(1)]]) {
 float3 ray=normalize(u.forward.xyz+u.right.xyz*v.c.x+u.up.xyz*v.c.y);
 return float4(skyColor(ray,u),1);
}
vertex Ocean seaVS(uint id [[vertex_id]],constant Frame &u [[buffer(1)]]){
 // Camera-centred grid, dense where the harbour meets the seawall.
 uint cell=id/6, k=id%6;
 float2 xz=float2(cell%240,cell/240)+float2(k==0||k==3||k==5?0:1,k==2||k==4||k==5?1:0);
 float2 q=(xz-120.f)/120.f;
 float2 q2=q*q,q4=q2*q2;
 xz=u.eye.xz+q*(27+103*q2+1668*q4*q4);
 float t=u.eye.w;
 float swell=.042*sin(dot(xz,float2(.34,.57))-2.54*t)+.024*sin(dot(xz,float2(-1.19,.492))-3.56*t+.84)+.013*sin(dot(xz,float2(1.73,1.31))-4.55*t);
 float height=swell*(1+.57*u.options.w)*(1-smoothstep(54.f,204.f,distance(u.eye.xz,xz)));
 float3 wp=float3(xz.x,height,xz.y);
 return {u.pv*float4(wp,1),wp};
}
fragment float4 seaFS(Ocean v [[stage_in]],constant Frame &u [[buffer(1)]],texture2d<float> ref [[texture(8)]],depth2d<float> sh [[texture(7)]]) {
 float2 wp=v.wp.xz;
 float3 ray=normalize(v.wp-u.eye.xyz);
 float day=u.options.x,night=u.options.y,haze=u.options.z,rain=u.options.w;
 float d=distance(v.wp,u.eye.xyz);
 float time=u.eye.w,t=time*(.39+.25*rain);
 float circles=0;
 if(rain>.1&&d<54){
  float2 rainUV=wp*2.21;
  float2 c=floor(rainUV);
  float age=fract(hash(c)*23.31+time*1.97);
  float radial=length(fract(rainUV)-.5);
  circles=exp(-abs(radial-.46*age)*68)*(1-age)*step(.52f,hash(c+29));
 }
 float2 p=wp*float2(.63,2.43);
 p.y+=.19*sin(wp.x*2.74+t)+.11*sin(wp.y*3.3+t*.57);
 float r=fb(p+float2(t,t*.49));
 float s=fb(1.87*p+float2(-.56*t,t*.77)+1.7*r);
 float fine=noise2(p*float2(4.4,5.2)+t+1.41*s);
 float swell=.55*r+.35*s+.10*fine-.5+rain*.26*(noise2(p*4+time)-.5);
 float2 slope=float2(.014,.024)*cos(dot(wp,float2(.34,.57))-2.54*time)+float2(-.028,.012)*cos(dot(wp,float2(-1.19,.492))-3.56*time+.84);
 float2 offset=(float2(.021*(s-.5),.086*swell)+.22*slope)*clamp(66/d,.38,1.);
 float visibility=sunlight(v.wp,float3(0,1,0),u,sh);
 float2 uv=v.pos.xy*u.screen.zw;
 float3 reflected=ref.sample(edge,uv+offset+circles*.032).rgb+.16*circles;
 float depth=saturate(.69-length(wp-float2(6,-5))*.007+fb(.086*wp)*.49);
 float3 base=mix(float3(.006,.046,.081),float3(.012,.125,.139),depth);
 base=mix(base,mix(float3(.007,.081,.158),float3(.014,.223,.236),depth),day);
 base*=(1+swell*.62)*mix(.585+.415*visibility,1.,haze);
 float3 surface=mix(base,base*float3(.13,.14,.255),night);
 float fresnel=saturate(1-abs(ray.y));
 float refl=.22+sq(fresnel)*(.552-.124*day);
 float3 col=mix(surface,min(reflected,float3(2.1)),refl);
 col=mix(col,mix(mix(float3(.44,.37,.31),float3(.217,.45,.645),day),float3(.073,.098,.163),night),smoothstep(188.f,960.f,d));
 col=mix(col,float3(.43,.47,.48)*(.92-.34*rain),haze*smoothstep(3.f,184.f,d));
 col*=.72+.28*smoothstep(.014f,.38f,length(reflected));
 float2 az=normalize(solar(u).xz);
 float scatter=powr(saturate(dot(normalize(ray.xz),az)),98.f);
 float sparkle=smoothstep(.704f,.817f,s+r*.20-.15)*(.15+scatter*.82);
 float ribbon=powr(saturate(dot(normalize(ray.xz+float2(.05*swell,0)),az)),713.f);
 col+=mix(mix(float3(.88,.609,.28),float3(.73,.84,1)*.42,day),float3(.41,.56,.81),night)*(1-haze)*(.12+.74*smoothstep(.49f,.69f,r))*(.32*scatter+ribbon)*smoothstep(12.f,65.f,d);
 col+=mix(float3(1,.73,.402),float3(.91,.975,1.),day)*(sparkle+.057*scatter)*mix(1.f,.35f,night)*(1-haze)*(1-smoothstep(98.f,280.f,d));
 float sheen=fb(wp*float2(.97,3.7)+time*.23);
 float quay=abs(wp.x-5.8+.0093*sq(wp.y-5))-3.05;
 if(wp.y< -3)quay=length(wp-float2(5.21,-3))-3.2;
 float advance=.21*sin(time*1.24+wp.y*.74)+.13*sin(time*2.1-wp.y*.45);
 float tide=abs(quay-.09-advance-.18*(r-.5));
 float wrack=smoothstep(.34f,.66f,sheen)*exp(-tide*2.33);
 wrack+=smoothstep(.31f,.59f,fine)*exp(-tide*9.8)*(.45+.33*r);
 float ring=abs(length(wp-float2(14,-32))-4.6-.39*sin(time+wp.x));
 wrack+=smoothstep(.59f,.76f,r)*exp(-ring*.91);
 float2 stern=wp-float2(-1.86,14-u.voyage.x);
 float trail=abs(abs(stern.x)-1.05-max(0.f,stern.y)*.245);
 float wake=exp(-abs(trail+.74*(r-.5))*(1.28-.44*sheen))*smoothstep(-4.f,2.f,stern.y)*(1-smoothstep(4.f,36.f,stern.y))*smoothstep(.3f,8.f,u.voyage.x);
 wrack+=wake*(.17+.53*sheen+.55*smoothstep(.43f,.72f,fine));
 float hull=length((wp-float2(-1.86,6-u.voyage.x))*float2(.44,.125));
 wrack+=exp(-abs(hull-1.)*14.1)*smoothstep(.37f,.69f,sheen)*.62;
 if(u.region.x>2.5){
  wrack=0;
  if(u.region.x==6)col*=float3(.58,.74,.81);
  if(u.region.x==8)col*=float3(.85,1.05,.76);
 }else if(u.region.x>.5) {
  float reach=min(min(distance(wp,float2(-38,12)),distance(wp,float2(-27.4,9.8))),min(distance(wp,float2(33.3,10.9)),distance(wp,float2(59,9))));
  wrack=exp(-.31*reach)*(sheen+.6*r)*(.72+.44*sin(4*reach-2.6*time));
  col*=float3(.9,1.115,1.018);
 }else col*=.56+.44*smoothstep(.88f,1.35f,hull);
 float3 moonbeam=float3(.95,.77,.39);
 for(int l=0;l<3;l++) {
  float4 light=l==0?u.lamp0:l==1?u.lamp1:u.lamp2;
  float3 dlight=light.xyz-v.wp;
  float highlight=powr(saturate(dot(normalize(dlight),reflect(ray,normalize(float3((fine-.5)*.2,1,swell*.42))))),71.f);
  col+=moonbeam*(light.w*8.1*highlight/max(1.f,dot(dlight,dlight)));
 }
 col+=float3(.52,.51,.43)*wrack*mix(.78f,.16f,night);
 float foam=smoothstep(.625f,.71f,s*.46+r*.54)*.088;
 col+=float3(.62,1.,.86)*foam*(1-night*.9);
 col+=float3(.59,.86,1.)*smoothstep(.722f,.856f,.41*s+.38*fine+.21*r)*day*.87*smoothstep(.2f,.62f,fresnel);
 float horizon=smoothstep(260.f,1660.f,d);
 col=mix(col,mix(mix(float3(.59,.49,.36),float3(.49,.696,.84),day),float3(.088,.103,.152),night),horizon*.76);
 return float4(col,1);
}
vertex Sky postVS(uint id [[vertex_id]]){
 float2 c=corner(id);return {float4(c,0,1),float2(c.x,-c.y)*.5+.5};
}
float linearZ(float z){return .095/(1-z*(1-.095/1800));}
float3 shoulder(float3 rgb) {
 rgb=max(float3(0),rgb);
 float3 x=max(float3(0),rgb-.595);
 return min(rgb,float3(.595))+x/(1+x*2.47);
}
// Smoke is integrated along the view ray in world space. The depth buffer
// cuts the column at the near rim of the caldera and intervening ridges.
float3 ashColumn(float3 behind,float z,float2 uv,constant Frame &u) {
 float3 ray=u.forward.xyz+u.right.xyz*(uv.x*2-1)+u.up.xyz*(1-uv.y*2);
 float range=z*length(ray);
 ray=normalize(ray);
 float3 origin=u.eye.xyz-float3(0,75,-20);
 float3 axis=float3(.34,1,-.23);
 float2 q=origin.xz-axis.xz*origin.y,d=ray.xz-axis.xz*ray.y;
 float slope=.324;
 float r=10.+slope*origin.y;
 float A=dot(d,d)-sq(slope*ray.y),B=dot(q,d)-r*slope*ray.y;
 float disc=B*B-A*(dot(q,q)-r*r);
 if(disc<0 || A<.001) return behind;
 float halfChord=sqrt(disc);
 float lo=max(0.f,(-B-halfChord)/A),hi=min(range,(-B+halfChord)/A);
 if(lo>=hi || max(origin.y+ray.y*lo,origin.y+ray.y*hi)<0) return behind;
 float stride=(hi-lo)/24.f;
 float mass=0;
 float3 scatter=0;
 float t=u.eye.w;
 float offset=hash(floor(uv*u.screen.xy));
 for(int i=0;i<24;i++){
  float3 p=origin+ray*(lo+stride*(float(i)+offset));
  if(p.y<0 || p.y>155)continue;
  float2 delta=p.xz-axis.xz*p.y;
  float2 jitter=float2(sin(p.y*.135-t*.52),cos(.16*p.y-.61*t));
  float radius=8.3+.292*p.y;
  float dist=length(delta+jitter*radius*.17)/radius;
  float3 wind=(p-t*axis*3.7)*float3(.116,.079,.103);
  float clump=fb(wind.xy+wind.z*.37)+.26*fb(wind.yz*2.24+.21*wind.x);
  float density=saturate((clump-.55)*3.7+.94-dist*1.37);
  density*=smoothstep(0.f,4.7f,p.y)*(1.-smoothstep(49.f,154.f,p.y));
  float opacity=1.-exp(-.14*stride*density);
  float incandescent=exp(-p.y*.143)*(.8+clump+.37*sin(1.73*t));
  float scattering=.34+1.44*clump+max(-.34f,delta.x/radius*.68);
  float3 tint=float3(.055,.046,.049)*scattering+float3(1.34,.137,.011)*incandescent;
  tint=mix(tint,u.fog.xyz,smoothstep(37.f,154.f,p.y)*.71+.06);
  scatter+=(1.-mass)*opacity*tint;
  mass+=(1.-mass)*opacity;
  if(mass>.993)break;
 }
 return behind*(1.-mass)+scatter;
}
// Integrate lit air up to the first visible surface. The same shadow map
// that shades the stones also occludes shafts behind trees and archways.
float3 litAir(float2 uv,float z,constant Frame &u,depth2d<float> sh){
 if(u.region.x>1.5 || u.options.y>.5 || u.options.w>.5 || z<5)return 0;
 float3 ray=u.forward.xyz+(2*uv.x-1)*u.right.xyz+(1-2*uv.y)*u.up.xyz;
 float alignment=saturate(dot(normalize(ray),solar(u)));
 float scattering=.05+.95*powr(alignment,6.f);
 float path=min(z,86.f);
 float3 endPoint=u.eye.xyz+ray*path;
 float3 a=(u.sunPV*float4(u.eye.xyz,1)).xyz;
 float3 b=(u.sunPV*float4(endPoint,1)).xyz;
 float visibility=0;
 for(int i=0;i<12;i++){
  float3 q=mix(a,b,(float(i)+.5)/12.);
  float2 tc=q.xy*float2(.5,-.5)+.5;
  visibility+=sh.sample_compare(compareZ,tc,q.z-.00009);
 }
 float density=(1-exp(-path*(.0026+.0032*u.options.z)))*smoothstep(5.f,18.f,z);
 return u.sunColor.rgb*scattering*(visibility/12.)*density*.52;
}
fragment float4 postFS(Sky v [[stage_in]],constant Frame &u [[buffer(1)]],texture2d<float> scene [[texture(0)]],depth2d<float> depth [[texture(1)]],depth2d<float> shadow [[texture(7)]]) {
 float2 uv=v.c,px=u.screen.zw;
 float4 surface=scene.sample(edge,uv);
 float3 color=surface.rgb;
 float z=linearZ(depth.sample(depthSampler,uv));
 float3 glow=0,nearby=0;float total=0;
 float radius=clamp(u.screen.y*.22/z,4.f,34.f);
 float l=luma(color);
 float trigger=0;
 for(int i=0;i<12;i++){
  float2 radial=float2(cos(float(i)*2.399963),sin(float(i)*2.399963));
  float2 delta=radial*px;
  float3 s=scene.sample(edge,uv+delta*(1.71+float(i)*1.52)).rgb;
  glow+=clamp(s-float3(.89),0.f,1.52f);
  float3 n=scene.sample(edge,uv+delta*.948).rgb;
  nearby+=n;
  trigger=max(trigger,abs(luma(n)-l));
  float2 step=delta*max(1.6f,radius*(.11+.085*float(i)));
  float a=linearZ(depth.sample(depthSampler,uv+step));
  float b=linearZ(depth.sample(depthSampler,uv-step));
  float cutoff=.18+.049*z;
  float diffA=z-a,diffB=z-b;
  float weight=smoothstep(.002f,.048f,(diffA+diffB)/(z*.038+.14));
  total+=weight*(1-smoothstep(cutoff,cutoff*3,max(abs(diffA),abs(diffB))));
 }
 // Screen-space contact shade must fall away with the opaque air column.
 float visibleContrast=exp(-max(0.f,z-4)*u.fog.w*(1+.81*u.options.z));
 float occlusion=min(.46f,total*.045)*(1-smoothstep(62.f,218.f,z))*visibleContrast;
 color=mix(color,nearby*(1./12.),smoothstep(.092f,.36f,trigger)*.46);
 color*=1-occlusion*surface.a;
 color+=litAir(uv,z,u,shadow);
 color+=glow*(.018+.022*u.options.y);
 if(u.region.x==14)color=ashColumn(color,z,uv,u);
 if(u.region.x==1){
  float daylight=u.options.x*(1-u.options.z);
  color*=1+.125*daylight;
  color=max(float3(0),color-float3(.014,.013,.009)*daylight);
 }
 if(u.region.x>2.5){
  float contrast=1.+.095*(1.-u.options.z);
  color=max(float3(0),color*contrast-float3(.0104,.011,.0119)*(1.-.56*u.options.y));
 }
 float2 q=(uv-.5)*float2(1.14,1);
 color*=1.012-.32*dot(q,q);
 color=shoulder(color*1.051);
 color=mix(float3(luma(color)),color,1.004f);
 color=powr(max(float3(0),color),float3(.46));
 bool sheltered=((u.region.x>1.5 && u.region.x<2.5)&&abs(u.eye.x)<11.21&&abs(u.eye.z)<11.2&&u.eye.y<29)||(u.region.x>.5&&u.region.x<1.5&&abs(u.eye.x)<7.2&&u.eye.z< -8.2&&u.eye.z> -23.9&&u.eye.y<21);
 if(u.options.w>.3&&!sheltered){
  float streaks=0;
  for(int j=0;j<3;j++){
   float2 rain=uv*float2(u.screen.x/u.screen.y,1);
   rain.x+=rain.y*.146;
   float2 cell=float2(rain.x*float(64+j*62)+float(j)*7.63,rain.y*float(9+j*5));
   float chance=hash(float2(floor(cell.x),j+17));
   cell.y-=u.eye.w*(7.2+4.61*chance)+chance*197;
   float2 k=fract(cell)-.5;
   streaks+=(1-smoothstep(.004f,.088f,abs(k.x)))*(1-smoothstep(0.f,.268f,abs(k.y)))*smoothstep(.6f,.93f,hash(floor(cell)));
  }
  color+=.191*streaks*smoothstep(.7f,4.f,z);
 }
 if(u.region.w>.5){
   float iris=smoothstep(.31f,.82f,length(q));
   color=mix(color,color*float3(.58,.81,1.22),.14+iris*.81);
   color*=1-iris*.72;
 }
 color+=(hash(v.pos.xy)-.5)*.008;
 return float4(saturate(color)*(1-u.voyage.w),1);
}


struct Dust {float4 pos [[position]];float rad [[point_size]]; float3 tint;float halo;};
vertex Dust moteVS(uint id [[vertex_id]],constant Frame &u [[buffer(1)]]){
 float a=hash(float2(id,1)),b=hash(float2(id,45)),c=hash(float2(id,83));
 float t=u.eye.w;
 float3 p;
 float scale;float3 radiance;
 float halo=0;
 if(id<384){
  uint i=id/128;
  float4 lamp=i==0?u.lamp0:i==1?u.lamp1:u.lamp2;
  float burst=(abs(u.region.y-float(i+1))<.5 && u.region.z<2.8)?1-smoothstep(.25f,2.8f,u.region.z):0;
  float age=fract(b+t*(.19+.23*a));
  float r=(.09+.43*a)*(.32+age)*(1+burst*.83);
  float az=6.28*c+t*.77;
  p=lamp.xyz+float3(r*cos(az),age*1.75-.13,r*sin(az));
  radiance=float3(1,.64,.21)*lamp.w*sin(3.14159*age)*(.17+.9*burst)*(1-u.options.x*.54);
  scale=.005+.012*c;
  if(id%128==0) {
   p=lamp.xyz-normalize(lamp.xyz-u.eye.xyz)*.27;halo=1;
   scale=1.69+burst*.71;
   radiance=float3(1,.521,.16)*lamp.w*(.47+.86*burst);
  }
 }else {
  float3 span=float3(55,16,53);
  p=float3(-27.5,2.3,16)+span*fract(float3(a,b,c)+float3(.003,-.007,.002)*t);
  p+=float3(.59*sin(c*5+t*.43),.54*cos(a*40+t*.916),.46*sin(a*23+t*.76));
  if((u.region.x>1.5 && u.region.x<2.5)){p.z-=33;p.y+=12;}
  else if(u.region.x>.5){p.z-=29;p.y+=8;}
  scale=.016+.014*b;
  float glow=powr(.5+.5*sin(4*t+84*c),4.f);
  radiance=float3(.92,.688,.254)*(.045+.42*u.options.y+.12*(1-u.options.x))*glow*(1-.94*u.options.z);
 }
 if((u.region.x>1.5 && u.region.x<2.5)&&id>=384&&id<628&&u.region.y>2.5){
  float age=fract(a+t*.13);
  float r=.81+c*1.88*age;
  p=float3(0,14,-5.5)+float3(r*cos(6.28*b+t*.55),1.46*age-.41,r*sin(6.28*b+t*.55));
  radiance=float3(.57,.65,.71)*.26*sin(3.14*age);
  scale=.004+.006*a;
 }
 if(u.region.x>.5&&u.region.x<1.5&&id>=384&&id<950){
  uint tap=id%5;
  float3 basin=tap==0?float3(-38,0,12.2):tap==1?float3(-27.4,0,9.8):tap==2?float3(33.3,0,10.9):tap==3?float3(-12,15,-45):float3(59,0,9);
  float rise=fract(b+t*(.18+.12*c));
  p=basin+float3((a-.5)*11+rise*2,rise*7,c*4+rise*1.3);
  halo=1;scale=4.+4.*c;
  radiance=float3(.57,.81,1.)*.12*sin(rise*3.14)*(1-.67*u.options.y);
 }else if(u.region.x>.5&&u.region.x<1.5&&id>=950&&id<1140&&u.region.y>3.5){
  float h=fract(c+.14*t);
  float r=.12+.65*h+a*h;
  p=float3(-6,17.2,-21.67)+float3(r*cos(b*6.28+t*.44),h*4,r*sin(b*6.28+t*.44));
  radiance=float3(.62,.86,1.)*1.2*sin(h*3.14);
  scale=.005+.012*a;
 }
 if(u.region.x==14){
  float age=fract(c+t*(.07+.091*a));
  float r=5.+23.*b*age;
  p=float3(0,76,-20)+float3(cos(6.28*a)*r+age*age*17,age*(12+44*b),sin(6.28*a)*r);
  radiance=float3(1.72,.242,.014)*powr(1-age,2.f);
  scale=.049+.17*c;halo=0;
 }
 float d=distance(p,u.eye.xyz);
 Dust v;v.pos=u.pv*float4(p,1);
 v.rad=clamp(.63*scale*u.screen.y/(length(u.up.xyz)*max(.1f,v.pos.w)),1.f,halo>.1?384.f:8.f);
 v.tint=radiance*smoothstep(.5f,1.3f,d)*(u.region.x==14 ? 1.f:1-smoothstep(18.f,60.f,d));v.halo=halo;
 return v;
}
fragment float4 moteFS(Dust v [[stage_in]],float2 c [[point_coord]]){
 float r=length(c-.5)*2;
 float opacity=v.halo>.1 ? exp(-r*4.6)*(1-smoothstep(.73f,1.f,r)):1-smoothstep(.09f,1.f,r);
 return float4(v.tint*opacity,0);
}
