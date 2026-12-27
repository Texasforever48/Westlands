"""Anduin and Rohan plates. Local coordinates are metres, +Y up."""
from geo import *
from valley_land import _crag, _fir, _broadleaf
from hinterland import _fb, _ease
from collections import defaultdict
import geo

rand=random.Random()
U,choice=rand.uniform,rand.choice
batches=defaultdict(list)
def add(mat,obj,*args):
    batches[mat].append((geo.T,geo.hscale,obj,args))
def bake():
    default=geo.T,geo.hscale
    try:
        for mat,seq in batches.items():
            with group(mat+'_Marches'):
                for T,h,op,args in seq:
                    geo.T,geo.hscale=T,h
                    op(*args)
    finally:
        geo.T,geo.hscale=default
        batches.clear()

def build(i):
    rand.seed(11703+i*47)
    batches.clear()
    landscape(i)
    if i==17:shot=lorien()
    elif i==18:shot=fangorn()
    elif i==19:shot=edoras()
    elif i==20:shot=deep()
    else:raise ValueError(i)
    bake()
    return shot

def river(z):
    return .4+2.3*np.sin(z*.254)+np.sin(z*.043)-.8*np.cos(.47*z)

def height(x,z,i):
    a=np.abs(x)
    d=np.hypot(x,z)
    N=lambda s,k:_fb(x,z,s,k+6*i)
    m,n,o,g,f=N(37,10),N(16,20),N(7,30),N(2.3,50),N(1.3,70)
    # Linear folds sweep away from the camera. Broad low saddles interrupt the distant ranges.
    xr=x+13*m+4*n
    zr=z+12*n+3*o
    ridge=1.-abs(_fb(xr*.78,zr*1.54,39,30+i)+.12*n)
    alpine=_ease((d-94)/133)*(48+78*ridge+18*m+14*n+7*o)
    if i==17:return 1.3+alpine*.6+2.4*n+.92*o+.47*g+.17*f+_ease((d-27)/54)*(6+5*m+5*n)
    if i==18:
        bed=np.abs(x-river(z)+.2*g)-1.4-.67*o
        bank=.95+.23*f+.42*g+.48*o+.14*np.minimum(a,29)
        return -1+_ease((bed+1.1)/2.2)*(1+np.maximum(bank,.55))+_ease((d-18)/39)*(11+4*n+6*m+5*o)+alpine*.53
    if i>=19:
        # Warped, low-frequency summits instead of undersampled crags on the skyline.
        crest=np.zeros_like(x)
        for X,Z,H,W,D in [(-209,-172,95,114,88),(-152,-246,116,102,93),(-107,-267,82,103,83),(-48,-212,76,91,97),(109,-271,120,109,106),(187,-188,105,136,97),(266,16,86,113,110),(123,250,105,126,85),(-73,257,118,136,127),(-226,174,89,116,82),(-248,55,81,92,84)]:
            dist=np.hypot((xr-X)/W,(zr-Z)/D)
            crest=np.maximum(crest,H*np.maximum(0,1-.77*dist)**1.2)
        alpine=crest*(.978+.046*n+.032*o)+_ease((d-130)/118)*(26+13*m+5*n)
    if i==19:
        field=1.5+_ease((d-44)/51)*(2.87*m+1.81*n+1.22*o)+.24*g
        score=np.hypot((x+.07*z+1.88*o)/51,(z+6+1.9*o)/73)
        summit=28.7-1.4*n+.31*g+.13*f
        hill=28.6*(1-_ease((score-.28)/.91))+.9*o+.38*g+.21*f
        # A level alluvial bench is wide enough for the hall, forecourt and stairhead.
        return field+hill+alpine*.83+_ease((.42-score)/.18)*(summit-hill)
    # A steep-sided ravine bent around a stone shoulder on the left.
    side=abs(x+.12*z+2.23*o+1.18*g)-41-.17*z
    behind=-z-46+6*n+2*o
    foot=np.maximum(side,behind)
    h=2.47+.63*o+.46*g+.21*f+.044*np.maximum(0.,6-z)
    shoulder=12.7*_ease((25-np.hypot(x+19,(z+15)*.92)+o*1.3)/12)
    mass=_ease(foot/29)**.59
    return h+shoulder+mass*(51+22*m+16*n+6*o+1.7*g)+alpine*.56

