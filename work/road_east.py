"""Southern entries of the traveller's gazetteer, Y-up. A separate model per entry."""
from geo import *
from hinterland import _fb, _ease
from valley_land import _fir, _broadleaf, _crag
import geo

R=random.Random()
U=R.uniform
S=R.choice
fired='#dc4b2a'
moon='#67efe0'
pearl='#e5e5dc'
putty='#bcb9ab'
ash='#77797e'
slate='#47515a'
coal='#282731'
jet='#32363d'
chalk='#f1eddb'
seaGlass='#708993'
gold='#ceae71'

def mesh(name,pos,col,alt=None):
    q=pos.reshape(-1,3,3).astype('f')
    c=np.clip(col,0,255).astype('u1').reshape(-1,3)
    if alt is None: groups[name]=(q,c)
    else:
        assigned=np.zeros(len(c),dtype=bool)
        for k,m,t in alt:
            mask=m&~assigned
            if mask.any():groups[k]=(q[mask],np.broadcast_to(rgb(t),c[mask].shape).copy().astype('u1'))
            assigned|=m
        groups[name]=q[~assigned],c[~assigned]

def faces_of_grid(grid):
    a=grid[:-1,:-1];b=grid[1:,:-1];c=grid[1:,1:];d=grid[:-1,1:]
    return np.concatenate((np.stack((a,b,c),2),np.stack((a,c,d),2))).reshape(-1,3,3)

def rim(x,z,seed=241,height=1):
    a=_fb(x,z,42.,seed)
    b=_fb(x,z,14.,seed+1)
    c=_fb(x,z,6.,seed+2)
    d=np.hypot(x,z)
    theta=np.arctan2(z,x)
    r=d+a*21+b*9
    # The horizon is formed by two overlapping, offset folds.
    h=116+38*np.cos(theta*8+.84*a)+36*a+13*b+6*c
    j=86+40*np.sin(theta*11+.4*b)+21*a+12*b+3*c
    return np.maximum(h*_ease(1-abs(r-321)/153),j*_ease(1-abs(r-237)/107))*height

def build(i):
    R.seed(929+i)
    groups.clear()
    if i==24:return doom()
    if i==23:return morgul()
    if i==22:return ruins()
    if i==21:return city()
    raise ValueError(i)

def doom():
    rng=np.random.default_rng(218)
    # Polar sampling keeps the summit and radial dykes well resolved.
    dist=np.r_[np.arange(.12,30,.285),np.arange(30,114,.594),np.arange(114,179,1.32),np.arange(179,371,4.8),np.arange(371,726,14.)]
    theta=np.linspace(0,tau,411)
    a,r=np.meshgrid(theta,dist)
    r+=rng.uniform(-.084,.084,a.shape)
    a+=rng.uniform(-.0024,.0024,a.shape)
    a[:,-1]=a[:,0]+tau;r[:,-1]=r[:,0]
    x=np.sin(a)*r;z=np.cos(a)*r-20
    n=_fb(x,z,8.1,56)
    p=_fb(x,z,2.33,440)
    grain=_fb(x,z,.95,543)
    turns=np.sin(8*a+n)*1.3+np.cos(17*a+.23*n)+np.cos(4*a+1.4)
    deflect=np.sin(a*3+1.7)*4+np.cos(a*9+1)+n*2.1
    delta=r-13.5+np.sin(a*5)*1.12+n*1.5
    cone=np.maximum(0,1.-np.maximum(delta,0)/116.)**1.73
    crown=79*cone+_ease(np.abs(delta)/10.)*_ease((133-r)/51.)*(4*turns+deflect)+1.4*turns
    crown=np.where(delta<0,79+np.maximum(-13,delta*1.54)+turns,crown)
    # Low, sharp, irregular channels are cut directly out of the rock.
    ridge=np.zeros_like(a)+5.
    for j,(th,span,width) in enumerate([(0.24,144,1.1),(.26,109,1.),(.65,70,.83),(.93,39,.28),(-.53,83,.82),(-.87,120,.72),(1.86,121,.6),(2.64,81,.56),(4.0,72,.81),(5.07,52,.72)]):
        turn=th+np.sin(r*(.064+j*.002)+1.7*j)*.075+np.sin(r*.245+j)*.024+.012*np.sin(r*.77+2*j)+.011*n
        d=abs(np.sin((a-turn)/2))*2*r
        w=width*(.84+.18*np.sin(13*j+r*.23)+.39*n+.245*p)*(1+r/100)
        cut=np.maximum(d-w,(r-span)*.25)
        ridge=np.minimum(ridge,cut)
    h=crown+2.6+n*1.47+p*.86+grain*.59
    h-=2.47*_ease((ridge+1.3)/-1.7+1.7)
    h+=rim(x,z,122,.56)+_ease((r-90.)/44.)*(7.2*_fb(x,z,20.,5435)+2.1*p+2.7)
    h[-1]=0
    avg=lambda v:np.concatenate([v.ravel() for v in ((v[:-1,:-1]+v[1:,:-1]+v[1:,1:])/3,(v[:-1,:-1]+v[:-1,1:]+v[1:,1:])/3)])
    faces=faces_of_grid(np.stack((x,h,z),axis=-1))
    channel=avg(ridge);rad=avg(r);fine=avg(grain)
    lava=channel<.084+fine*.27
    debris=avg(n)*.1+.4*avg(p)+fine*.21
    colour=(1+debris[:,None])*np.array([77,69,68])
    colour+=np.maximum(0,1.-channel[:,None]/3.)**1.6*np.array([69,3,-9])
    mesh('Rock_Gorgoroth',faces,colour,[('Magma_Run',lava,fired)])
    with group('Magma_Crucible'):
        cyl(0,69.,-20.,9.1,12.87,6.5,fired,96)
        for j in range(169):
            ang=U(0,tau);rad=U(1,10)
            sz=U(.09,.51)
            ell(cos(ang)*rad,75.46+U(0,.32),sin(ang)*rad-20,sz,.15,sz,fired,5,3)
    with group('Rock_Scree'):
        for k in range(1052):
            j=R.randrange(31,292);l=R.randrange(410)
            if ridge[j,l]<.15:continue
            s=U(.26,1.74);c=tint('#53474a',U(.58,1.27))
            ell(x[j,l],h[j,l]-.28*s,z[j,l],s*.89,s*U(.65,1.65),s,c,5,3)
    return (48,87,137),(-6,55,-19),48,1,(-13,3,1),False

