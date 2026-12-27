"""Wind-scoured meadows and the high mountain rim around Orthanc."""
from geo import *
from hinterland import _fb, _ease
from valley_land import _fir, _crag, _broadleaf, _mix

LEVEL=1.94
# World-space root positions and heights. Keep the view from the stone walk open.
TREES=[
    ('ash',-28,27,10),('ash',32,24,9),('snag',-35,3,8.7),
    ('pine',38,10,11.4),('pine',34,4,7.9),('ash',29,-13,10),
    ('ash',-39,-21,12),('pine',-24,-25,8.6),('pine',-18,-28,6.2),
    ('snag',-2,-27,7.9),('pine',11,-28,10.3),
    ('ash',-26,49,11.3),('snag',17.8,53,8.1),('ash',30,64,14.8),
    ('pine',-38,55,8),('pine',-36,63,11.3),('pine',-32,62,7.4),
    ('ash',-16.1,72,11.2),('snag',-37,78,9),('pine',40,79,11.2),
    ('ash',32,97,8),('snag',-31,97,6.9),('ash',-37,96,6.4)]
# Fallen fragments of the same grey-green schist as the exposed escarpments.
BOULDERS=[
    (-39,33,2.44),(-35.9,35,1.52),(-39,37,1.75),(28,36,1.43),
    (-27,-7,1.72),(-29,-8,1.02),(-40,-13,1.36),(32,-21,1.98),
    (32,1,1.6),(39,0,2.03),(-13,-25,1.61),(18,-28,2.11),
    (-12.6,51.2,1.06),(-16.1,52,1.72),(21.5,47.6,1.24),
    (-26,85,1.63),(-28.4,86,1.48),(16,76,1.04),(18,77.1,1.27),
    (26,88,2.3),(29,86,1.55),(27,91,1.2),(39,58,1.68),(-38,105,2.39)]
PINE=['#173d38','#203f34','#234637','#334f36','#2c523e','#38584a','#28473d']
GROVE=['#517143','#4e6937','#657d37','#727f42','#466844','#526b3a','#4c7047']

def obstacles():
    return ([(x,z,round(h*(.062 if kind=='snag' else .05),2)) for kind,x,z,h in TREES]
            + [(x,z,r) for x,z,r in BOULDERS])

def _relief(x,z):
    # Broad spurs frame a lower pass directly behind the dark spire.
    low=_fb(x,z,38.,1208)
    mid=_fb(x,z,16.,1209)
    fine=_fb(x,z,5.3,1210)
    r=x+low*13+mid*3.7+fine*1.31
    s=z+_fb(x,z,26.,1280)*15.5+4.2*mid
    ridge=np.zeros_like(x)
    for X,Z,H,W,D,A in [
        (-198,-188,129,119,85,.24),(-148,-154,131,59,83,.5),
        (-119,-165,111,61,65,.43),(-92,-187,119,62,83,.56),
        (-63,-156,71,35,53,-.63),(-39,-191,78,84,52,-.11),
        (45,-214,103,93,84,-.12),(73,-167,85,53,56,-.16),
        (104,-155,118,47,87,-.51),(117,-177,148,56,75,-.27),
        (142,-122,107,45,63,-.27),(168,-172,141,73,88,.21),
        (214,-87,126,82,68,-.11),(-226,-89,111,69,93,.58),
        (-255,-15,129,89,78,-.34),(-193,-58,72,66,49,-.16),
        (172,-48,68,53,92,.11),(206,6,114,76,91,.28),
        (232,48,139,84,68,.61),(199,106,95,73,68,-.36),
        (246,156,140,61,87,.23),(-222,82,116,88,77,-.36),
        (-244,142,141,91,79,-.42),(-161,165,84,66,58,.5),
        (-235,241,122,85,92,.63),(-92,249,99,95,64,.33),
        (-36,270,109,46,76,.4),(17,243,65,97,74,-.5),
        (102,275,119,87,73,-.43),(198,225,112,91,53,-.42)]:
        u,v=r-X,s-Z
        d=np.hypot((u*cos(A)-v*sin(A))/W,(v*cos(A)+u*sin(A))/D)
        ridge=np.maximum(ridge,H*np.maximum(0,1.-.71*(np.sqrt(d*d+.013)-.062))**1.31)
    # Shadow range, visible through saddles and between nearer summits.
    d=np.hypot(r,s-26)
    theta=np.arctan2(s-26,r)
    wall=104+30*np.sin(theta*7+.47*mid)+12*np.cos(theta*18+.59*low)+6*mid
    ridge=np.maximum(ridge,wall*np.maximum(0,1.-abs(d-352-14*low-5*mid)/109))
    crests=1.-np.abs(_fb(x*.91,z*1.31,25.,808)+mid*.38+.19*fine)
    ridge*=.936+.126*(crests-.31)+.016*fine
    # A more gently rolling apron for the scattered forest.
    border=np.hypot(np.maximum(abs(x)-44,0.),np.maximum(abs(z-38)-70,0.))
    shoulders=_ease(border/72.)
    fold=_fb(x,z,51.,89)
    soft=14.1+9.7*fold+4.1*mid+8.5*low+1.95*fine
    fringe=1.1+1.5*_fb(x,z,16.,893)+.76*fine
    h=LEVEL+np.maximum(-1.3,(ridge+soft)*shoulders+fringe*_ease(border/10.))
    return np.where(border==0.,LEVEL,h)