def landscape(i):
    gen=np.random.default_rng(i*733)
    close=[35,18,70,49][i-17]
    axis=np.r_[np.linspace(0,close,65),close+np.cumsum(np.minimum(25,(close/64)*1.104**np.arange(53)))]
    if i>=19:
        # Split the long facets grazing the silhouette of the range.
        axis=np.sort(np.r_[axis, (axis[82:-1]+axis[83:])*.5])
    axis=np.r_[-axis[:0:-1],axis]
    x,z=np.meshgrid(axis,axis)
    v=np.r_[1,np.diff(axis)]
    x+=gen.uniform(-.20,.2,x.shape)*v
    z+=gen.uniform(-.20,.2,z.shape)*v[:,None]
    land=height(x,z,i)
    tall=_ease((np.hypot(x,z)-(89 if i>=19 else 113))/(87 if i>=19 else 124))
    for _ in range(3):
        a=np.pad(land,1,'edge')
        land+=(a[2:,1:-1]+a[1:-1,2:]+a[:-2,1:-1]+a[1:-1,:-2]-4*land)*.176*tall
    G=np.stack((x,land,z),-1).astype('f')
    A,B,C,D=G[:-1,:-1],G[1:,:-1],G[1:,1:],G[:-1,1:]
    T=np.concatenate([np.stack((A,B,C),2),np.stack((A,C,D),2)]).reshape(-1,3,3)
    x,y,z=T.mean(1).T
    normals=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0])
    slope=normals[:,1]/np.linalg.norm(normals,axis=1)
    w=_fb(x,z,16,441)*.82+.52*_fb(x,z,5,442)+.3*_fb(x,z,1.2,443)
    color=np.array([[101,120,61],[67,95,58],[132,147,68],[87,108,76]])[i-17].astype(float)
    veg=_ease((slope-.43)*1.9)*_ease((71-y)/24)
    rock=np.array([113,119,122]) if i==20 else np.array([120,121,118])
    tint0=(rock+(color-rock)*veg[:,None])*(.87+.21*w+gen.uniform(-.06,.052,len(x)))[:,None]
    white=(y+w*9>101-(i==19)*12)&(slope>.39)
    tint0[white]=np.array([205,225,238])*(.99+w[white]*.09)[:,None]
    for mat,mask in [('Snow',white),('Grass',(~white)&(veg>.82)),('Rock',(~white)&(veg<=.82))]:
        if np.any(mask):groups[mat+'_Land']=T[mask],np.clip(tint0[mask],0,255).astype('u1')
    global surface
    # Barycentric mesh lookup places grass and trunks accurately on their own triangle.
    side=len(axis)-1
    def surface(x,z):
        ix=int(np.clip(np.searchsorted(axis,x)-1,0,side-1))
        iz=int(np.clip(np.searchsorted(axis,z)-1,0,side-1))
        for u,v in ((0,0),(-1,0),(1,0),(0,-1),(0,1),(1,1),(-1,-1),(-1,1),(1,-1)):
            a=ix+u;b=iz+v
            if not (0<=a<side and 0<=b<side):continue
            for it in (0,1):
                X=T[a+b*side+it*side*side]
                p=X[0];m=X[1]-p;n=X[2]-p
                det=m[0]*n[2]-m[2]*n[0]
                s=((x-p[0])*n[2]-(z-p[2])*n[0])/det
                t=((z-p[2])*m[0]-(x-p[0])*m[2])/det
                if min(s,t,1-s-t)>=-.0001:return float(p[1]+s*m[1]+t*n[1])
        return float(G[iz,ix,1])
    if i>=19:
        for idx in gen.choice(len(T),6550,replace=False):
            X,Y,Z=T[idx].mean(axis=0)
            if 72<hypot(X,Z)<249 and slope[idx]>.55 and Y<74 and (i!=19 or idx%5==0):
                add('Leaf',_fir,rand,float(X),float(Y)-.42,float(Z),U(4,11),choice(['#354e42','#344838','#3c6246','#436246']),False)
    else:
        for idx in gen.choice(len(T),2300,replace=False):
            X,Y,Z=T[idx].mean(axis=0)
            if 54<hypot(X,Z)<207 and slope[idx]>.56 and Y<77:
                h=U(14,37)
                add('Leaf',_fir,rand,float(X),float(Y)-.8,float(Z),h,choice(['#64753c','#8c813a','#894627'] if i==17 else ['#164139','#365239','#38432c','#385835']),False)

SILVER='#adb5a6'
BROWN='#685540'
GOLDS=['#f3ba43','#d99232','#daa529','#e6b744','#d18126','#e7b72a','#b6a62f']
GREENS=['#385127','#305028','#677635','#4f6d33','#2b5126','#38553b']
def crown(x,y,z,r,autumn,amount=8):
    shade=choice(GOLDS if autumn else GREENS)
    for k in range(amount):
        a=k*2.399
        b=U(.34,.88)*r
        X=x+b*cos(a);Z=z+b*sin(a);Y=y+U(-.38,.38)*r
        C=tint(shade,U(.79,1.21))
        tip=(X,Y+.43*r,Z)
        bottom=(X-.14*r,Y-.35*r,Z)
        pts=[(X+r*u*U(.38,.81),Y+r*U(-.22,.22),Z+r*v*U(.42,.77)) for u,v in circle(7)]
        for q in range(7):
            add('Leaf',tri,pts[q-1],tip,pts[q],tint(C,U(.84,1.17)))
            add('Leaf',tri,pts[q-1],bottom,pts[q],tint(C,U(.62,.97)))

def mallorn(x,z,H,w,gold=False,detail=True):
    y=surface(x,z)
    tone=choice(['#a1a8a0','#aaa89f','#969e8e']) if gold else choice(['#634e38','#655634','#52422f','#615039'])
    a=U(0,tau);twist=U(1.2,2.4)
    def spine(t):
        q=t*w*(.58 if gold else 1.34)
        return (x+q*cos(a+t*twist*2),y+t*H,z+q*sin(a+t*twist*2))
    pts=[spine(i*.1) for i in range(11)]
    add('Bark',tube,[(x,y-2,z)]+pts,[1.66*w]+[w*r for r in (1.37,1.12,.97,.92,.85,.79,.67,.54,.44,.28,.035)],tone,13 if detail else 6)
    if detail:
        for k in range(13):
            t=k*tau/13+U(-.12,.12)
            s=U(1.89,3.42)*w;X=x+s*cos(t);Z=z+s*sin(t)
            p=spine(U(.21,.34))
            M=x+.72*s*cos(t+.071)
            N=z+.72*s*sin(t+.071)
            ps=[(X,surface(X,Z)-.33,Z),(M,surface(M,N)+.013*w,N),(x+1.27*w*cos(t),y+.36*w,z+1.28*w*sin(t))]
            for i in range(1,9):
                h=.052*i
                u=t+h*1.64
                v=spine(h)
                ps.append((v[0]+cos(u)*w*(1.1-.69*h),v[1],v[2]+sin(u)*w*(1.1-.69*h)))
            add('Bark',tube,ps,[w*r for r in (.053,.186,.276,.309,.249,.205,.138,.117,.081,.061,.013)],tint(tone,U(.83,1.22)),6)
    n=10 if detail else 5
    for i in range(n):
        u=i/n
        v=(.57 if gold else .26)+(.39 if gold else .61)*u
        b=spine(v);ang=a+2.4*i
        span=U(3.06,4.55)*w*(1-.43*u)
        rise=min((1.15-v)*H,U(1.22,3.93)*w)
        def limb(k,g,l):return b[0]+span*k*cos(ang+g),b[1]+rise*l,b[2]+span*k*sin(ang+g)
        limbpts=[b,limb(.41,.14,.21),limb(.62,-.13,.68),limb(.84,.07,.83),limb(1,.05,1)]
        add('Bark',tube,limbpts,[w*k for k in (.3,.26,.18,.11,.03)],tone,7 if detail else 4)
        if detail:
            for j in range(2):
                side=1 if j else -1
                p=limb(1.16,.41*side,1.37);q=limb(.88,.24*side,.84)
                add('Bark',tube,[limbpts[2],q,p],[.145*w,.078*w,.021*w],tone,5)
                if i%2==0 and not gold:beard(q,w)
                if i>2 or gold:crown(*p,w*U(.52,1.13),gold,4)
        crown(*limbpts[-1],w*U(.88,1.88),gold,8 if detail else 3)

