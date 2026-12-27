"""Alpine valley, five stream curtains and wooded banks. Y up, sea at zero."""
from geo import *
from hinterland import _fb, _ease

# (lip xyz, foot xyz, width at lip)
FALLS = [
    ((-39.,57.,5.8),(-38.,0.,12.2),7.6),
    ((-28.,11.,6.1),(-27.4,0.,9.8),4.6),
    ((34.,14.,6.2),(33.3,0.,10.9),8.4),
    ((-13.,62.,-53.),(-12.,15.,-45.),5.8),
    ((61.,46.,-1.),(59.,0.,9.),6.8)
]
# The small wooded ait on each bank frames the bridge.
ISLE=[(-10.5,18.2,5.8,3.1,2.89), (10.4,16.1,6.5,3.9,4.03),
      (-23.4,26.,3.9,2.9,1.83),(23.7,28.3,4.56,3.2,2.44),
      (9.,42.3,5.1,3.1,5.4), (-9.7,41.8,5.74,3.74,5.63),
      (-38.4,34.,7.5,3.8,4.12), (46.9,30.3,8.,6.1,3.5)]
COURTS=[(-17,17,46,64),(-16,16,-8,12),(-11,11,-25,-8),
        (16,46,-35,6),(-34,-16,-21,6),(-4,4,12,46)]

def _mix(a,b,m):
    return a+(b-a)*m

def _shelf(x,z,x1,x2,z1,z2,skirt):
    d=np.maximum(np.maximum(x1-x,x-x2),np.maximum(z1-z,z-z2))
    return _ease(1.-d/skirt)