def _knots(a,b,count):
    extra=np.r_[np.arange(2.32,66,2.31),np.arange(67,248,2.32),np.arange(250,349,5.),np.arange(349,630,26)]
    return np.r_[a-extra[::-1],np.linspace(a,b,count),b+extra]

def _terrain():
    rng=np.random.default_rng(4945)
    k=_knots(-44,44,59);t=_knots(-32,108,78)
    x,z=np.meshgrid(k,t)
    dx=np.minimum(np.r_[2,np.diff(k)],np.r_[np.diff(k),2])
    dz=np.minimum(np.r_[2,np.diff(t)],np.r_[np.diff(t),2])
    x+=rng.uniform(-.31,.31,x.shape)*dx*(abs(x)!=44)
    z+=rng.uniform(-.31,.31,z.shape)*dz[:,None]*(abs(z-38)!=70)
    h=_relief(x,z)
    grid=np.stack((x,h,z),axis=-1).astype('f')
    a,b,c,d=grid[:-1,:-1],grid[1:,:-1],grid[1:,1:],grid[:-1,1:]
    A=np.concatenate((np.stack((a,b,c),2),np.stack((c,d,a),2))).reshape(-1,3,3)
    x,y,z=A.mean(1).T
    N=np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])
    steep=N[:,1]/np.linalg.norm(N,axis=1)
    meadow=_fb(x,z,21.,75)*.49+_fb(x,z,6.8,88)*.31+.18*_fb(x,z,2.3,13)
    density=_ease(.53+.75*_fb(x,z,32.,126)+.48*_fb(x,z,9.,123))
    density*=_ease((np.maximum(abs(x)-41,abs(z-38)-68))/16.)
    # Grey blue shadows, sage grass and darker stands of spruce. Restrained
    # triangle variation keeps the meadow continuous at player height.
    pasture=_mix(np.array([56,100,69]),np.array([126,151,81]),np.clip(.5+meadow,0,1)[:,None])
    pasture=_mix(pasture,np.array([45,78,59]),density[:,None]*.92)
    bedrock=_mix(np.array([81,94,100]),np.array([156,157,153]),(.6+.55*meadow)[:,None])
    grass=_ease((steep-.42)*1.97+.24*meadow)*_ease((76-y)/33)
    c=_mix(bedrock,pasture,grass[:,None])
    shade=.98+.16*meadow+rng.uniform(-.047,.053,len(A))
    c*=shade[:,None]
    close=(np.abs(x)<66)&(z>-56)&(z<132)&(y<12)&(steep>.72)
    c=np.rint(np.clip(c,0,255)).astype('u1')
    for name,mask in [('Rock_Foothills',~close),('Grass_Sward',close)]:
        groups[name]=A[mask],c[mask]
    return A,steep,density