def beard(point,s):
    x,y,z=point
    for k in range(12):
        a=U(0,tau);X=x+cos(a)*.18*s;Z=z+sin(a)*.18*s
        dy=U(.3,1.92)*s
        add('Garden',tube,[(X,y+.16*s,Z),(X-.05*s,y-.4*dy,Z+.09*s),(X+.04*s,y-.91*dy,Z),(X+.02*s,y-dy,Z+.01*s)],[.049*s,.037*s,.017*s,.003*s],choice(['#455c39','#708042','#51633b']),3)

def woodlands(autumn):
    occupied=[]
    for k in range(345):
        ang=k*2.4
        r=U(15 if not autumn else 29,73)
        x=r*cos(ang);z=r*sin(ang)
        if abs(x)<6 and abs(z)<38:continue
        if abs(x)<7 and z>0:continue
        if any(hypot(x-X,z-Z)<7.4 for X,Z in occupied):continue
        occupied.append((x,z))
        w=U(.72,2.26)
        mallorn(x,z,w*U(12,16)+8,w,autumn,False)

def lamp(x,y,z,h=1):
    add('Gold',beam,(x,y,z),(x,y+h,z),.044,'#c9ad76',6,.024)
    add('Gold',cyl,x,y+h-.072,z,.105,.225,.11,'#c3a357',8)
    add('Light',ell,x,y+h+.19,z,.131,.236,.131,'#ffedbd',7,4)
    add('Gold',cyl,x,y+h+.33,z,.184,.028,.25,'#e7cd9f',8)

def talan(x,y,z,r,scale,house):
    light='#e0d6b8';gold='#c5a765';dark='#816a4c';count=32 if r>5 else 24
    with transform(x,y,z,0,1):
        def pos(a,d,h):return(cos(a)*d,h,sin(a)*d)
        add('Wood',cyl,0,-.32,0,r-.16,r,.32,dark,count*2)
        for dh,w in [(-.34,.067),(-.08,.092),(.83,.044),(1.08,.067)]:
            add('Gold',tube,[pos(k*tau/(2*count),r,dh) for k in range(count*2+1)],w,gold,5)
        for k in range(count):
            a=k*tau/count;b=a+tau/count
            A=pos(a,r,0)
            add('Wood',tri,(0,.01,0),A,pos(b,r,0),tint('#afa387',U(.87,1.13)))
            add('Wood',beam,A,pos(a,r,1.1),.065,light,6,.045)
            if k%4==0:lamp(*A,1.31)
            if k%2==0:
                edge=pos(a,r,-.26)
                add('Wood',tube,bez(pos(a,r*.19,-r*.89),pos(a,r*.58,-r*.89),pos(a,r*.29,-.74),edge,7),[.26,.25,.215,.16,.15,.13,.12,.09],light,6)
            add('Gold',tube,[pos(a,r,.21),pos(a+.22*(b-a),r,.58),pos((a+b)*.5,r,.81),pos(b-.22*(b-a),r,.58),pos(b,r,.21)],.031,gold,4)
        if not house:return
        with transform(scale*.52,0,.58*scale,0,scale):
            for k in range(12):
                a=k*tau/12;b=a+tau/12
                add('Wood',cyl,*pos(a,3.93,0),.114,.098,3.5,light,8)
                add('Gold',cyl,*pos(a,3.93,0),.19,.108,.71,gold,8)
                for ang,limit in [(a,.5*(a+b)),(b,.5*(a+b))]:
                    add('Wood',tube,bez(pos(ang,3.93,1.5),pos(ang,3.93,2.76),pos(ang*.31+limit*.69,3.93,3.07),pos(limit,3.93,3.39),6),.085,light,5)
                if k%2==0:lamp(*pos(a,3.38,0),1.79)
                add('Glass',quad,pos(a,2.6,.64),pos(b,2.6,.64),pos(b,2.6,2.95),pos(a,2.6,2.95),'#e1bc78')
                add('Wood',beam,pos(a,2.63,.57),pos(a,2.63,3.12),.13,dark,6)
                for j in range(5):
                    t=a+j*(b-a)/5;u=t+(b-a)/5
                    def q(v,l):
                        return pos(v,4.87*(1-l)**1.34+.04,3.22+3.61*l**1.51+.33*cos(12*v)*(1-l))
                    for h in range(8):
                        add('Roof',quad,q(t,h/8),q(u,h/8),q(u,(h+1)/8),q(t,(h+1)/8),tint('#488274',U(.88,1.12)))
                    add('Gold',beam,q(t,0),q(u,0),.051,gold,4)
                add('Gold',tube,[q(a,l/8) for l in range(9)],.063,gold,5)
                add('Gold',beam,q(a,0),pos(a,5.17,4),.071,gold,5,.012)
            add('Gold',cyl,0,6.67,0,.25,.02,1.84,gold,8)

def span(A,B):
    x,y,z,r=A[:4];X,Y,Z,R=B[:4]
    d=hypot(x-X,z-Z);L=d-r-R
    width=.96
    n=int(L/.29)
    if n<3:return
    with transform(x,y,z,degrees(atan2(X-x,Z-z))):
        def pt(a,f,h):
            u=2*f-1
            return (a,(Y-y)*f-(1-u*u)*L*.074+h,r+L*f)
        for j in range(n):
            u=j/n;v=(j+1)/n
            add('Wood',quad,pt(-width,u,0),pt(width,u,0),pt(width,v,0),pt(-width,v,0),tint('#8a714d',U(.85,1.11)))
        for sign in [-1,1]:
            a=width*sign
            for h,rad in [(-.015,.11),(.52,.029),(1,.052)]:
                add('Wood',tube,[pt(a,t/n,h) for t in range(n+1)],rad,'#bbad8b',6)
            for j in range(0,n+1,3):
                add('Wood',beam,pt(a,j/n,-.1),pt(a,j/n,1.1),.044,'#e2d8bd',5)
                if j%12==0:lamp(*pt(a,j/n,1.03),.12)