def _surface(x,z):
    a=np.abs(x)
    c=_fb(x,z,22,510)
    r=_fb(x,z,8,701)
    j=_fb(x,z,3,713)
    m=_fb(x,z,1.73,837)
    # Resolve successive ranges as broad folded masses. At the horizon,
    # sampling high frequency gullies below the grid spacing makes saw teeth.
    remote=_ease((np.hypot(x,z)-48.)/75.)
    crinkle=_fb(x,z,26,421)
    fold=_fb(x*.71,z*1.13,42.,749)
    wx=x+c*7.+(1.5*r+.5*j)*(1-remote)+5.9*fold*remote
    wz=z+_fb(x,z,24,39)*7.+2.8*r*(1-remote)+3.1*crinkle*remote
    # Foothills surround a glacial river gorge. Independent warped radii are
    # important here: parallel ranges read as a bowl from a high camera.
    mass=np.zeros_like(x)
    for X,Z,H,W,D,A in [
        (-57,-43,76,57,46, .12),(-49,-12,62,35,32,-.3),
        (83,-45,88,66,41,.24),(76,4,60,44,42,.56),
        (-112,-35,85,67,42,-.2), (129,22,82,56,47,.8),
        (-44,-105,86,47,48,-.26),(62,-92,82,56,54,.31),
        (-17,-71,63,26,43,-.18),(29,-77,42,26,43,.25),
        (-145,-110,147,74,64,-.32),(145,-114,155,87,76,.25),
        (-78,-171,135,67,90,.15),(86,-169,156,78,79,-.14),
        (-115,-206,162,72,99,.1),(122,-212,144,86,91,.16),
        (-42,-210,118,68,98,-.29),(-12,-241,109,55,89,-.11),
        (42,-259,153,86,107,.26),(115,-291,154,109,94,.05),
        (-143,-292,152,95,131,.31),(-206,-163,139,118,64,-.37),
        (219,-127,136,95,101,.47),(-235,-20,124,99,72,-.27),
        (254,-11,124,86,103,.1),(-202,80,134,66,94,.19),
        (214,129,128,96,84,-.13),(-123,143,147,89,107,-.3),
        (-67,98,88,67,75,.39),(40,155,109,89,101,-.37),
        (82,85,79,52,64,-.24),(-22,199,114,86,128,-.22),
        (2,271,131,94,141,.54),(155,258,164,108,91,.3),
        (-173,244,132,116,105,-.26),(115,57,68,51,47,.25),
        (-149,43,71,51,81,-.2)]:
        dx=wx-X;dz=wz-Z
        k=np.hypot((dx*cos(A)-dz*sin(A))/W,(dx*sin(A)+dz*cos(A))/D)
        mass=np.maximum(mass,H*np.maximum(0,1-.69*k)**1.18)
    cut=1.-np.abs(_fb(x*.64,z*1.7,26.,453)+.52*r+.27*j)
    land=14.3+mass+4.1*c+2.8*r+(cut-.57)*(.19*mass+4.2)+(1.1+.037*mass)*j+.79*m
    longcut=np.abs(_fb(wx*.86,wz*1.25,41.,453)+.29*crinkle+.18*c)
    broad=14.2+mass+(4.1+.04*mass)*fold+2.1*c+(.47-longcut)*(.078*mass+2.4)+1.97*r
    land=_mix(land,broad,remote)
    land=np.maximum(7.8+2.4*j,land)
    # Open the valley behind the roofline to reveal distant ice-clad peaks.
    notch=17.5+.48*np.maximum(0,-z-35)+.73*np.abs(wx-7)+6.3*c+3.86*r
    land=_mix(land,np.minimum(land,notch),_ease((-z-22)/22.))
    # Lateral river channel meanders away behind forested shoulders.
    X=[-201,-135,-94,-62,-45,-39,-32,-24,-16,-10,0,11,17,28,42,53,61,78,112,142,195]
    lower=np.interp(x,X,[12,-8,-4,-6,6.8,7.9,8.4,8.74,11.5,12.76,12.98,12.8,8,8.24,8.6,1.4,2.68,1.,16.,23.,15.])
    upper=np.interp(x,X,[12,12,16,22,39,42,45.4,47,45,44.8,44.98,44.89,44,43.4,41,36.2,32,23.7,30,33,15.])
    var=_ease((a-9)/25)
    lower+=var*(.52*r+.49*j)+_ease((a-55)/31)*c*7.3
    upper+=var*(1.92*r+.73*j)+_ease((a-55)/31)*c*8.4
    # Broken benches ascend behind the inhabited ledges. Wind-scoured rock
    # shows between the shelves where a dense canopy cannot take hold.
    for l,h,f,b,Y,span in [(-17,17,46,64,8.25,19),(-34,-16,-21,6,10.97,15),(16,46,-35,6,13.97,18)]:
        d=np.maximum(np.maximum(l-x,x-h),np.maximum(f-z,z-b))
        t=np.clip(d/np.maximum(5,span+6.4*c+4.7*r+1.92*j),0.,1.)
        cliff=np.clip(t**.65+.08*np.sin(16*t+1.4*r)+.063*j+.043*m,.07,1.)
        land=_mix(land,Y+cliff*(land-Y),_ease((1.18-t)*5.56))
    land=_mix(land,8.25+.084*r+.044*m,_shelf(x,z,-17,17,46,64,3.4))
    land=_mix(land,12.19+.11*r+.072*m,_shelf(x,z,-11,11,-25,-8,4.7))
    land=_mix(land,8.21+.08*r+.043*j,_shelf(x,z,-16,16,-8,12,1.3))
    land=_mix(land,13.97,_shelf(x,z,16.2,46,-35,11.5,1.63))
    land=_mix(land,10.97,_shelf(x,z,-34,-16.2,-21,11.5,1.6))
    lower=np.minimum(lower,11.74+np.maximum(0,a-15)*2.)
    upper=np.maximum(upper,46.18-np.maximum(0,a-15)*2.)
    edge=np.maximum(lower-z,z-upper)
    inland=_ease((a-163)/34)
    width=np.where(z<17,1.54,1.01)+_ease((a-41)/24)*(17.5+6.9*c+3.84*r+2.72*j)
    land=_mix(-2.75+.46*j,land,np.maximum(inland,_ease(edge/width)))
    for X,Z,W,D,H in ISLE:
        k=np.hypot((x-X)/W,(z-Z)/D)
        island=H*np.maximum(.0,1.14-.79*k)**1.28+1.4*j+.4*m-2.57*_ease((k-.48)/.82)
        land=np.where(k<1.61,np.maximum(land,island),land)
    # Carve ledges on both sides of every waterfall. The one in the distance
    # spills into an elevated catchment which vanishes behind the main hall.
    for (X,Y,Z),(bx,by,bz),W in FALLS:
        dx=np.abs(x-X)
        rear=by>0
        ul=Z-z
        stem=_ease((W*.5+2.84-dx)/2.14)*_ease((19-ul)/14.8)*_ease((z-Z+12)/8)
        apron=_ease((W*.55+2.44-dx)/1.75)*_ease((bz-z+5.32)/3.71)*_ease((z-Z+2.8)/2.2)
        lip=Y-.032+.16*_ease((ul-1)/8)*r
        land=_mix(land,lip,stem*_ease((ul+1.05)/1.01))
        face=_mix(lip,by-1.38+.196*m,_ease((z-Z)/max(.64,(bz-Z)*.24)))
        land=_mix(land,face,apron)
        if rear:
            pool=np.hypot((x-bx)/8.9,(z-bz)/5.4)
            land=_mix(land,by-.61,_ease((1.08-pool)*4.2))
    land=np.where((x>=16)&(x<=46)&(z>=-35)&(z<=6),13.97,land)
    land=np.where((x>=-34)&(x<=-16)&(z>=-21)&(z<=6),10.97,land)
    land=np.where((a<=17)&(z>=46)&(z<=64),np.minimum(8.365,land),land)
    land=np.where((a<=16)&(z>=-8)&(z<=12),np.minimum(8.32,land),land)
    land=np.where((a<=11)&(z>=-25)&(z<=-8),np.minimum(12.33,land),land)
    return land