def land(site):
    # Non-uniform sampling keeps nearby banks and gullies fine-grained.
    u=np.r_[np.arange(.825,73,.826),np.arange(74,130,1.79),np.arange(131,249,3.72),np.arange(250,387,6.1),np.arange(389,770,25)]
    if site==21:u=np.r_[np.arange(.97,73,.99),np.arange(74,130,2.06),np.arange(131,249,4.31),np.arange(250,387,6.1),np.arange(389,770,25)]
    if site==23:u=np.r_[np.arange(.745,73,.742),np.arange(74,130,1.73),np.arange(131,249,3.72),np.arange(250,387,6.1),np.arange(389,770,25)]
    k=np.r_[-u[::-1],0,u]
    x,z=np.meshgrid(k,k)
    rng=np.random.default_rng(site)
    x+=rng.uniform(-.19,.19,x.shape)*np.gradient(k)[None,:]
    z+=rng.uniform(-.19,.19,z.shape)*np.gradient(k)[:,None]
    index=site*13
    a=_fb(x,z,24.,index);b=_fb(x,z,9.,index+1);c=_fb(x,z,2.72,index+2)
    d=np.hypot(x,z)
    ridge=rim(x,z,index+59,1)
    if site==23:
        cl=abs(x-12*np.sin(z*.033)+a*13+b*2.3)
        flank=np.maximum(cl-44,-z-64)
        shoulder=_ease((flank+19)/98)
        h=2+shoulder*(69+11*a+12*b+4*c+21*_fb(x,z,31,55))+ridge
        h+=np.maximum(0,1.-np.abs(flank-29)/45)*(10+19*b-6*c)
        h+=_ease((46-np.hypot(x+1,z+19))/15)*(11+3*a+1.7*b)
        h+=2.38*b+.78*c+1.8*a
        h-=5*_ease((9-abs(x-6*np.sin(.061*z)))/7)*_ease(z/28)
    if site==22:
        bank=_ease((abs(x-6*np.sin(z*.052)-2*b-2.4*a)-16)/12)
        h=-3.2+bank*(5.6+1.45*b+.86*c+3.1*a)
        h+=_ease((d-64.)/81.)*(18+12*a+3*b+2*c)+ridge*.62
    if site==21:
        depth=abs(x+9.-a*11-b*4)
        peak=np.maximum(0,1.-np.hypot(depth/120,(z+136-19*a-6*b)/107.))**1.27
        butt=np.maximum(0,1.-np.hypot((x+94-13*a)/61,(z+69-12*a)/106))
        skirt=np.maximum(0,1.-np.hypot((x-95-4*a)/41,(z+109-11*a)/76))
        h=2+np.maximum.reduce((peak*184,butt*106,skirt*98,ridge))
        h+=_ease((d-67)/71)*(9+6.5*a+3.1*b+1.3*c)
        h+=_ease((h-4)/21)*(13*b+3.7*c)
        h+=1.38*b+.49*c
        h=2+(h-2)*_ease((d-47)/19)
        h=2+(h-2)*(1-.31*_ease((d-100.)/80))
        # Open the valley south of the city and keep the northern peaks
        # irregular in silhouette, with one dominant high massif.
        h=2+(h-2)*(1-.944*_ease((z-31)/39)*_ease((266-d)/72))
        h=2+(h-2)*(1.-.42*_ease((abs(x)-108)/115))
        trail=.24*z+.005*(z-64)**2
        h=2+(h-2)*(1.-_ease((z-54)/5)*_ease((156-z)/6)*_ease((5-abs(trail-x))/2.37))
    grid=np.stack((x,h,z),axis=-1)
    pts=faces_of_grid(grid)
    x,y,z=pts.mean(1).T
    slope=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0])
    incline=np.abs(slope[:,1])/np.linalg.norm(slope,axis=1)
    tone=_fb(x,z,13,index+3)*.145+_fb(x,z,4,index+4)*.109
    col=np.array([114,121,120])*(1+tone[:,None]+.12*incline[:,None])
    if site==23:
        col*=np.array([.79,.735,.735])
        col+=np.maximum(0,1.-np.hypot(x,z+7)/66)[:,None]*np.array([0,18,15])
    else:
        grass=_ease((incline-.57)*2.66)*_ease((56-y)/37.)
        green=np.array([87,111,65])*(.84+tone[:,None]*.9+.21*incline[:,None])
        col=col*(1-grass[:,None])+green*grass[:,None]
    mesh('Rock_Glen',pts,col)
    return x,y,z,incline