def lorien():
    woodlands(True)
    platforms=[(-4,20,-9,8.2,1.31,True),(14,17,-1,5.7,.82,True),(-17,13,10,6.1,.84,True),
               (-26,26,-23,6.8,1.08,True),(14,30,-29,6.9,1.1,True),
               (2,17,28,7.4,1,False),(29,24,16,6,.88,True),(-8,19,-43,7.6,1.1,True)]
    for j,(x,y,z,r,s,b) in enumerate(platforms):
        mallorn(x,z,y+U(19,29),r*.316,True,True)
        talan(x,y,z,r,s,b)
    for i,j in [(5,0),(2,0),(0,1),(0,3),(1,4),(0,4),(3,7),(6,1),(7,4)]:span(platforms[i],platforms[j])
    for j in range(38):
        a=U(0,tau);d=U(13,48)
        x=cos(a)*d;z=sin(a)*d
        if abs(x)<12 and abs(z)<34:continue
        if any(hypot(x-X,z-Z)<8 for X,_,Z,*_ in platforms):continue
        mallorn(x,z,U(15,26),U(.7,1.28),True,False)
    for x,y,z,r,s,b in platforms[:5]:
        for j in range(260):
            a=j*.087
            q=2.71+.106*sin(j*.16)
            with transform(x+q*cos(a),y-.064*j,z+q*sin(a),-degrees(a)):
                add('Wood',box,0,0,0,1.67,.095,.29,'#937451')
                if j%5==0:add('Wood',beam,(.79,0,0),(.79,.93,0),.034,'#dac8a2',4)
                add('Gold',beam,(.79,.93,0),(.79,.866,.342),.035,'#bba364',5)
    for j in range(65):
        x=U(-25,25);z=U(-26,31)
        if abs(x)<7 and z>14:continue
        y=surface(x,z)
        h=U(7.1,14.45)
        add("Bark",beam,(x,y-.32,z),(x,y+h,z),.22,'#928779',5,.073)
        crown(x,y+h,z,U(1.13,3.45),True,7)
    for j in range(76):
        x,y,z,r,s,b=choice(platforms[:5])
        t=U(0,tau)
        X=x+cos(t)*r*.98;Z=z+sin(t)*r*.98
        L=U(1,3.83)
        for k in range(22):
            Y=y-k*L/22
            q=X+.155*sin(.26*k);p=Z+.123*cos(.37*k)
            add("Garden",tri,(q,Y,p),(q+U(-.26,.24),Y-.25,p+U(-.26,.26)),(q+.081,Y-.27,p+.062),choice(GOLDS))
    return ((3.78,20.4,22.74),(-.82,20.9,-7.2),58,1,(-2.4,.6,-2),False)

def fangorn():
    woodlands(False)
    for x,z,H,w in [(-4.96,4.41,22,1.87),(8.88,5.16,24,2.09),(-7.74,-6.87,26,1.93),(4.25,-4.31,23,1.48),(-.4,-16.2,25,1.68),(-11.87,9.91,19,1.23),(8.61,17.82,29,2.12),(-5.93,19.79,22,1.58),(-15.17,-4,28,1.85),(14,-1.44,24,1.51),(9.6,-13,27,1.8)]:
        mallorn(x,z,H,w,False,True)
    for j in range(206):
        z=U(-29,26)
        x=float(river(z))+choice([-1,1])*U(.81,3.83)
        y=surface(x,z)
        r=U(.16,1.16)
        if y<-.26:r*=1.4
        add('Rock',_crag,rand,x,y-.14,z,r,r*U(.71,1.32),r*U(.49,1.12),j%5==0)
    for j in range(2000):
        x=U(-14,14);z=U(-10,19)
        y=surface(x,z)
        if y<0:continue
        hue=choice(['#738633','#607335','#536d3e','#6d8a49'])
        for i in range(6):
            X=x+U(-.16,.16);Z=z+U(-.16,.16);h=U(.18,.57)
            add('Grass',tri,(X-.044,y-.059,Z),(X+.043,y-.059,Z+.059),(X+U(-.23,.24),y+h,Z+U(-.18,.18)),tint(hue,U(.73,1.36)))
    # A downed trunk, bearded with lichens, has bridged the small stream.
    add('Bark',tube,[(-6.14,1.51,-1.72),(-4,1.22,-.96),(-.15,1.59,.71),(3.63,1.25,1.57),(6.42,2.41,2.65)],[.57,.51,.42,.29,.15],'#433c2e',11)
    for j in range(30):
        t=U(0,1)
        x=-4+4*t;z=-.96+1.67*t
        y=1.62+.26*t
        add('Garden',ell,x,y,z,.35,.147,.39,choice(['#637426','#636e34','#495930']),6,3)
        if j%4==0:beard((x,y,z+.27),.57)
    for q in [(2.4,7.94,5.6),(-2.19,7.28,4.6)]:
        x,y,z=q
        sign=1 if x>0 else -1
        path=bez((x+sign*6,5.5,z-.57),(x+sign*1.41,y+1.21,z+1.3),(x-sign*1.6,y-1.5,z+.66),(x-sign*3.21,y+.12,z),11)
        add('Bark',tube,path,[.59-j*.048 for j in range(12)],'#554536',8)
        for i in range(2,10):
            beard(path[i],.91)
            crown(*path[i],.74,False,5)
    return ((2.18,3.78,9.47),(.47,2.82,-1.21),68,2,(-.84,.09,-1.37),True)