def _axis(lo,hi,anchors):
    ext=np.cumsum(np.minimum(8.7,1.39*1.052**np.arange(59)))
    v=np.r_[lo-ext,np.arange(lo,hi+1,1.),hi+ext]
    for f in anchors:v=v[np.abs(v-f)>.285]
    return np.unique(np.r_[v,anchors])

def _ground():
    rng=np.random.default_rng(9278)
    xk=_axis(-70,70,[-43.6,-42.8,-35.2,-34.6,-34,-30.4,-25.6,-16.2,-16,-11,11,16,16.2,29.7,38.3,46,57.6,64.4])
    zk=_axis(-62,70,[-54,-53,-52.4,-51,-45,-35,-25,-21,-8,-1,-.43,.6,5.4,5.8,6,6.24,6.77,7.45,8.1,12,46,64])
    x,z=np.meshgrid(xk,zk)
    # Nonuniform subdivision, with additional rows immediately below the lips.
    dx=np.minimum(np.r_[2,np.diff(xk)],np.r_[np.diff(xk),2])
    dz=np.minimum(np.r_[2,np.diff(zk)],np.r_[np.diff(zk),2])
    x+=rng.uniform(-.26,.26,x.shape)*dx*(~np.isin(x,[-34,-16.2,-16,-11,11,16,16.2,46,-17,17]))
    z+=rng.uniform(-.26,.26,z.shape)*dz[:,None]*(~np.isin(z,[-53,-35,-25,-21,-8,-1,5.8,6,6.24,12,46,64]))
    land=_surface(x,z)
    # A scale-dependent shoulder joins the facets at long distance. The
    # occupied valley and the sharp lips at all five falls remain unchanged.
    soften=_ease((np.hypot(x,z)-68.)/65.)*_ease((land-32.)/36.)
    for _ in range(4):
        p=np.pad(land,1,mode='edge')
        smooth=(p[1:-1,1:-1]*4+2*(p[:-2,1:-1]+p[1:-1,:-2]+p[1:-1,2:]+p[2:,1:-1])
                +p[:-2,:-2]+p[2:,:-2]+p[:-2,2:]+p[2:,2:])/16
        land=_mix(land,smooth,soften*.83)
    grid=np.stack([x,land,z],axis=-1).astype('f')
    a,b,c,d=grid[:-1,:-1],grid[1:,:-1],grid[1:,1:],grid[:-1,1:]
    triarray=np.concatenate([np.stack([a,b,c],2).reshape(-1,3,3),np.stack([c,d,a],2).reshape(-1,3,3)])
    triarray=triarray[triarray[:,:,1].max(1)>-1.91]
    nn=np.cross(triarray[:,1]-triarray[:,0],triarray[:,2]-triarray[:,0])
    steep=nn[:,1]/np.linalg.norm(nn,axis=1)
    x,y,z=triarray.mean(1).T
    ridges=_fb(x,z,21.,348)+.37*_fb(x,z,7,545)
    canopy=np.clip(.62+.57*ridges+.23*_fb(x,z,4,611),0.,1.)
    green=_ease((steep-.24)*1.71+.34*ridges)*_ease((y+.72)/2.1)*_ease((88.-y)/34.)
    vegetation=_mix(np.array([121,145,76]),np.array([44,87,63]),canopy[:,None])
    base=_mix(np.array([119.,121.,130.]),np.array([154.,147.,130.]),(.57+.4*ridges)[:,None])
    color=_mix(base,vegetation,green[:,None])
    shade=.89+.094*_fb(x,z,18.1,71)+.081*_fb(x,z,4.7,77)+rng.uniform(-.061,.069,x.shape)
    color=color*(shade*np.clip(.65+y*.063,.44,1))[:,None]
    # In gullies the snow line comes down further. Exposed faces remain bare.
    firn=y+18*(steep-.6)+9*ridges+2.24*rng.random(y.shape)-94
    mask=(firn>0)&(steep>.32)&(y>77)
    color[mask]=np.array([202,222,242])*np.clip(.99+.083*ridges[mask]+rng.uniform(-.042,.06,np.count_nonzero(mask)),.77,1.1)[:,None]
    color=np.rint(np.clip(color,0,255)).astype('u1')
    for split,name in [(mask,'Snow_Alpine'),(~mask,'Rock_Valley')]:
        groups[name]=(triarray[split],color[split])
    return triarray,steep,canopy