def classify(src,rules):
    pts,colors=groups.pop(src)
    remain=np.ones(len(colors),dtype=bool)
    for title,keys in rules.items():
        mask=np.zeros(len(colors),dtype=bool)
        for col in keys:mask|=np.all(colors==rgb(col),axis=1)
        if mask.any():groups[title]=(pts[mask],colors[mask])
        remain&=~mask
    groups[src]=pts[remain],colors[remain]

def arch(x,y,z,r,t,deep,col,N=15,start=0,end=pi):
    for j in range(N+1):
        a=start+(end-start)*j/N
        now=[(x+radius*cos(a),y+radius*sin(a),z+d) for radius,d in [(r,-deep/2),(r,deep/2),(r+t,deep/2),(r+t,-deep/2)]]
        if j:
            c=tint(col,U(.87,1.02))
            for k in range(4):quad(prev[k],prev[k-1],now[k-1],now[k],c)
        if j in (0,N):quad(*now,col)
        prev=now

def link(gap,top,width,col,broken=False):
    # Deep piers with narrow buttresses, water-side cutwaters and spandrels.
    r=.397*gap
    spring=top-1.1-r
    for s in [-1,1]:
        x=gap*.5*s
        box(x,spring/2-1,0,gap-2*r,spring+2.1,width,col)
        for z in [-1,1]:
            f=z*width*.48
            cyl(x,-1,f,.98,.75,spring+1,col,7)
            cyl(x,spring,f,.84,.72,.42,putty,7)
        box(x,spring-.135,0,gap-2*r+.28,.39,width+.42,putty)
    ends=[(0,U(.43,.78)),(U(2.1,2.7),pi)] if broken else [(0,pi)]
    for start,end in ends:
        arch(0,spring,0,r,.52,width+.16,col,16,start,end)
        n=13
        for j in range(n+1):
            a=start+(end-start)*j/n
            x=cos(a)*(r+.474)
            low=spring+sin(a)*(r+.47)
            now=[(x,yy,z) for yy,z in ((low,-width/2),(low,width/2),(top,width/2),(top,-width/2))]
            if j:
                for k in range(1,4):quad(prev[k],prev[k-1],now[k-1],now[k],col)
            if j in (0,n):quad(*now,col)
            prev=now
        xr=min(cos(start),cos(end))*(r+.474)
        xl=max(cos(start),cos(end))*(r+.474)
        for side in (-1,1):
            z=side*(width-.27)/2
            box((xl+xr)*.5,top+.05,z,xl-xr,.23,.56,putty)
            box((xl+xr)*.5,top+.38,z,xl-xr,.53,.31,col)
            box((xl+xr)*.5,top+.702,z,xl-xr,.14,.39,ash)
    for s in [-1,1]:
        box((gap*.5+r+.4)*.5*s,(top+spring)*.5,0,gap*.5-r-.4,top-spring,width,col)

def drum(radius,y,top,colour,trim,n=72):
    cyl(0,y,0,radius+.58,radius,top-y,colour,n)
    for level,base,end,H,col in [(top-1,radius+.02,radius+.49,.47,trim),(top-.53,radius+.49,radius+.49,.16,colour),(top-.37,radius+.25,radius+.39,.37,trim)]:
        cyl(0,level,0,base,end,H,col,n)
    for j in range(n):
        a=(j+.5)*tau/n
        with transform(radius*sin(a),top,radius*cos(a),degrees(a)):
            box(0,.26,0,radius*tau/n+.12,.55,.39,colour)
            if j%3==0:
                box(0,-.47,0,.75,2.69,1.39,trim)
                box(0,.86,0,.83,.13,1.46,colour)
            else:
                box(0,.63,0,radius*tau/n+.12,.18,.52,trim)

def lance(x,y,z,w,h,col):
    q=w/2
    quad((x-q,y,z),(x+q,y,z),(x+q,y+h-w,z),(x-q,y+h-w,z),col)
    tri((x-q,y+h-w,z),(x+q,y+h-w,z),(x,y+h,z),col)

def needle(x,y,z,r,h,primary=False):
    with transform(x,y,z):
        n=16 if primary else 8
        cyl(0,0,0,r*1.34,r,h*.74,slate,n)
        for fy,a,b,t in [(.48,1.17,1.26,.029),(.53,1.17,1.2,.012),(.62,1.11,1.35,.06),(.679,1.37,1.38,.021),(.701,1.22,1.15,.046)]:
            cyl(0,h*fy,0,r*a,r*b,h*t,ash,n)
        cyl(0,.741*h,0,1.14*r,.12*r,.255*h,jet,n)
        cyl(0,h*.695,0,1.39*r,1.386*r,.006*h,moon,n)
        for i in range(n):
            a=tau*(i+.5)/n
            with transform(r*sin(a),0,r*cos(a),degrees(a)):
                L=h*(1.09 if i%2 and primary else U(.79,.95))
                beam( (.0,.64*h,r*.21),(0,L,r*.43),.23*r,jet,5,.016*r)
                if i%2==1:
                    lance(0,h*.27,r*.19,r*.21,h*.19,moon if primary or R.random()<.54 else coal)
                    lance(0,h*.538,r*.21,r*.29,h*.083,moon if primary or R.random()<.39 else coal)
                else:
                    beam((0,h*.02,r*.32),(0,h*.57,r*.207),.19*r,jet,5,.1*r)