def _woods(A,steep,density):
    rng=np.random.default_rng(842)
    r=random.Random(408);u=r.uniform
    x,y,z=A.mean(1).T
    border=np.maximum(abs(x)-44,abs(z-38)-70)
    ids=np.flatnonzero((steep>.45)&(border>7.2)&(y<72)&(border<197))
    w=((.11+density**2)*np.exp(-border*.008)*_ease((75-y)/40))[ids]
    w/=w.sum()
    roots=rng.choice(ids,size=3800,replace=False,p=w)
    pts=np.einsum('ij,ijk->ik',rng.dirichlet([2,2,2],size=len(roots)),A[roots])
    branches=[]
    with group('Leaf_Fangorn'):
        for i,(x,y,z) in enumerate(pts.tolist()):
            h=u(4.4,12.7)*(.76+.42*density[roots[i]])
            close=border[roots[i]]<34 and i<1660
            if close and r.random()<.22:
                _broadleaf(r,x,y-.2,z,h*.71,r.choice(GROVE),branches,False)
            else:
                _fir(r,x,y-.065*h,z,h,r.choice(PINE),close)
                if close:branches.append(((x,y-.22*h,z),(x,y+.3*h,z),.027*h,.014*h,'#544239'))
    with group('Wood_Slopes'):
        for a,b,R,T,c in branches:beam(a,b,R,c,4,T)
    with group('Rock_Erratics'):
        for idx in rng.choice(ids,size=620,replace=False):
            x,y,z=map(float,A[idx].mean(0))
            d=u(.77,3.47)
            _crag(r,x,y-.12*d,z,d,d*u(.48,.96),d*u(.41,1.84))
        for x,z,R in BOULDERS:
            _crag(r,x,LEVEL-.09,z,.85*R,.75*R,R*u(.55,1.07),True)
            for j in range(5):
                a=j*tau/5
                _crag(r,x+.64*R*cos(a),LEVEL-.04,z+.54*R*sin(a),R*.25,R*.31,R*u(.13,.48))

def _step(p,t,r,h):
    x,y,z=p
    return (x+cos(t)*r,y+h,z+sin(t)*r)

def _snag(r,x,z,h):
    u=r.uniform
    col=r.choice(['#594334','#4c4036','#6d6154','#584b43'])
    def fork(points,rad,n=4):
        tube(points,[rad*(1.-.88*i/(len(points)-1)) for i in range(len(points))],tint(col,u(.84,1.08)),n)
    p=(x,LEVEL-.18,z)
    t=u(0,tau)
    for j in range(7):
        a=t+j*.899
        fork([_step(p,a,0,.44),_step(p,a,.53,.28),_step(p,a,u(.78,1.6),.11)],h*.021)
    body=[p]
    for j in range(7):
        body.append(_step(body[-1],t+sin(j*2)*1.16,(.009+.0086*j)*h,h*u(.088,.146)))
    fork(body,h*.051,8)
    for i in range(11):
        a=t+2.39996*i;start=body[max(2+i%4,3)]
        b=[start]
        for j in range(4):
            b.append(_step(b[-1],a+u(-.68,.71),h*u(.052,.115),h*u(.037,.093)*(.16 if j==1 else 1)))
        fork(b,h*u(.009,.023),5)
        for k in range(3):
            a+=1.82
            tip=[b[1+k]]
            for j in range(3):
                tip.append(_step(tip[-1],a+u(-.8,.82),h*u(.037,.058),h*u(-.016,.067)))
            fork(tip,h*.006,3)
            beam(tip[-2],_step(tip[-2],a+1,.037*h,.036*h),.0031*h,col,3,h*.0007)