def _reserved(x,z,pad=0.):
    for lo,hi,f,b in COURTS:
        if lo-pad<x<hi+pad and f-pad<z<b+pad:return True
    return False

def _infall(x,z,r=0):
    for (X,Y,Z),(bx,by,bz),W in FALLS:
        if Z-4-r<z<bz+1.65+r and abs(x-X)<.56*W+.7+r:return True
    return False

def _cascades(rng):
    U=rng.uniform
    for k,((x,y,z),(bx,by,bz),w) in enumerate(FALLS):
        fall=y-by
        def point(f,u,extra=0.,lip=0.):
            # Ballistic fall under gravity. Spread at the lip, gather into
            # strands, then fan out where the stream strikes the plunge pool.
            t=max(f,0)
            spread=1.-.15*sin(3.63*t)+.25*t*t
            s=u*spread
            x1=x+(bx-x)*t+s*w+.116*sin(21*u+7.4*t)*t+.075*t*cos(64*u+2.8*t)
            y1=y+.053-(fall+.22)*pow(t,1.82)+.023*sin(19*u+2.7*f)
            y1+=.044*f if f<0 else .0
            z1=z+(bz-z)*f+.149*sin(24*u+1.21*f)+.019*cos(74*u-11*f)
            z1+=.216*t*sin(10*u-7*f)+.38*t*(1-4.*u*u)+extra+lip
            if k in (1,2):
                # Water emerges underneath the two low, occupied ledges.
                y1=min(y1,y-.044+.29*max(0,z1-6))
            return x1,y1,z1
        with group('Falls_Imladris'+str(k)):
            steps=37 if fall>16 else 21
            base=[-.22,-.13,-.067,0]+[(i+1)/steps for i in range(steps)]
            cuts=[-.5,-.424,-.279,-.204,.008,.067,.288,.336,.46,.5]
            for m,(u,v) in enumerate(zip(cuts,cuts[1:])):
                sub=max(2,round((v-u)*33))
                ph=U(0,6)
                separated=.021 if m in [0,2,7] else .006
                if m==8:separated=0.
                a=-.01 if m not in [0,2,5,6] else U(.04,.096)
                for i in range(sub+1):
                    p=u+(v-u-separated)*i/sub
                    q=[point(f,p,a+.035*sin(ph+f*8)) for f in base]
                    if i:
                        shade=U(.79,.99) if i<sub else .974
                        for j in range(1,len(q)):
                            fac=(.92+.09*base[j]**2)*U(.93,1.06)
                            quad(q[j-1],q[j],last[j],last[j-1],tint('#d2f1f6',shade*fac))
                    last=q
            # Detached veils, narrow rivulets and mist-streaked ribbons.
            for i in range(21):
                p=U(-.575,.564)
                s=U(.0011,.0096)
                dz=U(.17,.38)
                start=U(-.02,.33)
                stop=U(.84,1.0)
                for j in range(13):
                    t=start+(stop-start)*j/12
                    center=p+.012*cos(t*7.41+3*i)
                    d=s*U(.71,1.14)*(2 if j>10 else 1)
                    a=point(t,center-d,dz*t)
                    b=point(t,center+d,dz*t)
                    if j:quad(a,b,B,A,tint('#eff9ff',U(.91,1.03)))
                    A,B=a,b
        with group('Foam_Basin'+str(k)):
            for j in range(60):
                X=bx+U(-.72,.72)*w;Z=bz+U(-.6,.81)
                height=U(.055,.35)
                a=U(.32,1.08);b=U(.1,.51)
                flat=U(.057,.096)
                col=rng.choice(['#f6fcfd','#ecf8fb','#b3dde6','#d2eef2'])
                corners=[(X+c*a*U(.7,1.12),by+flat+U(-.04,.02),Z+s*b*U(.65,1.31)) for c,s in circle(6)]
                for i in range(6):tri(corners[i-1],corners[i],(X+.09,by+height,Z-.13),col)
            for i in range(14):
                radius=U(.9,4.36)
                start=U(-.17,2.8);length=U(.31,1.17)
                for j in range(11):
                    a=start+length*j/10
                    D=radius+U(-.14,.14)
                    width=U(.016,.16)*sin(.065+j*.29)
                    Y=by+.049+U(-.006,.042)
                    def pt(r):return (bx+cos(a)*(r*1.5+w*.24),Y,bz+sin(a)*r*.77)
                    p,q=pt(D-width),pt(D+width)
                    if j:quad(p,q,B,A,'#c7e7ee')
                    A,B=p,q
        if by>0:
            with group('Pool_Highland'):
                ring=[(bx+8.68*c,by,bz+5.1*s) for c,s in circle(48)]
                for i in range(len(ring)):tri((bx,by,bz),ring[i],ring[i-1],'#438684')