def morgul():
    x,y,z,k=land(23)
    with group('Wood_Blight'):
        # Wind-broken pollards on the lip of the ravine, the old roots still
        # clinging to shale. Specimens nearest the road retain smaller twigs.
        candidates=np.flatnonzero((abs(x)>8)&(abs(x)<39)&(z>8)&(z<68)&(k>.55)&(y>.9))
        for idx in R.choices(candidates,k=43):
            low=x[idx],y[idx]-.47,z[idx]
            scale=U(2.1,5.71)
            lean=U(-.35,.24)
            x0,y0,z0=low
            c=S(['#474942','#514841','#363c3a'])
            def branch(q,angle,rise,m,disp,depth):
                x1,y1,z1=q
                mid=(x1+cos(angle)*disp*.67,y1+rise*.5,z1+sin(angle)*disp*.67)
                tip=(x1+cos(angle)*disp,y1+rise,z1+sin(angle)*disp)
                tube((q,mid,tip),(m,m*.59,m*.23),c,5)
                if depth:
                    branch(mid,angle+U(.66,1.79),rise*U(.47,.89),m*.49,disp*U(.81,1.71),depth-1)
                    branch(tip,angle-U(.22,1.59),rise*U(.29,.68),m*.38,disp*U(.44,.99),depth-1)
            branch(low,U(0,tau),scale*.84,scale*.045,scale*.3,3)
            for i in range(2):
                branch((x0,y0+scale*.25,z0),i*pi+U(-.4,.83),scale*U(.28,.64),scale*.024,scale*.28,2)
    with group('Stone_Fane'):
        with transform(-1.,0,-20.):
            for r,h,b,n in [(32,19,6,75),(24,24,13,63),(15,32,19,45)]:
                drum(r,b,h,'#626b6f',ash,n)
                for j in range(n):
                    a=(j+.5)*tau/n
                    with transform(r*sin(a),h,r*cos(a),degrees(a)):
                        if j%5==1 and j>1 and j<n-3:
                            needle(0,-7,0,U(1.15,1.82),U(11,23))
                        else:
                            lance(0,-4.27,.16,.53,2.4,moon if j%4 else coal)
                            box(0,2.1,-3,U(1.32,2.35),U(3.7,8),U(2.1,3.27),slate)
            needle(0,31,-4,5.75,43,True)
            for j in range(7):
                a=j*tau/7+.49
                needle(10*sin(a),31,10*cos(a),U(1.1,1.81),U(9,18))
            for side in (-1,1):
                needle(side*5.54,8,31.6,2.36,26+side*1.7)
            box(0,14.63,32,8.1,11,2.68,slate)
            lance(0,10,33.45,6.7,11.4,moon)
            lance(0,9.9,33.55,5.68,10.38,coal)
            for side in (-1,1):
                beam((side*5,17,33.382),(0,24,33.382),.47,ash,6)
                beam((side*4.57,17,33.468),(0,23.4,33.468),.081,moon,6)
        for j in range(9):
            with transform(-1,0,17.79+j*8.64,90):
                link(8.64,10.3,4.14,slate)
                for sign in (-1,1):
                    box(0,11.08,sign*1.94,8.64,.05,.18,ash)
                    if j%2==0:needle(4.32,9,sign*1.94,.43,U(3.3,5.67))
                    else:
                        cyl(4.32,10.43,sign*1.94,.3,.25,.75,ash,7)
                        cyl(4.32,11.27,sign*1.94,.19,.11,.27,moon,7)
    classify('Stone_Fane',{'Wisp_Moon':[moon],'Obsidian_Horn':[jet,coal]})
    with group('Rock_Spines'):
        candidates=np.flatnonzero((abs(x)>31)&(abs(x)<110)&(z>-110)&(z<104)&(y<73))
        for i in R.choices(candidates,k=409):
            a=U(.63,4.3);s=U(.59,1.4)
            _crag(R,x[i],y[i]-a*.27,z[i],a,a*s,a*U(1.6,5.3),False)
        for i in R.choices(np.flatnonzero((abs(x)<28)&(z>17)&(z<79)),k=487):
            r=U(.17,1.78)
            _crag(R,x[i],y[i]-.23*r,z[i],r,r*1.3,r*.79)
    with group('Wisp_Swamp'):
        for i in R.choices(np.flatnonzero((abs(x)<25)&(z>17)&(z<68)&(y>.41)),k=177):
            for j in range(4):
                a=U(0,tau);r=U(.045,.36)
                ell(x[i]+r*sin(a),y[i]+U(.06,.21),z[i]+r*cos(a),.067,.14,.071,moon,4,3)
    return (14.48,16.9,73.9),(-6.3,31,-14),59,4,(-3.7,.51,-2.4),True

def soft_banks(terrain,site):
    x,y,z,k=terrain
    o=np.hypot(x,z)
    if site==22:
        allowed=((abs(x)>28)&(abs(x)<93)&(abs(z)<97)&(abs(z+12)>9))
    else:
        allowed=(o>71)&(abs(x-9)>6)&(abs(z)<123)
    candidates=np.flatnonzero(allowed&(y>.09)&(y<44)&(k>.61))
    branches=[]
    with group('Leaf_South'):
        for i in R.choices(candidates,k=245 if site==22 else 185):
            col=S(['#799155','#59693d','#947b3b','#52683d','#2f4c37'])
            _broadleaf(R,x[i],y[i],z[i],U(1.62,6.7),col,branches,False)
        for i in R.choices(np.flatnonzero((k>.65)&(y>9)&(y<69)&(o>95)&(o<207)),k=640):
            _fir(R,x[i],y[i]-.27,z[i],U(4,11),S(['#466044','#334c3c','#244339','#617745']),False)
    with group('Wood_South'):
        for a,b,w,e,c in branches:beam(a,b,w,c,5,e)
    with group('Rock_South'):
        near=np.flatnonzero((abs(x)<46)&(y<4.5)&(y>-.35)&(abs(z)<51)) if site==22 else candidates
        for i in R.choices(near,k=451):
            s=U(.26,1.72)
            _crag(R,x[i],y[i],z[i],s,s*U(.86,1.31),s*U(.5,.85))