def _grove():
    r=random.Random(3253)
    branches=[]
    with group('Leaf_Meadow'):
        for kind,x,z,h in TREES:
            if kind=='ash':
                at=len(branches)
                _broadleaf(r,x,LEVEL-.14,z,h,r.choice(GROVE),branches,True)
                # Start the wind bend above head height. Both trunk segments
                # need to share the same knee after moving it.
                a,k,r0,r1,bark=branches[at]
                _,b,_,r2,_=branches[at+1]
                k=(x+.16*(k[0]-x),k[1],z+.16*(k[2]-z))
                branches[at]=(a,k,r0,r1,bark)
                branches[at+1]=(k,b,r1,r2,bark)
            if kind=='pine':
                _fir(r,x,LEVEL-.07,z,h,r.choice(PINE),True)
                branches.append(((x,LEVEL-.11,z),(x,LEVEL+h*.42,z),h*.035,h*.014,'#4d372b'))
    with group('Wood_Rowans'):
        for a,b,R,T,c in branches:beam(a,b,R,c,6,T)
        for kind,x,z,h in TREES:
            if kind=='snag':_snag(r,x,z,h)
            elif kind=='ash':
                for j in range(6):
                    t=j*1.047
                    root=(x,LEVEL+.037*h,z)
                    tube([root,_step(root,t,.038*h,-.026*h),_step(root,t+.18,.1*h,-.05*h)],[.016*h,.01*h,.003*h],'#483a2b',5)

def _clear(x,z,pad=.22):
    court=(abs(x)<21+pad)&(z>=-20-pad)&(z<=41+pad)
    path=(abs(x)<5.5+pad)&(z>=39-pad)&(z<=108+pad)
    gate=(abs(x)<21+pad)&(z>=95-pad)&(z<=106+pad)
    return ~(court|path|gate)

def _grass(A,slope):
    # Draw in irregular runs, with richer detail at the edges of the walk.
    # Every tuft outside the level enclosure samples the actual terrain mesh.
    rng=np.random.default_rng(44091)
    u=rng.uniform
    x,y,z=A.mean(1).T
    verge=np.maximum(abs(x)-44,abs(z-38)-70)
    at=np.flatnonzero((verge<17)&(slope>.71)&_clear(x,z,-.4))
    patches=.5+.47*_fb(x,z,7.3,88)+.27*_fb(x,z,2.6,93)
    line=np.maximum(0.,abs(x)-5.5)
    road=np.exp(-line*.28)*_ease((z-38)/6)*_ease((98-z)/5)
    weight=(.22+np.maximum(0.,patches)**1.52)*(1.+5.9*road)*(1.-.82*_ease(verge/16))
    pts=rng.choice(at,21800,p=weight[at]/weight[at].sum())
    point=np.einsum('ij,ijk->ik',rng.dirichlet((1,1,1),len(pts)),A[pts])
    x,y,z=point.T
    keep=_clear(x,z,.12)
    x,y,z=point[keep].T
    n=len(x)
    grain=_fb(x,z,4.6,823)
    warmth=_fb(x,z,10.3,75)+.42*grain
    gust=_fb(x,z,3.19,915)
    r=u(.064,.19,n)
    height=u(.142,.56,n)*(.92+.35*grain+.14*gust)
    angle=u(0,tau,n)
    color=_mix(np.array([69,108,61]),np.array([156,172,79]),np.clip(.59+.52*warmth,0.,1.)[:,None])
    tufts=np.stack((x,y-.05,z),1)
    wind=(.98+.7*gust)*height
    heads=[];colors=[]
    curved=np.flatnonzero((abs(x)<22.)&(z>40.)&(z<95.))
    for k in range(6):
        a=angle+k*2.39996+u(-.35,.35,n)
        radius=r*u(.19,1,n)
        ca=np.cos(a);sa=np.sin(a)
        root=tufts+np.stack([ca*radius,np.zeros_like(a),sa*radius],1)
        width=u(.011,.046,n)
        w=np.stack((sa*width,np.zeros_like(width),-ca*width),1)
        h=height*u(.61,1.27,n)
        length=h*u(.086,.46,n)
        tip=root+np.stack((ca*length+.26*wind,h,sa*length+.1*gust*wind),1)
        col=color*u(.69,1.23,(n,1))
        dry=(rng.random(n)<(.049+.048*warmth))
        col[dry]=[172,168,95]*u(.77,1.14,(dry.sum(),1))
        f=np.stack((root+w,root-w,tip),1)
        # Bent blades with a darker base and a narrow, translucent tip.
        if k in (0,2,4):
            mid=(root+tip)*.5
            mid[:,0]-=.087*wind
            mid[:,1]+=.138*h
            left=mid+.6*w;right=mid-.6*w
            f[curved,2]=left[curved]
            heads.extend([np.stack((root-w,right,left),1)[curved],np.stack((left,right,tip),1)[curved]])
            colors.extend([col[curved]*.87,col[curved]*1.21])
            col[curved]*=.71
        heads.append(f);colors.append(col)
    a=np.concatenate(heads).astype('f')
    c=np.rint(np.clip(np.concatenate(colors),0,255)).astype('u1')
    keep=_clear(a[:,:,0],a[:,:,2],.01).all(axis=1)
    groups['Grass_Bentgrass']=a[keep],c[keep]