def _crag(rng,x,y,z,rx,rz,h,rich=False):
    u=rng.uniform
    n=8 if rich else 6
    ang=u(0,6.283)
    outline=[(cos(ang+i*tau/n)*u(.73,1.1),sin(ang+i*tau/n)*u(.73,1.1),u(-.111,.097)) for i in range(n)]
    lean=u(-.28,.23);slope=u(-.18,.18)
    hue=rng.choice(['#848379','#647277','#747672','#98937e','#7d7b71','#737173'])
    tip=rng.choice(['#727c41','#636e39','#647441','#45693d']) if rng.random()<.53 else hue
    if rich:
        rings=[(-.14,.93),(.11,1),(.31,.911),(.356,.97),(.61,.834),(.68,.783),(.81,.693),(.838,.725),(.964,.525)]
    else:rings=[(-.41,.913),(.32,1.),(.859,.611)]
    for j,(a,r) in enumerate(rings):
        v=[(x+rx*(r*c*u(.96,1.1)+lean*a),y+h*(a+d*.85+.018*u(-1.,1.)),z+rz*(r*s*u(.934,1.04)+slope*a)) for c,s,d in outline]
        if j:
            for i in range(n):
                q=tint(hue,u(.76,1.081)*(.81+.19*a))
                quad(prev[i],prev[i-1],v[i-1],v[i],q)
        prev=v
    for i in range(n):tri(v[i],v[i-1],(x+lean*rx,y+h*1.028,z+slope*rz),tint(tip,u(.88,1.083)))
    return (x+lean*rx,y+h*1.028,z+slope*rz)

def _stonebanks(rng):
    u=rng.uniform
    with group('Rock_Strata'):
        # Tall splitting buttresses guard the falls.
        for x,y,z,w,d,h in [
                (-46,0,7,3.,3.72,48),(-48,0,6,4.1,4,54),(-49,0,8,2.4,4.4,29),
                (-35.4,0,7,1.3,1.91,33),(-36,0,6,1.4,1.7,42),
                (-33,0,7.72,1.6,2.25,9.4),(-31.5,0,8.3,.67,1.4,10),
                (-20,0,8.71,2.11,1.6,8.3),(-22,0,7.52,2.3,1.11,10.7),
                (25,0,7.76,1.66,1.43,12.4),(28,0,7.85,1.23,1.9,10.2),
                (39.86,0,7.04,1.3,1.21,13.48),(43,0,7.63,2.56,1.44,10.7),
                (49,0,8,2.1,3.1,19.1),(52,0,6,3.4,4.61,38.6),(54,0,5,2.86,3.6,42),
                (66.5,0,1,2.0,4.6,47),(69,0,3,1.91,4.53,32.6),
                (-18,14,-53,2.2,2.86,42),(-7,14,-53,2.37,3.1,39)]:
            _crag(rng,x,y,z,w,d,h,True)
            for _ in range(5):
                dx=x+u(-.57,.57)*w;dz=z+d*u(.47,1.17)
                _crag(rng,dx,y,dz,w*u(.21,.58),d*u(.13,.5),h*u(.13,.73),True)
        for X,Z,W,D,H in ISLE:
            for _ in range(26):
                a=u(0,tau);r=u(.47,1.34)
                x=X+W*r*cos(a);z=Z+D*r*sin(a)
                if _reserved(x,z,1.15) or _infall(x,z,.6):continue
                _crag(rng,x,-.35,z,u(.55,1.54),u(.48,1.33),u(.71,2.46)*min(1.,1.71-r)*.99)
        # Independent riffles over exposed boulders.
        for _ in range(216):
            x=u(-55,55);z=u(9.12,44.29)
            if abs(x)<5.79 or _infall(x,z,.64):continue
            if abs(x)<29 and z>15 and z<39 and rng.random()<.54:continue
            _crag(rng,x,-.12,z,u(.41,1.25),u(.19,.72),u(.216,.953))