def pillar(x,y,z,w,h,col):
    cyl(x,y,z,w*1.18,w,.16*h,col,9)
    cyl(x,y+.15*h,z,w*.84,w*.72,.73*h,col,9)
    cyl(x,y+.87*h,z,w*.92,w*1.13,.13*h,col,9)
    box(x,y+.98*h,z,w*2.32,.19,w*2.32,putty)

def pendent(x,y,z,r,h,col,n,fracture=0.,tilt=0.):
    for i in range(n):
        a=i*tau/n
        if fracture>0 and abs(sin((a-tilt)*.5))<fracture:continue
        first=True
        nh=9
        shorten=R.randrange(2,7) if fracture>0 and abs(sin((a-tilt)*.5))<fracture+.172 else 0
        for k in range(nh+1-shorten):
            s=pi*.5*k/nh
            span=max(.008,cos(s))*r
            y1=y+h*sin(s)
            q=[(x+span*sin(t),y1,z+span*cos(t)) for t in (a,a+tau/n)]
            if not first:quad(prev[0],prev[1],q[1],q[0],tint(col,1.-.04*(i%3)))
            first=False
            prev=q

def broken_court(x,y,z,turn,scale):
    with transform(x,y,z,turn,scale):
        cyl(0,-6,0,7.1,7.1,6.1,ash,16)
        cyl(0,-.06,0,7.3,7.18,.56,putty,16)
        cyl(0,.5,0,6.91,6.85,.52,putty,16)
        for i in range(16):
            a=i*pi/8
            with transform(sin(a)*5.68,1,cos(a)*5.68,degrees(a)):
                if i in (0,1,14,15):cyl(0,0,0,.52,.44,U(.85,3.84),putty,10)
                else:pillar(0,0,0,.47,6.85,pearl)
            if i not in (0,1,13,14,15):
                b=a+pi/16
                with transform(5.58*sin(b),7.89,5.58*cos(b),degrees(b)):
                    box(0,.52,0,2.39,1.1,1.1,ash)
                    box(0,1.22,0,2.59,.3,1.46,putty)
                    arch(0,.01,0,.63,.33,1,pearl,7)
                    box(0,1.75,0,2.41,.8,.91,pearl)
        pendent(0,10,0,6.13,6.57,slate,32,.457,.12)
        for i in (2,4,6,8,10,12):
            a=i*pi/8
            pts=[(6.17*sin(a)*cos(t),10+6.62*sin(t),6.17*cos(a)*cos(t)) for t in np.linspace(0,pi*.5,11)]
            tube(pts,.127,ash,5)
        beam((1,.95,1.5),(3.22,1.01,4.4),.42,pearl,9)
        for i in range(22):
            s=U(.11,.84);ell(U(-4.3,4),1.01,U(-1.2,4),s,s*.61,s*.86,putty,5,3)

def shattered(x,y,z,angle,size):
    with transform(x,y,z,angle,size):
        c=S([putty,ash,'#a1998c','#d4cca9','#aca89e'])
        h=R.choice([3,4,6,8,9])
        box(0,-2.4,0,6.6,5.2,4.67,ash)
        for i in range(3):
            with transform(0,0,0,i*90):
                n=3 if i%2 else 5
                f=3.22 if i%2 else 2.19
                for j in range(n):
                    w=(6.6 if n==5 else 4.62)/n
                    xi=(j-(n-1)/2)*w
                    top=U(.3,h) if R.random()<.34 else h
                    box(xi,top*.49,f,w,top,.43,c)
                    box(xi,top+.18,f,U(.43,w),.4,.55,tint(c,U(.89,1.2)))
                    if top>3.48:
                        lance(xi,.81,f+.224,.63,2.36,coal)
                        if top>6.7:lance(xi,4.34,f+.224,.56,1.86,coal)
        if R.random()<.69:
            beam((-2.93,h-.84,-2.05),(2.86,h-1.3,1.69),.15,'#493f3b',5)