def bunting(x,y,z,h,length,width,ang=90,vertical=False):
    color='#20543f'
    with transform(x,y,z,ang):
        add('Wood',cyl,0,0,0,.089,.052,h+.3,'#765038',7)
        add('Gold',cyl,0,h+.3,0,.106,0,.45,'#c7a34c',7)
        def flag(u,v):
            if vertical:
                return (u*length,h-v*width-.23*sin(u*pi),.12*sin(u*14+v*2)+.13*v)
            return (u*length,h-v*width-.19*sin(u*pi)+.14*u*sin(2*pi*u)-.65*u**3*(1-abs(v-.5)*2),.24*sin(u*12+v*3)+.32*u)
        if vertical:add('Wood',beam,(0,h,0),(length+.12,h,0),.062,'#7b5939')
        for k in range(24):
            for j in range(8):
                u,v=k/24,j/8
                add('Cloth',quad,flag(u,v),flag(u+1/24,v),flag(u+1/24,v+1/8),flag(u,v+1/8),color)
        for v in [.035,.965]:
            add('Gold',tube,[flag(j/24,v) for j in range(25)],.026,'#dcc88c',4)
        for side in [-1,1]:
            path=[flag(.45+side*.17*sin(pi*t/10),.19+.62*t/10) for t in range(11)]
            add('Cloth',tube,path,.051,'#fcf0b7',4)

def horse(x,y,z,sign,size):
    # Carved beam end. Split ears, a stepped mane, tapered muzzle.
    with transform(x,y,z,0,size):
        def P(u,v,d=0):return(u*sign,v,d)
        col='#cf9d50'
        add('Wood',tube,[P(-.23,-.23),P(.14,.16),P(.43,.78),P(.84,1.33),P(1.23,1.48),P(1.57,1.28),P(1.97,.82)],[.19,.22,.26,.34,.33,.244,.164],col,8)
        for side in (-1,1):
            add('Gold',beam,P(1.14,1.64,.15*side),P(.93,2.03,.19*side),.125,col,6,.025)
            add('Gold',tube,[P(.27,.21,.247*side),P(.52,.92,.283*side),P(.94,1.27,.337*side),P(1.39,1.36,.275*side),P(1.89,.83,.201*side)],.039,col,5)
            add('Wood',ell,*P(1.38,1.48,.299*side),.081,.069,.069,'#35291a',6,4)
        for i in range(6):
            add('Gold',beam,P(.12*i,.55+.19*i),P(-.49+i*.138,.72+.20*i),.15,col,6,.052)

def pitched(w,d,y,rise,col,rich=False):
    wood='#70412c';gilt='#b99045';dark='#543a27'
    n=48 if rich else 12
    def point(s,u,v):
        return (s*w*u,y+rise*(1-u)-.55*sin(pi*u)+(v**6)*.27,v*d)
    for side in [-1,1]:
        for l in range(n):
            a=-1+2*l/n;b=-1+2*(l+1)/n
            for j in range(5):
                t=j/5;q=(j+1)/5
                add('Roof',quad,point(side,t,a),point(side,t,b),point(side,q,b),point(side,q,a),tint(col,U(.87,1.12)))
            if rich:
                add('Wood',tube,[point(side,t/10,a) for t in range(11)],.034,tint(col,U(.82,1.12)),3)
                for k in range(5):
                    P=point(side,1,U(a,b));v=U(.085,.25)
                    add('Wood',beam,P,(P[0]+side*v,P[1]-v*.48,P[2]),.039,tint(col,U(.67,1.17)),3)
        for u in (1,.967) if rich else (1,):
            add('Wood',tube,[point(side,u,j/12) for j in range(-12,13)],.19 if rich else .13,dark,6)
        for v in (-1,1):
            path=[point(side,t/10,v) for t in range(11)]
            add('Wood',tube,path,.239 if rich else .136,wood,7)
            if rich:
                add('Gold',tube,[(x,y,z+v*.21) for x,y,z in path],.065,gilt,6)
                horse(*path[0],side,1.16)
            else:add('Wood',beam,path[0],(-side*.77,y+rise+.98,v*d),.13,wood,6,.091)
    add('Wood',beam,(0,y+rise,-d),(0,y+rise,d),.21,dark,7)