GOLD=['#e09f38','#d6a133','#c27723','#cc8027','#ebb948','#e7c548','#c66128','#d38132']
OAK=['#6c893e','#6f9348','#608243','#53773c','#50783b','#71904a','#8f963e','#73943e']
PINE=['#3d644e','#2e5941','#214e41','#30523c','#446c42','#476640','#345c45','#305443']
BARK=['#55412e','#674f35','#654932','#705039','#756048']
def _fir(rng,x,y,z,h,col,close):
    u=rng.uniform
    ang=u(0,tau)
    dx=u(-.074,.074)*h;dz=u(-.06,.06)*h
    width=h*u(.156,.229)
    if close:
        for j in range(6):
            a=ang+j*.76
            scale=(1-.147*j)
            r=width*scale
            low=y+h*(.16+j*.122)
            peak=(x+dx*(.62+j*.075),low+h*(.273+.091*(j==5)),z+dz*(.62+j*.075))
            heart=(x+.33*dx,low,z+.33*dz)
            points=[]
            for i in range(10):
                th=a+i*pi/5
                rad=r*u(.83,1.28)*(1 if i%2==0 else .553)
                points.append((x+cos(th)*rad+dx*j*.16,low+h*u(-.045,.061),z+sin(th)*rad+dz*j*.16))
            for i in range(10):
                tri(points[i-1],points[i],peak,tint(col,(.84+.07*j)*u(.76,1.27)))
                tri(points[i],points[i-1],heart,tint(col,u(.44,.751)))
    else:
        for j in range(3):
            a=ang+j*1.9
            r=width*(1-.281*j)
            low=y+h*(.045+j*.26)
            heart=(x+dx*j*.45,low-.186*h,z+dz*j*.45)
            apex=(x+dx*(j+.7)*.39,low+h*(.39+.032*j),z+dz*(j+.7)*.39)
            points=[(x+cos(i*tau/4+a)*r*u(.65,1.12)+dx*j*.4,low+h*u(-.097,.079),z+sin(i*tau/4+a)*r*u(.61,1.15)+dz*j*.41) for i in range(4)]
            for i in range(4):
                tri(points[i],points[i-1],apex,tint(col,u(.73,1.25)*(.83+j*.077)))
                tri(points[i-1],points[i],heart,tint(col,.53+.094*j))