def ruins():
    terr=land(22)
    soft_banks(terr,22)
    with group('Stone_Fallen'):
        # A drowned reach of the Anduin, seen from below the broken crossing.
        for i in range(-3,4):
            with transform(i*10.2,0,-12):
                link(10.2,7.83,5.26,'#aaa295',i==0)
                if i in (-2,1):
                    for side in [-1,1]:
                        box(5.1,9.84,side*2.37,1.84,4.01,1.74,putty)
                        box(5.1,11.83,side*2.37,2.13,.26,2.1,ash)
                        for j in [-1,1]:box(5.1+j*.79,12.22,side*2.37,.35,.54,1.8,putty)
        for side in (-1,1):
            for i in range(-2,5):
                x=side*(24+2*sin(i+2));z=i*7.7+1
                if abs(z+12)<5:continue
                with transform(x,0,z,90*side):
                    box(0,.73,0,7.81,4.61,5.06,ash)
                    for h in range(4):
                        for j in range(R.randrange(1,6)):
                            if j>3:continue
                            box(h*1.91-2.83,3.24+j*.39,2.35,1.87,.375,.73,putty)
                    if i in (0,1,3):
                        cyl(3.33,-1,2.1,1.6,1.38,U(4,10),ash,9)
            for i in range(62):
                x=side*(R.randrange(6)*8.91+32.7+U(-1,1))
                z=R.randrange(15)*9.08-83+U(-2,2)
                if abs(z+12)<4:continue
                if side<0 and abs(x+30)<9 and abs(z-6)<12:continue
                if side>0 and abs(x-30)<13 and abs(z+22)<12:continue
                if i%19==4:continue
                shattered(x,3,z,side*U(-14,14),U(.9,1.56))
        broken_court(-30.83,3.44,-2.41,106,1.31)
        with transform(30.8,.31,-19.45,-16,1.34):
            box(0,5,0,9.5,10,8.5,ash)
            for k in range(4):
                with transform(0,0,0,k*90):
                    for j in range(4):
                        f=4.2 if k%2==0 else 4.71
                        x0=(j-1.5)*2.1
                        box(x0,9,f,2.1,9.7,.76,putty)
                        lance(x0,7.63,f+.43,.91,4.7,slate)
                        box(x0,14.1,f,2.11,.57,1.17,ash)
                        for m in range(R.randrange(1,6)):
                            box(x0+U(-.16,.13),14.78+m*.77,f,U(1.65,2.15),.74,.92,putty)
            for j in [-1,1]:
                for k in [-1,1]:
                    y=U(13,20)
                    cyl(j*4.2,0,k*4.25,1.24,.98,y,putty,9)
                    cyl(j*4.2,y,k*4.25,1.14,1.26,.37,ash,9)
            for j in range(5):
                beam((-4.2,14,4.25),(U(-2,3),U(12,16),U(-4,1)),.21,'#392e26',5)
        for x0,y0,z0 in [(-3.41,3.81,-10.),(2.47,4.66,-14.12)]:
            for j in range(8):
                with transform(x0+U(-1,2),y0-j*.47,z0+U(-.7,1),U(-48,45)):
                    box(0,0,0,U(1.14,2.4),.61,U(.72,1.8),putty)
        for j in range(8):
            z0=-10.32-.3*j
            beam((-3.6,6.89,z0),(U(-1.65,2.04),U(2.18,5.7),z0+U(-1.12,1.2)),.16,'#372c29',5)
        broken_court(-52,5,-54,35,1.45)
        for j in range(5):
            with transform(18.5,0,7+j*4.82,90):
                cyl(0,-1,0,1.27,1.11,2.65,ash,8)
                if j<3:
                    pillar(0,1.62,0,.63,7.91,putty)
                    box(0,9.55,0,4.91,.82,1.36,ash)
                    if j<2:arch(-2.41,7.65,0,1.71,.49,1.32,putty)
                else:cyl(0,1.62,0,.55,.54,U(.59,3.1),putty,9)
        for j in range(54):
            x=U(-7.1,8);z=U(-13.6,-7)
            r=U(.25,1.68)
            ell(x,U(-.44,.01),z,r,U(.3,1.4),r*.9,tint(putty,U(.57,.95)),5,3)
    classify('Stone_Fallen',{'Slate_Copper':[slate]})
    X,Y,Z,K=terr
    island=np.flatnonzero((Y<1.22)&(Y>-.21)&(abs(X)<32)&(Z>-19)&(Z<38))
    with group('Grass_Rush'):
        for i in R.choices(island,k=197):
            for j in range(8):
                r=U(.015,.49);a=U(0,tau)
                x=X[i]+r*cos(a);y=Y[i]-.067;z=Z[i]+r*sin(a)
                h=U(.34,1.48)
                c=S(['#868554','#61703d','#777441','#97a362','#425734'])
                tri((x-.04,y,z+.014),(x+.07,y,z-.028),(x+.37*h*cos(a),y+h,z+.37*h*sin(a)),c)
                if j%5==0:
                    beam((x,y,z),(x+r*.31,y+h*.84,z),.014,c,4)
                    cyl(x+r*.31,y+h*.84,z,.033,.019,.2,'#755442',4)
    with group('Leaf_Bramble'):
        for j in range(16):
            for k in range(7):
                s=U(.13,.57)
                ell(18.3+U(-1.2,1.5),9.53+U(-.47,.52),U(5.7,18.4),s,.92*s,s*1.4,S(['#4b612d','#647334','#4e5e23']),6,3)
    return (-14.59,5.89,31.42),(2.87,7.64,-10.5),56,1,(2.35,.79,-3.11),True

def tenement(x,y,z,ang,w,d,h,col,roof,ornate=True):
    with transform(x,y,z,ang):
        box(0,h*.5,0,w,h,d,col)
        box(0,h-.11,0,w+.18,.22,d+.21,pearl)
        dy=h+min(2.71,w*U(.16,.57))
        over=.193
        for s in [-1,1]:
            a=w*.5+over
            b=d*.5+over
            quad((s*a,h,b),(s*a,h,-b),(0,dy,-b),(0,dy,b),roof)
            tri((-w*.5,h,d*.5*s),(w*.5,h,d*.5*s),(0,dy,d*.5*s),col)
        if ornate:
            for j in range(2+(int(ang*3)%3)):
                q=(j-(1+int(ang*3)%3)/2)*w*.22
                lance(q,h-1.79,d*.5+.025,.44,1.29,coal)
            if h>4.:
                lance(0,0,d*.5+.03,.84,1.89,ash)
                box(-w*.24,dy-.63,-d*.236,.47,1.71,.58,col)
                box(-w*.24,dy+.27,-d*.236,.55,.17,.62,putty)