def hall(x,y,z,ang,w,d,h,rich=False):
    stone='#85847c'
    col=choice(['#947146','#806342','#998254','#9e8259','#816449','#8f7855']) if not rich else '#dfa835'
    wood='#795032';shadow='#473227'
    with transform(x,y,z,ang):
        add('Stone',box,0,-3.08,0,w*2+.74,6.12,d*2+.68,stone)
        add('Stone',box,0,-.26,0,w*2+.93,.5,d*2+.9,'#a2977c')
        add('Wood',box,0,h*.5,0,w*2,h,d*2,'#896147' if not rich else '#955b37')
        for s in [-1,1]:
            add('Wood',tri,(-w,h,d*s),(w,h,d*s),(0,h+.89*w,d*s),wood)
            for y0 in (.18,h-.26):
                add('Wood',box,0,y0,0,w*2+.27,.25,d*2+.26,shadow)
            count=10 if rich else 5
            for t in range(count+1):
                a=-d+(d*2)*t/count
                add('Wood',box,w*s,h*.5,a,.23,h,.23,shadow)
                if t<count:
                    X=w*s
                    add('Glass',box,X,h*.63,a+d/count,.13,h*.31,d/count*1.15,'#b2854c')
                    if rich:
                        for k in [-1,1]:
                            add('Wood',beam,(X+s*.072,h*.47,a+d/count*(1+k*.55)),(X+s*.072,h*.78,a+d/count*(1-k*.55)),.079,shadow,5)
            for k in range(count+1):
                X=w*(2*k/count-1)
                height=h+(w-abs(X))*.89
                add('Wood',box,X,height*.5,s*d,.172,height,.22,shadow)
            add('Wood',box,0,h*.41,s*(d+.12),w*.55,h*.82,.15,'#443128')
            for i in [-1,1]:
                add('Wood',cyl,i*w*.31,0,s*(d+.26),.209,.16,h*.96,'#68462a',8)
        pitched(w+1.03,d+.9,h-.13,.91*(w+1.03),col,rich)
        if not rich:
            for side in (-1,1):
                for m in (-1,1):
                    with transform(w*m*.67,h*.59,d*side,0 if side==1 else 180):
                        add('Glass',box,0,0,.091,.86,1.17,.06,'#dbb978')
                        for i in (-1,0,1):
                            add('Wood',box,.47*i,0,.15,.078,1.32,.154,shadow)
                            add('Wood',box,0,.58*i,.13,1.11,.094,.136,shadow)
                        add('Wood',box,0,.69,.19,1.49,.13,.61,wood)
                        add('Wood',box,0,-.69,.28,1.29,.24,.34,wood)
                        for k in range(10):
                            add('Garden',ell,k*.112-.51,-.43+.085*cos(2*k),.35,.11,.23,.13,tint('#61713c',.95+.12*sin(k)),4,2)
                    add('Wood',beam,(m*w*.11,h+.52*w,d*side+.18),(m*w*.92,h+.06,d*side+.18),.11,'#b68c55',5)
                for j in range(7):
                    add('Wood',box,(j-3)*w*.068,h*.364,side*(d+.22),.064,h*.72,.081,wood)
                # Short entry runs only face the inner yard. Their footings
                # are set below grade on the falling side of the ridge.
                if side==1 and abs(x)<=18 and z<31:
                    for j in range(15):
                        localZ=d+.59+j*.302
                        X,Y,Z=geo.pt((0,-.232*j,localZ))
                        if hypot((X+.048*Z)/31,(Z+4)/50)>.94:break
                        delta=Y-surface(X,Z)
                        if delta<-.16:break
                        rise=max(.31,delta+1.41)
                        add('Stone',box,0,-rise*.5-.232*j,localZ,w*.91,rise,.388,tint('#858787',.94+.063*sin(j)))
                for j in [1,2]:
                    add('Metal',box,0,h*.246*j,side*(d+.32),w*.52,.068,.061,shadow)
            add('Stone',box,w*.49,h+.61,0,.81,w*1.65,.81,'#786e5f')
            return
        add('Wood',box,0,h+w*.64,0,w*.75,w*.67,d*1.62,'#684327')
        pitched(w*.52,d*.89,h+.94*w,w*.39,'#d2a345',True)
        for a in range(-4,5):
            for side in (-1,1):
                add('Glass',box,side*w*.384,h+.816*w,a*d*.171,.19,1.31,1.27,'#cc9d55')
                add('Wood',box,side*w*.394,h+.812*w,a*d*.171,.19,1.42,.077,shadow)
        for side in (-1,1):
            for a in range(-5,6):
                Z=a*d/5
                add('Wood',cyl,side*(w+.75),-.12,Z,.214,.17,h,wood,7)
                for k in (-1,1):
                    add('Wood',beam,(side*(w+.75),h-1.16,Z),(side*(w+.75),h-.15,Z+.94*k),.095,wood,6)
        with transform(0,0,d+1.4):
            pitched(w*.57,2.06,h*.88,w*.416,'#dba237',True)
            add('Stone',box,0,-.36,0,w*1.29,.56,4.41,stone)
            for s in (-1,1):
                for dx in (.28,.49):
                    add('Wood',cyl,w*dx*s,-.18,1.67,.21,.19,h*.97,'#543623',8)
                    for dh in (.1,.43,h*.71,h*.81):
                        add('Gold',cyl,w*dx*s,dh,1.67,.24,.24,.105,'#c89a54',8)
                bunting(w*.48*s,.05,1.91,h*.77,1.27,3.51,0 if s==-1 else 180,True)
            for j in range(18):
                add('Stone',box,0,-.144-j*.24,2.29+j*.43,8.46,.354,.507,tint('#9b9887',U(.83,1.12)))

def edoras():
    hall(-1,32.81,-7,0,8.63,12.72,5.77,True)
    for X,Z,A,W,D in [(-17,-14,34,3.1,4.6),(-19,1,83,3.2,5.7),(-17,14,128,3.2,5.5),(-10,24,159,3.45,4.6),
            (-18,28,54,3.48,4.68),(16,-11,-17,3.4,5.36),(18,3,-36,3.67,5.14),(14,16,-112,3.22,4.51),
            (8,28,41,3.57,4.26),(23,-18,-13,2.8,4.36),(-28,-9,65,3.13,4.58),(-26,16,2,2.69,4.69),
            (-16,-29,104,3.19,4.24),(-3,-31,79,3.44,5.08),(12,-31,110,2.83,4.81),(20,22,-84,2.43,4.62),
            (-10,37,82,2.49,4.21),(8,40,104,2.33,4.89)]:
        hall(X,surface(X,Z)+1.5,Z,A,W,D,U(2.23,3.29))
    for j in range(18):
        x=U(-31,31);z=U(-44,41)
        if abs(x)<21 and -33<z<35:continue
        h=U(2.8,7.1)
        add('Leaf',_fir,rand,x,surface(x,z),z,h,choice(GREENS),True)
    for j in range(146):
        z=16.42+j*.33
        q=-1-.076*(z-16)+1.13*sin(.18*(z-16))
        depth=surface(q,z)
        add('Stone',box,q,depth-.61,z,5.1,1.59,.39,tint('#a59d85',U(.76,1.08)))
    for j in range(2800):
        x=U(-45,57);z=U(-24,78)
        if abs(x)<4 and z>10:continue
        y=surface(x,z)
        for k in range(5):
            u=x+U(-.22,.22);v=z+U(-.22,.22)
            add('Grass',tri,(u-.075,y-.14,v),(u+.075,y-.14,v+.044),(u+U(.04,.49),y+U(.22,.79),v+.05),choice(['#a9ad5d','#b7af58','#627134','#7d843d']))
    for j in range(630):
        t=tau*j/630;x=32*cos(t)-.048*48*sin(t);z=51*sin(t)-4
        if z>38 and abs(x+2)<5:continue
        y=surface(x,z)
        w=.269
        add('Wood',cyl,x,y-.42,z,w,w*.87,3.45+U(-.18,.11),tint('#684e3a',U(.77,1.22)),5)
        add('Wood',cyl,x,y+2.97,z,w*.87,.026,U(.42,.68),'#916647',5)
        if j%54==0:bunting(x,y,z,6.2,2.46,1.16,135)
    for s in (-1,1):
        for z in [12,19,33,48]:
            x=-1+s*(5.13 if z<=19 else 3.54)
            bunting(x,surface(x,z),z,7.9,3.1,1.61,143)
    for j in range(460):
        x=U(-34,35);z=U(-26,54)
        if abs(x)<6 or abs(x)<11 and z<14:continue
        y=surface(x,z)
        if j%4==0:
            add("Rock",_crag,rand,x,y-.37,z,U(.78,1.68),U(.62,1.39),U(.61,1.52))
        elif j%3==0:
            crown(x,y+.43,z,U(.48,1.11),False,5)
    for x,z in [(17,28),(-14,23),(22,14),(-7,29),(-16,18),(17,-3),(21,33),(-7,42),(5,37)]:
        y=surface(x,z);h=U(3.05,6.61)
        add('Bark',beam,(x,y-.28,z),(x,y+h,z),.21,'#685e45',6,.061)
        crown(x,y+h,z,h*.36,False,13)
    return ((33.4,38.81,61.76),(-1.4,34.89,-6.22),47,0,(-3.4,1.26,-1.78),False)