def _broadleaf(rng,x,y,z,h,col,branches,rich):
    u=rng.uniform
    lean=u(-.07,.08)*h
    a0=u(0,tau)
    size=u(.87,1.14)*h
    n=11 if rich else 5
    bark=rng.choice(BARK)
    knee=(x+lean*.4,y+.182*h,z+.061*h)
    main=(x+lean,y+.439*h,z-.026*h)
    branches.append(((x,y-.21*h,z),knee,.036*h,.031*h,bark))
    branches.append((knee,main,.031*h,.022*h,bark))
    for j in range(n):
        ang=a0+j*2.39996
        radius=(.273-.222*j/n)*size*u(.78,1.31)
        dx=cos(ang)*radius;dz=sin(ang)*radius
        q=(main[0]+dx,y+h*(.52+.391*j/n),main[2]+dz)
        if rich:
            fork=(main[0]+.65*dx,q[1]-.15*h,main[2]+.61*dz)
            branches.append((main,fork,.013*h,.009*h,bark))
            branches.append((fork,q,.009*h,.0022*h,bark))
        elif j<3: branches.append((main,q,.014*h,.003*h,bark))
        scale=u(.147,.229)*size
        if not rich:scale*=1.28
        for k in range(3 if rich else 1):
            th=ang+k*2.08
            b=(q[0]+.52*scale*cos(th),q[1]+(.12-.36*k)*scale,q[2]+.51*scale*sin(th))
            r=scale*(.743 if rich else 1)*u(.78,1.13)
            tip=(b[0]+u(-.21,.21)*r,b[1]+.742*r,b[2]+u(-.21,.21)*r)
            bot=(b[0]-.214*r,b[1]-.603*r,b[2]-.076*r)
            color=tint(col,(.717+.376*j/n)*u(.82,1.24))
            count=8 if rich else 5
            pts=[(b[0]+cos(i*tau/count+th)*r*u(.63,1.33),b[1]+u(-.34,.34)*r,b[2]+sin(i*tau/count+th)*r*u(.62,1.31)) for i in range(count)]
            for i in range(count):
                c1=tint(color,u(.84,1.23)); c2=tint(color,u(.54,.88))
                if rich:
                    # Small folded sprays break the large, visibly flat caps
                    # of the closest shoreline trees into irregular branchlets.
                    dy=u(-.52,.57)
                    g=i*tau/count+th
                    X=b[0]+.714*(pts[i][0]-b[0])
                    Y=b[1]+(dy+.17*sin(3*g))*r
                    Z=b[2]+.714*(pts[i][2]-b[2])
                    m=min(r*.447,.329)
                    q=(X-m*cos(g),Y-m*.222,Z-m*sin(g))
                    l=(X-m*sin(g),Y+m*.217,Z+m*cos(g))
                    rr=(X+m*sin(g),Y-.29*m,Z-m*cos(g))
                    end=(X+1.124*m*cos(g),Y+m*.341,Z+1.124*m*sin(g))
                    top=(X,Y+m*.835,Z)
                    tri(l,end,top,c1);tri(top,q,rr,c2)
                    tri(rr,end,top,tint(color,u(.85,1.13)))
                else:
                    tri(pts[i],pts[i-1],tip,c1)
                    tri(pts[i-1],pts[i],bot,c2)

def _forest(rng,A,steep,canopy):
    sample=np.random.default_rng(4013)
    centers=A.mean(1)
    x,y,z=centers.T
    score=(.54+canopy)*(.62+.49*_fb(x,z,12.,820))
    alpine=np.flatnonzero((y>2.4)&(y<87)&(steep>.369)&(np.hypot(x,z-17)<267))
    chance=(np.exp(-.0075*np.hypot(x,z-17))*score)[alpine]
    near=np.flatnonzero((y>.94)&(y<55.)&(steep>.342)&(np.hypot(x,z-17)<83.2))
    nearChance=score[near]
    branches=[];u=rng.uniform
    with group('Leaf_Uplands'):
        for i in sample.choice(alpine,size=4570,replace=False,p=chance/chance.sum()):
            X,Y,Z=map(float,sample.dirichlet([2,2,2])@A[i])
            h=u(4.36,11.67)
            if _reserved(X,Z,.38*h) or _infall(X,Z,.23*h):continue
            if abs(X)<49 and -25<Z<53:continue
            color=rng.choice(PINE)
            if (sin(X*.17+Z*.09)+cos(Z*.219)>.97 and Y<61 and rng.random()<.48):color=rng.choice(GOLD+OAK)
            _fir(rng,X,Y-.05*h,Z,h,color,False)
    with group('Leaf_Nearwoods'):
        count=0;occupied=set()
        for i in sample.choice(near,size=4600,replace=False,p=nearChance/nearChance.sum()):
            X,Y,Z=map(float,sample.dirichlet([2,2,2])@A[i])
            h=u(4.21,10.23)
            if _reserved(X,Z,.4*h) or _infall(X,Z,.24*h):continue
            if -25<Z<46 and abs(X)<28:continue
            cell=(round(X/2.39),round(Z/2.39))
            if cell in occupied:continue
            occupied.add(cell)
            if rng.random()<.67:
                _fir(rng,X,Y-.38,Z,h,rng.choice(PINE),True)
                branches.append(((X,Y-.24*h,Z),(X,Y+.28*h,Z),.025*h,.014*h,rng.choice(BARK)))
            else:
                _broadleaf(rng,X,Y-.31,Z,h,rng.choice(GOLD if rng.random()<.48 else OAK),branches,False)
            count+=1
            if count>=663:break
    with group('Leaf_Wildbanks'):
        for i,(X,Z,W,D,H) in enumerate(ISLE):
            for j in range(7):
                a=u(0,tau);r=u(.16,.53)
                x=X+W*r*cos(a);z=Z+D*r*sin(a)
                delta=(x-centers[:,0])**2+(z-centers[:,2])**2
                idx=delta.argmin()
                X2,Y,Z2=map(float,centers[idx])
                if Y<.27 or abs(X2)<5.5:continue
                h=u(2.27,5.56) if j else u(6.,9.01)
                if i in (4,5):h*=.94
                if j%3==1:
                    _fir(rng,X2,Y-.184,Z2,h,rng.choice(PINE),True)
                    branches.append(((X2,Y-.72,Z2),(X2,Y+.28*h,Z2),.029*h,.015*h,rng.choice(BARK)))
                else:
                    _broadleaf(rng,X2,Y-.21,Z2,h,rng.choice(GOLD if (j==0 or j==2 or j==6) else OAK),branches,True)
    with group('Wood_Trunks'):
        for a,b,r,t,col in branches:beam(a,b,r,col,4,t)
    # Wider branches may reach around corners even if their roots are clear.
    for name in ('Leaf_Wildbanks','Leaf_Nearwoods'):
        verts,colors=groups[name]
        x,y,z=verts.transpose(2,0,1)
        keep=np.ones(len(verts),bool)
        for l,r,f,b in COURTS:
            keep&=~((x>=l)&(x<=r)&(z>=f)&(z<=b)).any(axis=1)
        groups[name]=verts[keep],colors[keep]