def _flowers():
    rng=np.random.default_rng(1903)
    r=random.Random(271)
    u=r.uniform
    x=rng.uniform(-43,43,1100)
    z=rng.uniform(-31,107,len(x))
    gate=_clear(x,z,.29)
    near=np.where((z>41)&(z<95),np.exp(-.083*abs(x)),0)
    w=(.21+near*4.5)*gate
    chosen=rng.choice(len(x),245,replace=False,p=w/w.sum())
    palette=['#e2def5','#f4f2de','#d6e0f4','#e4c06c','#e5bd56','#dde6f8','#968cc9','#a4b2ed','#cf865b']
    with group('Petal_Farfields'):
        for idx in chosen:
            color=r.choice(palette)
            h=u(.28,.53)
            # The colour persists across a patch as a species would.
            for j in range(r.randint(4,11)):
                X=x[idx]+r.gauss(0,.76)
                Z=z[idx]+r.gauss(0,.5)
                if abs(X)>43.9 or abs(Z-38)>69.9 or not _clear(X,Z,.23):continue
                t=u(0,tau)
                b=(X,LEVEL-.017,Z)
                H=h*u(.74,1.21)
                top=_step(b,t,.064,H)
                stem=r.choice(['#94a347','#638132','#4c7136'])
                tri(_step(b,t,.016,0),_step(b,t,-.009,0),top,stem)
                for k in (-1,1):
                    p=_step(b,t,.03,H*.37)
                    tri(p,_step(p,t+1.3,.028,.047),_step(p,t,k*.103,.135),stem)
                radius=u(.038,.073)
                for j in range(5):
                    angle=t+j*tau/5
                    l=_step(top,angle-.43,radius,u(.002,.022))
                    m=_step(top,angle,radius*1.18,u(.008,.036))
                    q=_step(top,angle+.43,radius,u(.002,.027))
                    boxcolor=tint(color,u(.82,1.14))
                    tri(top,l,m,boxcolor)
                    tri(top,m,q,boxcolor)
                tri(_step(top,t,.018,.011),_step(top,t+2,.018,.013),_step(top,t+4,.018,.011),'#e1a842')

def build():
    A,s,d=_terrain()
    _woods(A,s,d)
    _grove()
    _grass(A,s)
    _flowers()