ashlar='#84898a'
capstone='#9ba2a1'
shade='#383e43'
def tower(x,y,z,r,h,n,high=False):
    # A battered shaft with an overhanging lookout held by paired corbels.
    with transform(x,y,z):
        for A,B,R,S,col in [(-6,-2,r*1.36,r*1.29,shade),(-2,h*.24,r*1.29,r*1.01,ashlar),
                           (h*.24,h-.68,r*1.01,r*.948,'#8b9090'),(h-.68,h,r*.95,r*1.13,capstone),
                           (h,h+.84,r*1.13,r*1.13,'#778282')]:
            add('Stone',cyl,0,A,0,R,S,B-A,col,n*2)
        for v,m in [(.24,1.05),(.53,1.013),(.88,1.005),(1,1.16)]:
            add('Stone',cyl,0,h*v,0,r*m,r*m,.21,capstone,n*2)
        for i in range(n):
            with transform(0,0,0,i*360/n):
                add('Stone',box,0,h+1.26,1.04*r,3.28*r/n,.95,r*.182,ashlar)
                add('Stone',box,0,h+1.77,1.04*r,3.46*r/n,.11,r*.196,capstone)
                add('Stone',beam,(0,h-1.7,r*.90),(0,h,r*1.12),.216,ashlar,5,.295)
                for j in range(1+int(high)):
                    Y=h*.74-h*j*.338
                    R=r*(.99+.016*j)
                    add('Wood',box,0,Y,R,.22,1.56,.05,'#191e22')
                    add('Stone',box,0,Y-.89,R,.62,.19,.18,capstone)
                    if high:
                        for s in [-1,1]:
                            add('Stone',beam,(s*.29,Y+.51,R),(0,Y+.99,R),.079,capstone,5)
            if i%3==0:
                with transform(0,0,0,(i+.5)*360/n):
                    add('Stone',beam,(0,h*.23,r*.987),(0,h*.92,r*.95),.233,'#757c80',5,.164)

def arch(x,y,z,w,h,gate=True,angle=0):
    with transform(x,y,z,angle):
        add('Wood',quad,(-w,0,0),(w,0,0),(w,h,0),(-w,h,0),'#252525')
        for side in [-1,1]:
            add('Stone',box,(w+.43)*side,.51*h,.12,.89,h*1.02,.41,'#606669')
            for k in range(8):add('Stone',box,(w+.43)*side,h*(k+.5)/8,.4,.78,h/8-.031,.39,capstone)
        def point(a,r,d):return (r*cos(a),h+r*sin(a),d)
        for k in range(19):
            a=k*pi/19;b=a+pi/19
            add('Wood',tri,(0,h,0),point(a,w,0),point(b,w,0),'#202224')
            add('Stone',quad,point(a,w,.31),point(a,w+.83,.31),point(b,w+.83,.31),point(b,w,.31),tint('#adb0aa',U(.76,1.16)))
            add('Stone',quad,point(a,w,.31),point(a,w,-.24),point(b,w,-.24),point(b,w,.31),shade)
        if gate:
            for k in range(24):
                x=w*(k/12-.96);hh=h+(w*w-x*x)**.5
                add('Wood',box,x,hh*.5,.079,w/12-.032,hh,.12,tint('#3e3125',U(.67,1.18)))
            for i in range(5):
                for s in (-1,1):
                    add('Metal',box,s*w*.58,(i+.5)*h/5,.19,w*.76,.14,.11,'#70675e')

def curtain(x,z,r,a0,a1,Y,n,lower=0):
    for i in range(n):
        a=a0+(a1-a0)*(i+.5)/n
        span=r*radians(a1-a0)/n
        with transform(x,0,z,a):
            def at(k,z0,h):
                t=(k-.5)*span/r
                return (z0*sin(t),h,z0*cos(t))
            levels=[(lower-2,r+2.96),(Y-5.31,r+.633),(Y-.94,r),(Y-.19,r+.34),(Y+.5,r+.34)]
            for k in range(len(levels)-1):
                b,v=levels[k];t,q=levels[k+1]
                A=at(0,v,b);B=at(1,v,b);C=at(1,q,t);D=at(0,q,t)
                add('Stone',quad,A,B,C,D,tint(ashlar,U(.89,1.046)))
                if k==1:
                    add('Stone',beam,at(0,v,b),at(0,q,t),.265,'#8d9392',5,.094)
            add('Stone',box,0,Y-1,r-1.53,span*1.013,1.96,3.15,shade)
            add('Stone',box,0,Y+.66,r,span*1.05,.32,.93,capstone)
            add('Stone',box,0,Y+1.22,r,span*.49,.87,.91,ashlar)
            add('Stone',box,0,Y+1.69,r,span*.51,.13,.97,capstone)
            if i%4==0:
                add('Stone',beam,(0,lower-1,r+3.47),(0,Y-.94,r+.1),1.19,'#73797b',5,.54)
            if i%8==1:bunting(0,Y,r-.63,4.2,1.72,.88,21)