def watch(x,y,z,r,h,n=9,dome=False,tall=False):
    with transform(x,y,z):
        col=S([pearl,'#dcd9ce','#d2d1cc'])
        cyl(0,0,0,r*1.12,r*.91,h*.78,col,n)
        cyl(0,h*.754,0,r*.94,r*1.16,.049*h,putty,n)
        cyl(0,h*.798,0,r*1.163,r*1.161,.016*h,pearl,n)
        cyl(0,h*.81,0,r*1.068,r*1.06,.17*h,col,n)
        cyl(0,h*.978,0,r*1.18,r*1.16,.022*h,putty,n)
        for i in range(n):
            a=tau*(i+.5)/n
            with transform(sin(a)*r,h*.817,cos(a)*r,degrees(a)):
                lance(0,0,.066,r*.35,h*.14,slate)
                if tall:
                    lance(0,-.45*h,.07,r*.29,h*.24,slate)
                    beam((r*.25,-.79*h,r*.069),(r*.25,h*.173,r*.041),.12,pearl,6,.081)
        if dome:
            pendent(0,h,0,r*1.122,r*1.035,seaGlass,18)
            cyl(0,h+r*.96,0,r*.13,r*.127,r*.22,gold,7)
            cyl(0,h+r*1.14,0,r*.09,.01,r*.83,gold,7)
        else:
            cyl(0,h,0,r*1.112,.026,r*1.65,S([slate,seaGlass]),n)
        if tall:
            for i in range(n):
                a=tau*i/n
                with transform(sin(a)*r,h,cos(a)*r,degrees(a)):
                    cyl(0,-.6,0,.25,.12,1.4,pearl,7)
                    cyl(0,.77,0,.14,.02,1.63,pearl,7)

def spur():
    # The prow is a faulted limestone outcrop rising through the streets.
    # Jacquard bedding and dropped joints continue right around the nose.
    r=random.Random(72)
    heights=np.r_[np.arange(1,58.15,.68),58.68,59.34]
    front=np.r_[np.arange(6.8,52.04,.61),52.12]
    def profile(y,z,s,angle=0.):
        f=(59.34-y)/58.34
        edge=(1.-exp(-f*9.))*min(max((z-7)/9.,0.),1.)
        clast=.64*sin(y*.74-z*.21)+.28*sin(y*2.14+z*.85)
        cleave=z-.22*y+1.17*sin(y*.14+z*.035)
        rows=sin(cleave*.81)+.56*cos(2.21*cleave)+.19*sin(cleave*6.42)
        block=1.33*abs(cos(cleave*.55+z*.13))+1.02*sin(z*.47-.22*y)
        w=.83+(52-z)*.145+f*3.69+edge*(rows+clast+block+r.uniform(-.33,.33))
        advance=f*9.4+edge*(.46*clast+1.12*sin(y*.3)+.44*cos(y*1.43))
        return s*max(.6,w),y,z+advance
    with group('Rock_Prow'):
        ends=[]
        for side in (-1,1):
            rows=[]
            for y in heights:
                row=[profile(y,z,side) for z in front]
                if rows:
                    for i in range(1,len(row)):
                        p,q=rows[-1],row
                        band=.94+.11*sin(y*.99+front[i]*.2)+.036*cos(y*3.47+front[i]*1.44)
                        col=tint('#a8a9a2',r.uniform(.91,1.06)*band)
                        quad(p[i-1],p[i],q[i],q[i-1],col)
                rows.append(row)
            ends.append([row[-1] for row in rows])
        previous=None
        for j,y in enumerate(heights):
            p,q=ends[0][j],ends[1][j]
            row=[p]
            for i in range(1,8):
                a=i/8
                dx=p[0]*(1.-a)+q[0]*a
                dz=p[2]+(59.34-y)*.017*(4*sin(a*pi)+r.uniform(-.54,.62))
                row.append((dx,y,dz))
            row.append(q)
            if previous is not None:
                for i in range(1,len(row)):
                    quad(previous[i-1],previous[i],row[i],row[i-1],tint('#a8a69d',r.uniform(.86,1.08)))
            previous=row
        for s in [-1,1]:
            for i in range(51):
                z=r.uniform(12,49)
                y=r.uniform(9,48)
                x=profile(y,z,s)[0]*.9
                crest=min(58.35,y+r.uniform(7.,21.))
                path=[(x*.73,y-5.1,z+.91),(x,y,z+.41),(x*.94,crest-2.68,z-1.),(x*.69,crest,z-1.9)]
                tube(path,[1.46,r.uniform(1.22,2.57),.93,.16],r.choice(['#90938a','#9a9f91','#82857c','#b0b0a2']),6)
    with group('Stone_Lookout'):
        for side in [-1,1]:
            p0=(side*7.7,59.9,6)
            p1=(side*.99,59.9,52.3)
            quad(p0,p1,(0,59.9,52.3),(0,59.9,6),pearl)
            quad(p0,p1,(p1[0],58.4,p1[2]),(p0[0],58.4,p0[2]),chalk)
            beam(p0,p1,.37,putty,7)
            beam((p0[0],60.76,p0[2]),(p1[0],60.76,p1[2]),.12,pearl,6)
            for i in range(40):
                a=i/39;z=p0[2]*(1-a)+p1[2]*a;x=p0[0]*(1-a)+p1[0]*a
                cyl(x,59.87,z,.12,.09,.91,pearl,5)
            cyl(side,59.78,52.3,.37,.29,1.39,chalk,7)
        box(0,59.18,52.3,2,1.44,.22,pearl)
        box(0,60.27,52.3,2,.86,.31,putty)