def _escarpments(rng,A,steep):
    # Split the long walls flanking the falls into terraces. Roots and broken
    # split stones sit directly on their supporting crag, including on ledges
    # too steep to spawn trees in the regular forest pass.
    x,y,z=A.mean(1).T
    chosen=np.flatnonzero((steep<.47)&(y>3)&(y<63)&(abs(x)<87)&(z>-54)&(z<72))
    occupied=set()
    crowns=[]
    u=rng.uniform
    with group('Rock_Ledges'):
        # The narrow spur beside the highest waterfall is just wide enough
        # for windswept pines. Keep their tips off the terrace below.
        for j,top in enumerate([9,14,21,27,36,38,43,47,54]):
            X=-35.26+u(-.25,.2)
            Z=7.22-top*.027+u(-.26,.43)
            for i in range(3):
                H=u(7.6,14.2)
                Y=top+u(-3.6,1.)
                pos=_crag(rng,X-.35*i,Y-H,Z,.68,.81,H,True)
                if i!=1:crowns.append((*pos,.93))
        for low,high,cap in [(-24.1,-17,11),(17,27.6,14),(40.5,45,14)]:
            for i in range(15):
                X=u(low,high)
                H=u(3,cap+1.)
                pos=_crag(rng,X,-.11,u(8.18,9.04),u(.51,1.34),u(.56,1.17),H,True)
                if i%3!=1:crowns.append((*pos,1.05))
        for idx in np.random.default_rng(3719).permutation(chosen):
            X,Y,Z=map(float,(x[idx],y[idx],z[idx]))
            cell=(round(X*.46),round(Y*.18),round(Z*.46))
            if cell in occupied:continue
            r=u(1.03,2.63)
            if _reserved(X,Z,1.66*r) or _infall(X,Z,r):continue
            occupied.add(cell)
            h=u(3.6,6.72)*r
            pos=_crag(rng,X,Y-h*.62,Z,r,r*u(.74,1),h,True)
            for j in range(2):
                _crag(rng,X+u(-.46,.46)*r,Y-h*.59,Z+u(-.4,.51)*r,r*.71,r*.56,h*u(.46,.87))
            if rng.random()<.87:crowns.append((*pos,r))
            if len(occupied)>=375:break
    with group('Leaf_Ravine'):
        for X,Y,Z,r in crowns:
            color=rng.choice(PINE)
            h=r*u(1.35,3.28)
            if _reserved(X,Z,.4*h): continue
            _fir(rng,X,Y-.16*h,Z,h,color,True)
            for j in range(3):
                a=u(0,tau)
                _fir(rng,X+.25*r*cos(a),Y-.23*r,Z+.25*r*sin(a),r*u(.33,1.08),rng.choice(OAK),False)

def build():
    rng=random.Random(4161)
    A,s,w=_ground()
    _cascades(rng)
    _stonebanks(rng)
    _forest(rng,A,s,w)
    _escarpments(rng,A,s)