def deep():
    # Rear galleries in a sheltered fold between the two limestone spurs.
    for x,z,w,d,top in [(-21,-18,26,27,16.2),(-19,-16,21,20,19.7),(-17,-14,18,14,22.84),(-22,-19,17,12,25.9)]:
        add('Stone',box,x,top-8,z,w,16,d,ashlar)
        for j in range(12):
            X=x+w*(j/11-.5)
            add('Stone',box,X,top+.58,z+d/2,.84,1.19,.79,capstone)
    tower(-21,20.7,-16.34,5.18,21.62,21,True)
    tower(-28,17.9,-10.27,3.19,12.48,15)
    tower(-12,18.9,-20.19,3.82,9.43,13)
    tower(-11.6,15.2,-7.66,3.19,10.82,14)
    tower(-22.47,10.9,-.96,3.52,12.64,14)
    curtain(-19,-16,21.9,-107,109,17.68,49,4)
    curtain(-19,-16,15.72,-116,107,20.82,39,14)
    curtain(1.5,-76,86,-5,34,12.25,37,0)
    # Bridge gate and long, sloping approach.
    add('Stone',box,-19,12.4,5.82,13.31,15.5,5.65,ashlar)
    arch(-19,13.1,8.81,2.16,3.66)
    for x in (-24.12,-13.88):
        tower(x,3.89,6.34,2.97,17.9,14)
        bunting(x,22.17,6.34,5.42,2.13,1.23,137)
    for i in range(9):
        add('Stone',box,-25+1.5*i,20.88,8.41,.79,1.39,.74,capstone)
    x0,z0=-19,9.1
    def edge(t,s,h):
        return (x0+20*t**1.37+s*2.63,13.33-10.94*t+h,z0+32*t-s*1.28*t)
    for j in range(42):
        t=j/42;u=(j+1)/42
        add('Stone',quad,edge(t,-1,0),edge(t,1,0),edge(u,1,0),edge(u,-1,0),capstone)
        for s in [-1,1]:
            add('Stone',quad,edge(t,s,.32),edge(t,s,-14),edge(u,s,-14),edge(u,s,.32),ashlar)
            add('Stone',beam,edge(t,s,.32),edge(u,s,.32),.19,capstone,5)
            if j%7==0:
                A=edge(t,s,0);B=edge(t,s,-12.5)
                add('Stone',beam,A,B,.38,'#767a79',7,.86)
                if s==1:bunting(*A,3.5,1.4,.91,93)
    for j in range(58):
        z=U(-52,6);x=choice([-1,1])*(U(37,48)+.16*z)-.118*z
        h=surface(x,z)
        add('Rock',_crag,rand,x,h-8.2,z,U(3,9),U(3,9),U(14,43),True)
    for j in range(295):
        x=U(-49,52);z=U(13,79)
        if -5<x<8 and z<50:continue
        y=surface(x,z);r=U(.16,.83)
        if abs(x)>29:r*=4
        add('Rock',_crag,rand,x,y-.33*r,z,r,r*U(.58,1.2),U(.59,1.42)*r,False)
    for j in range(3700):
        x=U(-33,48);z=U(12,79)
        if -6<x<11 and z<49:continue
        y=surface(x,z)
        for k in range(8):
            X=x+U(-.21,.21);Z=z+U(-.21,.21)
            add('Grass',tri,(X-.081,y-.11,Z),(X+.05,y-.11,Z+.071),(X+U(-.12,.33),y+U(.13,.52),Z-.22),choice(['#526644','#6c7a4a','#718250','#919151']))
    # Threshold and rubble abutting the parapet.
    for j in range(12):
        t=1+j/84
        u=t+1/84
        h=.007-j*.031
        add('Stone',quad,edge(t,-1,h),edge(t,1,h),edge(u,1,h),edge(u,-1,h),tint('#909496',U(.85,1.09)))
        for side in (-1,1):
            add('Stone',quad,edge(t,side,h),edge(t,side,-3),edge(u,side,-3),edge(u,side,h),ashlar)
            if j%2==0:
                with transform(*edge(t,side,h+.25),41):
                    add('Stone',box,0,-.32,0,.66,1.18,1.18,ashlar)
                    add('Stone',box,0,.31,0,.72,.12,1.19,capstone)
    # The two small abutments are keyed into the rock below the first paving stones.
    for side in (-1,1):
        with transform(*edge(.99,side,0),41):
            add('Stone',box,0,-.37,0,1.31,3.24,1.28,ashlar)
            add('Stone',box,0,1.29,0,1.47,.26,1.41,capstone)
            add('Stone',box,0,1.49,0,1.19,.18,1.19,ashlar)
    for j in range(110):
        t=U(.04,1)
        s=choice([-1,1])
        x,_,z=edge(t,s,0)
        x+=s*U(.036,1.86)
        r=U(.31,1.24)*(1.1-.56*t)
        y=surface(x,z)
        add('Rock',_crag,rand,x,y-.18,z,r,r*U(.62,1.32),r*U(.77,1.33))
    for j in range(1860):
        x=U(-9,12);z=U(27,61)
        t=(z-9.1)/32
        if t<1 and abs(x-(-19+20*t**1.37))<2.83:continue
        y=surface(x,z)
        for k in range(7):
            X=x+U(-.12,.12);Z=z+U(-.16,.16)
            add('Grass',tri,(X-.048,y-.07,Z),(X+.054,y-.07,Z+.028),(X+U(-.15,.19),y+U(.12,.47),Z-.13),choice(['#485c30','#7a8353','#536639']))
    for j in range(42):
        t=j/42
        for side in (-1,1):
            x,y,z=edge(t,side,.61)
            with transform(x,y,z,degrees(atan2(20*1.37*t**.37,32))):
                add('Stone',box,0,0,0,.53,.47,.839,ashlar)
                add('Stone',box,0,.28,0,.68,.12,.988,capstone)
    return ((17.4,8.29,58.24),(-8.37,18.05,1.44),55,0,(-3.6,.9,-1.72),False)