def city():
    terr=land(21)
    soft_banks(terr,21)
    spur()
    with group('Stone_Citadel'):
        for level,radius in enumerate([63.,55.,46.2,38.34,30.6,22.6,14.35]):
            top=9.5+8.36*level
            low=top-9.83
            col=S(['#eceae2','#d8d8d2','#e7e6df'])
            drum(radius,low,top,col,putty,int(radius*1.11))
            num=int(tau*radius/5.64)
            for j in range(num):
                a=(j+.7*level)*tau/num
                x=(radius-4.3)*sin(a);z=(radius-4.3)*cos(a)
                if level==6:continue
                if z>0 and abs(x)<1.5+(50-z)*.15:continue
                if j%11==2:
                    watch(x,top-.4,z,U(1.19,1.93),U(7.63,11.8),8,j%3==1)
                else:
                    tenement(x,top-.31,z,degrees(a)+U(-9,9),U(2.88,4.97),U(2.46,4.23),U(3.08,6.72),S([pearl,putty,'#c7c3ba','#dee3df','#ddd5c1']),S([slate,seaGlass,'#536459','#745950','#716c54','#506473','#90796a']),z>-12)
                if j%3==0:
                    with transform(sin(a)*radius,top,cos(a)*radius,degrees(a)):
                        box(0,-4.4,-.38,1.36,10.21,2.67,putty)
                        box(0,.74,-.38,1.56,.29,2.88,pearl)
                        box(0,-2.84,.96,.44,1.72,.061,slate)
            gate=13.52 if level==0 else (26.+level*6.5)*(1 if level%2 else -1)
            with transform(radius*sin(radians(gate)),top,radius*cos(radians(gate)),gate):
                for sign in (-1,1):
                    watch(sign*4.3,-10.5,.11,1.87,13.92,9,not level%2)
                box(0,-3.7,.61,6.8,8.14,1.4,putty)
                box(0,-5.81,1.35,3.62,5.4,.3,slate)
                cyl(0,.44,0,1.13,1.14,1.08,putty,9)
                arch(0,-3.19,1.46,1.8,.64,.57,pearl,12)
                for j in range(9):
                    a=j*pi/8
                    tri((1.79*cos(a),-3.19+1.79*sin(a),1.49),(1.79*cos(a+pi/8),-3.19+1.79*sin(a+pi/8),1.49),(0,-3.26,1.5),slate)
        watch(0,59.3,-3.2,3.42,25.2,12,True,True)
        for j in range(5):
            a=j*tau/5+.55
            watch(9.87*sin(a),59.44,9.87*cos(a),1.46,U(5,12),9,True)
        for s in [-1,1]:
            tenement(s*5.59,59.58,-1,0,5.48,12.18,6.5,pearl,seaGlass)
        with transform(0,84.63,-3.2):
            cyl(0,3,0,.094,.049,7.63,gold,7)
            for j in range(14):
                a=j/14;b=(j+1)/14
                def p(k,up):return(k*4.1,10.42+up*1.93-.8*k+sin(k*7)*.34,.59*sin(8*k))
                quad(p(a,0),p(b,0),p(b,-1),p(a,-1),coal)
        for s in (-1,1):
            with transform(s*55,0,-13,s*28):
                for j in range(6):
                    with transform(j*s*8.7,0,0):
                        link(8.7,9.31,3.72,putty)
    classify('Stone_Citadel',{'Roof_Slate':[slate,seaGlass,'#536459','#745950','#716c54','#506473','#90796a'],'Gold_Spire':[gold]})
    with group('Stone_Way'):
        for j in range(164):
            z=61+j*.53
            x=.24*z+.005*(z-64)**2
            with transform(x,2.07,z,degrees(atan(.24+.01*(z-64)))):
                box(0,-.061,0,4.42,.145,.53*sqrt(1+(.24+.01*(z-64))**2)+.05,tint('#bcad92',U(.86,1)))
                for s in (-1,1):
                    box(s*2.28,0,0,.27,.22,.53*sqrt(1+(.24+.01*(z-64))**2)+.05,ash)
                    if not j%22:
                        cyl(2.32*s,0,0,.39,.29,1.51,putty,7)
                        cyl(2.32*s,1.51,0,.43,.41,.18,pearl,7)
                        ell(s*2.32,1.82,0,.32,.38,.32,pearl,6,3)
    with group('Leaf_Cypress'):
        for level,radius in enumerate([63.,55.,46.2,38.34,30.6,22.6,14.35]):
            top=9.5+8.36*level
            for i in range(8-level):
                a=U(.29,1.94)
                for j in range(3):
                    r=radius-U(.78,2.39)
                    x=r*sin(a)+U(-.96,.97);z=r*cos(a)+U(-.96,.97)
                    height=U(2.7,5.6)
                    ell(x,top+height/2,z,.57,height*.5,.58,S(['#485939','#5b6b49','#375748']),7,5)
    return (86.7,55.3,144.25),(3.9,36.18,5.67),45,0,(-8.3,3.8,-6.1),False
