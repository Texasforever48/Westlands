"""A mountain archive, waterside lodge and the houses of the high garden.
Coordinates in metres. Geometry deliberately keeps a free nave between pillars.
"""
from geo import transform,group,box,cyl,ell,beam,quad,tri,tube,circle,bez,groups
from math import sin,cos,pi,tau
from random import Random
import numpy as np

# Named finishes are split after construction, so a continuous arch or roof can
# carry several materials without leaving the local coordinate system.
ink='#412f2c';walnut='#624132';cedar='#8f533a';bark='#76432d';oak='#ae734a';cane='#c99c60'
milk='#e3d9c9';cream='#f2e9d4';dove='#bcb4a3';sand='#d2c2a8';ash='#9d9786';slate='#766e62'
gold='#ca9846';brass='#a47838';sun='#eac079'
patina=['#326761','#32605b','#275555','#295850','#345e58','#32655c','#305959','#305857']
seam='#568074';copper='#244445'
glass=['#43544f','#847456','#493831','#60493a','#49362e','#394141','#624327','#49372d']
opal='#bc9249';seaglass='#287287';auburn='#925e30';honey='#f2c065';lit='#fff3b4';pale='#f7e2ab'
linen='#d9bd83';wine='#913b38';silk='#27716a';rust='#af532b';saffron='#d68a40'
paint=['#752c2e','#946532','#657046','#2c4943','#334053','#89524c','#662e23','#a4794e','#773839','#463840']
wood=[ink,walnut,bark,oak,cedar,cane]
rgen=Random(91325);U=rgen.uniform;pick=rgen.choice
W=4.93
POSTS=[-8.24,-12.17,-16.10,-20.03,-23.88]


def _profile(x,z,points,n=12):
    for i,(y,r,color) in enumerate(points):
        upper=[(x+r*c,y,z+r*s) for c,s in circle(n)]
        if i:
            for j in range(n):
                quad(lower[j-1],lower[j],upper[j],upper[j-1],color)
        lower=upper


def _strip(a,b,c):
    for j in range(1,len(a)):
        quad(a[j-1],b[j-1],b[j],a[j],c)


def _pillar(x,b,z,h,w,fancy=False):
    # Bundled trunks gathered into a carved, flaring capital.
    with transform(x,b,z):
        r=w
        _profile(0,0,[(0,r*1.52,ash),(.115,1.52*r,dove),(.18,1.36*r,cream),
                        (.39,1.22*r,milk),(.48,r,sand),(.528,1.04*r,gold),
                        (h-.65,.68*r,cedar),(h-.58,.82*r,gold),
                        (h-.48,.95*r,oak),(h-.145,1.61*r,walnut),
                        (h-.09,1.76*r,gold),(h+.05,1.83*r,bark)],8 if fancy else 6)
        if fancy:
            cyl(0,.64,0,1.039*r,1.03*r,.046,brass,10)
            for i,(c,s) in enumerate(circle(8)):
                twig=[(c*r*1.11,.44,s*r*1.11),(c*r*.92,.89,s*r*.92),
                      (c*r*.68,h-1.3,s*r*.68),(c*r*.89,h-.54,s*r*.89),
                      (c*r*1.69,h-.08,s*r*1.69)]
                tube(twig,[r*.095,r*.115,r*.09,r*.115,r*.089],cane if i%2==0 else gold,4)


def _vault(x,b,z,w,h,deep=False):
    """Double-curved timber bents. Positive Z is the richly carved face."""
    r=w*.5
    dy=min(.76*w,.60*h)
    y=b+h-dy
    for s in [-1,1]:
        start=(x+s*r,y,z)
        arc=bez(start,(x+s*r*.86,y+dy*.70,z),(x+s*r*.21,b+h-.62*dy,z),(x,b+h,z),9 if deep else 6)
        weight=min(.212,.042*w)
        tube(arc,weight,bark,6 if deep else 4)
        sprout=bez((x+s*r,y-.29,z),(x+s*r*.824,y+dy*.22,z),
                   (x+s*r*.92,b+h-.16*dy,z),(x+s*r*.13,b+h,z),7 if deep else 5)
        tube(sprout,weight*.44,oak,4)
        if deep:
            tube([(a,q,rw+weight*.91) for a,q,rw in arc],weight*.171,gold,4)
            tube(bez((x+s*r*.842,y+dy*.38,z),(x+s*r*.85,b+h-.31*dy,z),
                     (x+s*r*.604,b+h-.05*dy,z),(x+s*r*.489,b+h,z),8),weight*.256,cane,4)
            tip=(x+s*r*.679,b+h-.19*dy,z)
            ell(*tip,weight*.69,weight*1.27,weight*.63,gold,6,4)


def _oval(x,y,z,w,h,c,steps=14):
    for k in range(steps):
        a=tau*k/steps;b=a+tau/steps
        tri((x,y,z),(x+w*cos(a),y+h*sin(a),z),(x+w*cos(b),y+h*sin(b),z),c)


def _window(x,b,z,w,h,kind=1):
    # Inset lancet with scalloped tips and a painted central leaf.
    r=w*.5
    q=h-min(r*1.38,.36*h)
    arch=[(x-r,b,z)] + [(x-r*cos(j*pi/8),b+q+(h-q)*(1-abs(cos(j*pi/8))**.82)**.65,z)
                        for j in range(9)] + [(x+r,b,z)]
    mid=(x,b+.456*h,z)
    center=pick(glass)
    for i in range(len(arch)):tri(mid,arch[i-1],arch[i],center)
    if kind or h>2:_leadwork(x,b+.053,z,w,q-.088)
    tube([(X,Y,Z+.043) for X,Y,Z in arch],min(.095,w*.071),walnut,4)
    box(x,b,z,w+.18,.106,.24,sand)
    if kind==0:return
    box(x,b+h*.499,z+.054,.048,h,.071,brass)
    y=b+q*.64
    box(x,y,z+.034,w,.068,.055,oak)
    for s in [-1,1]:
        ps=[(x+s*r*.95,y,z+.064),(x+s*r*.486,y+.11*h,z+.064),(x,b+h-.21,z+.064)]
        tube(ps,.027,cane,4)
    if kind>=2:
        for s in [-1,1]:
            tube(bez((x,b+.077*h,z+.051),(x+s*r*.87,b+.227*h,z+.051),
                     (x+s*r*.88,y-.12*h,z+.051),(x,y,z+.051),6),.038,oak,4)
        _oval(x,y,z+.088,.128,.178,opal,8)


def _rose(x,y,z,r):
    # A wheel of turquoise glass and amber petals in a deeply moulded frame.
    with transform(x,y,z,0,r):
        _oval(0,0,.01,1,1,glass[5],48)
        for i in range(48):
            a=i*pi/24;b=(i+1)*pi/24
            def p(t,f,u):return (f*cos(t),f*sin(t),u)
            for R,S,Z,T,c in [(1.062,1.048,-.051,.061,walnut),(1.048,1,.061,.09,gold),
                              (1,.925,.09,.067,cedar),(.925,.905,.067,.034,gold),(.905,.902,.034,.019,ink)]:
                quad(p(a,R,Z),p(b,R,Z),p(b,S,T),p(a,S,T),c)
            for R,S,T,c in [(.68,.70,.062,cane),(.228,.257,.094,gold)]:
                quad(p(a,R,T),p(b,R,T),p(b,S,T),p(a,S,T),c)
        for k in range(12):
            a=k*pi/6
            def q(u,v,t):return (u*cos(a)-v*sin(a),u*sin(a)+v*cos(a),t)
            for s in (-1,1):
                l=bez(q(.188,0,.066),q(.39,.177*s,.066),q(.67,.164*s,.066),q(.902,0,.066),8)
                tube(l,.019,cane,4)
                for i in range(1,len(l)):
                    tri(q(.52,0,.033),l[i-1],l[i],seaglass if k%2 else opal)
            q1=q(.42,0,.083);q2=q(.66,0,.083)
            quad(q1,q(.52,.057,.083),q2,q(.52,-.057,.083),honey if k%2 else glass[1])
        _oval(0,0,.075,.235,.235,auburn)
        for k in range(8):
            a=k*pi/4
            tri(p(a-.29,.077,.109),p(a,.24,.104),p(a+.29,.077,.109),sun)
        ell(0,0,.104,.078,.078,.031,lit,8,4)


def _balcony(w,y,z,bays):
    # A shallow pierced railing with elongated pointed ovals between uprights.
    box(0,y+.14,z,w,.17,.235,walnut)
    box(0,y+1.017,z,w+.02,.115,.242,cedar)
    box(0,y+1.081,z,w+.03,.024,.26,gold)
    n=bays*2
    for i in range(n+1):
        x=(i/n-.5)*w
        box(x,y+.58,z,.095,.953,.129,bark)
        if i<n:
            X=x+w*.5/n
            for k in [-1,1]:
                tube([(X,y+.162,z),(X+k*.349*w/n,y+.524,z),(X,y+.972,z)],.039,oak,4)


def _point(y,z,size):
    with transform(0,y,z,0,size):
        cyl(0,-.134,0,.124,.034,1.703,gold,6)
        ell(0,1.61,0,.092,.166,.092,brass,6,4)
        for s in [-1,1]:
            horn=bez((0,.07,0),(s*.424,.52,.077),(s*.098,.78,.18),(0,1.16,.18),7)
            tube(horn,[.067-.006*j for j in range(8)],gold,4)
        tube(bez((0,-.04,-1.57),(0,.137,.85),(0,.11,.648),(0,1.01,.36),9),
             [.099-j*.008 for j in range(10)],cedar,5)


def _roof(y,w,d,rise,rich=False):
    """Steep double-pitched haven roof. Each sweeping copper panel curves
    continuously into a raked, cantilevered prow on the ridge line."""
    r=w/2;half=d/2
    N=17 if rich else 12
    M=max(6,int(d/(.91 if rich else 1.32)))
    def pt(t,v,offset=0):
        x=side*r*t
        v2=abs(v)**6
        Y=y+rise*((1.-t)**1.43+.034*t**6)+v2*(.139*rise*(1-t)**1.6+.038*rise*t*t)
        Z=v*half+v*v2*(.149*rise*(1-t)**1.74+.025*rise*t)
        return x,Y+offset,Z
    def walltop(t,z):
        # Meet the actual faceted panels at a constant setback from the eave.
        v=1.
        upper=pt(t,v)
        while True:
            v-=2/M
            lower=pt(t,v)
            if lower[2]<=abs(z):break
            upper=lower
        f=(abs(z)-lower[2])/(upper[2]-lower[2])
        return lower[1]+f*(upper[1]-lower[1])
    for side in (-1,1):
        a=[pt(i/N,-1) for i in range(N+1)]
        for j in range(1,M+1):
            v=2*j/M-1;b=[pt(i/N,v) for i in range(N+1)]
            for i in range(N):
                quad(a[i],a[i+1],b[i+1],b[i],pick(patina))
            quad(a[-1],b[-1],pt(1,v,-.26),pt(1,v-2/M,-.26),walnut)
            if j<M:
                tube([pt(k/9,v,.026) for k in range(10)],.036,seam,3)
            a=b
        tube([pt(1,j*2/M-1,-.174) for j in range(M+1)],.054,brass,5)
        for end in [-1,1]:
            P=[pt(i/N,end) for i in range(N+1)]
            _strip(P,[(a,b-.315,c) for a,b,c in P],cedar)
            tube([pt(i/N,end,.044) for i in range(N+1)],.061,gold,4)
            tube([pt(i/N,end,-.29) for i in range(N+1)],.071,oak,4)
            if rich:
                for j in range(1,5):
                    x1,y1,z1=pt(j*.195,end,-.24)
                    x2,y2,z2=pt((j+1)*.195,end,-.24)
                    tube(bez((x1,y1,z1),(x1,y1-.42,z1-end*.14),
                             (x2,y2-.43,z2-end*.36),(x2,y2,z2),5),.044,brass,4)
        if rich:
            for k in range(1,7):
                _strip([pt(k/7,j*2/M-1,.008) for j in range(M+1)],
                       [pt(k/7+.008,j*2/M-1,.009) for j in range(M+1)],seam)
        # Frieze closes the long gap below the roof and above the side plate.
        extent=half-.78
        X=side*(r-.62)
        top=[(X,walltop(abs(X/r),z),z) for z in [extent*(j*2/M-1) for j in range(M+1)]]
        _strip(top,[(x,y-.13,z) for x,_,z in top],bark)
        tube([(x,q-.034,z) for x,q,z in top],.096,walnut,5)
        beam((X,y-.061,-extent),(X,y-.061,extent),.13,oak,5)
    tube([pt(0,j*2/M-1,.06) for j in range(M+1)],.116 if rich else .082,copper,6)
    for e in (-1,1):
        x1,y1,z1=pt(0,e)
        if e==1:_point(y1,z1,1.45 if rich else .83)
        else:cyl(0,y1-.069,z1,.089,.015,.877,gold,6)
        # Overhanging eaves and braced rake for the triangular end walls.
        for side in [-1,1]:
            x0=side*(r-.62)
            z0=e*(half-.78)
            line=[(x0*t,walltop(t*abs(x0/r),z0),z0) for t in [j/N for j in range(N+1)]]
            for i in range(N):
                tri((0,y-.17,z0),line[i],line[i+1],sand if i%3 else dove)
            tri((0,y-.17,z0),line[-1],(x0,y-.18,z0),cedar)
            tube([(x,q,z0+e*.064) for x,q,z in line],.114,walnut,5)
            for i in range(1,5):
                t=i*.189
                pos=(x0*t,walltop(t*abs(x0/r),z0),z0)
                beam((pos[0],y-.15,z0+e*.053),pos,.069,cedar,4)
                far=(x0*t,pos[1]-.04,e*half)
                beam(pos,far,.087,bark,4)
            tube(bez((x0*.75,y-.56,z0+.07*e),(x0*.62,y+.09*rise,z0+.34*e),
                     (x0*.21,y+.16*rise,z0+.53*e),(0,y+.54*rise,z0+.28*e),9),.071,cane,4)
        beam((0,y-.45,z0),(0,y+rise,z0),.091,bark,5)
        beam((-.99*(r-.58),y-.109,z0),(.99*(r-.58),y-.109,z0),.21,cedar,5)


def _spire(y,r,h,bell=False):
    n=12
    def p(i,v):
        a=i*tau/n
        rr=r*((1-.991*v**1.71)**.63 if bell else (1-.978*v**.71)**1.36)
        return cos(a)*rr,y+h*(v+.031*cos(i*pi)*(1-v)**6),sin(a)*rr
    for i in range(n):
        B=[p(i,(j/13)**1.62) for j in range(14)]
        A=[p(i+1,(j/13)**1.62) for j in range(14)]
        _strip(A,B,pick(patina))
        tube(B,.053,brass if i%2==0 else seam,4)
        beam(A[0],B[0],.102,cedar,4)
    cyl(0,y+h-.12,0,.116,.013,1.29,gold,7)
    ell(0,y+h+.38,0,.165,.23,.165,brass,7,4)


def _lantern(x,y,z,scale=1):
    with transform(x,y,z,0,scale):
        _profile(0,0,[(-.23,.034,gold),(-.139,.196,brass),(.05,.221,lit),
                      (.29,.159,lit),(.396,.056,gold)],8)
        for c,s in circle(4):
            tube([(0,-.29,0),(.215*c,-.081,.215*s),(.22*c,.13,.22*s),(.08*c,.34,.08*s)],.019,brass,3)
        beam((0,-.316,0),(0,-.18,0),.041,brass,6)
        ell(0,-.314,0,.08,.104,.08,sun,6,3)


def _turret(x,b,z,r,h,spire,gallery=True,belltop=False):
    n=8
    bell=4.17 if gallery else 2.84
    with transform(x,b,z,22.5):
        _profile(0,0,[(-.05,r*1.056,slate),(.49,r*1.056,dove),(.638,r*.973,cream),
                      (h*.52,r*.973,milk),(h*.526,r*1.03,sand),(h*.535,r*1.016,milk),
                      (h*.54,r*.965,ash),(h-bell-.75,r*.965,sand),(h-bell-.28,r*1.065,cream),
                      (h-bell-.22,r*1.145,cedar),(h-bell,r*1.145,oak)],n)
        if h-bell<5:raise ValueError('Turret shaft too short')
        cyl(0,h-bell-.06,0,r*1.124,r*1.124,.19,dove,n)
        cyl(0,h-.31,0,r*.95,r*.921,.33,walnut,n)
        for j in range(n):
            with transform(0,0,0,45*j):
                R=r*.965*cos(pi/n)
                X=r*.965*sin(pi/n)
                _window(0,h-bell-4.576,R+.018,r*.388,3.327,1)
                if h>=15:_window(0,h-bell-9.815,R+.023,r*.35,3.49,0)
                beam((X,.13,R),(X,h-bell-.29,R),r*.064,milk,5)
                for iy in (h-bell-.31,h-.286):
                    beam((-X,iy,R),(X,iy,R),.091,gold,5)
                _pillar(X,h-bell,R,bell-.26,.152)
                _vault(0,h-bell,R,2*X,bell-.37)
                if gallery:_balcony(X*2,h-bell+.083,R+.25,1)
        if gallery:
            _lantern(0,h-bell*.46,0,1.94)
            beam((0,h-.23,0),(0,h-bell*.46+.65,0),.062,brass,4)
        _spire(h-.035,(1.234 if belltop else 1.36)*r,spire,belltop)


def _textile(x,b,z,w,h,col):
    # Woven pennants with an irregularly pleated, swallow-tail hem.
    def p(t,v):
        depth=.10*sin(t*tau*4.5+v*1.8) - v*.122
        return x+w*(t-.5)*(1-.06*v),b+h*(1-v)+v**4*w*.35*abs(2*t-1),z+depth
    for j in range(14):
        for k in range(8):
            a=j/14;n=(j+1)/14
            quad(p(a,k/8),p(n,k/8),p(n,(k+1)/8),p(a,(k+1)/8),linen if j in (1,12) or k==7 else col)
    beam((x-w*.63,b+h,z),(x+w*.63,b+h,z),.072,brass,6)
    for side in (-1,1):
        ell(x+w*.63*side,b+h,z,.093,.114,.09,sun,6,4)
    for j in range(8):
        def t(r,a):
            q=p(.5+.326*r*cos(a),.4+.37*w/h*r*sin(a))
            return q[0],q[1],q[2]+.13
        a=j*pi/4
        quad(t(.106,a),t(.338,a-.254),t(1,a),t(.338,a+.254),sun)


def _shelf(x,z,angle):
    # Cases with individually bound folios and metal spine bands.
    with transform(x,0,z,angle):
        box(0,1.714,-.065,3.34,3.391,.19,ink)
        for s in [-1,1]:
            box(s*1.695,1.79,.197,.114,3.58,.71,walnut)
            box(s*1.691,1.79,.58,.081,3.588,.117,brass)
        box(0,3.61,.179,3.632,.24,.887,oak)
        box(0,3.702,.192,3.731,.072,.90,gold)
        for j in range(7):
            b=.131+j*.56
            box(0,b,.21,3.39,.093,.732,cedar)
            box(0,b+.027,.576,3.395,.022,.025,brass)
            if j==6:break
            a=-1.624
            while a<1.385:
                w=U(.096,.21);h=U(.322,.473);d=U(.226,.417)
                x=a+w*.5;z=.086+d
                box(x,b+.046+h*.5,.086+d*.5,w,h,d,pick(paint))
                for q in [.19,.84]:
                    y=b+.046+h*q
                    quad((a+.01,y,z+.004),(a+w-.01,y,z+.004),(a+w-.01,y+.019,z+.004),
                         (a+.01,y+.019,z+.004),pick([sun,brass,cane]))
                a+=w+.013


def _tables(x,z,angle):
    with transform(x,0,z,angle):
        box(0,.861,0,6.22,.104,1.082,walnut)
        box(0,.928,0,6.31,.038,1.145,oak)
        for j in [-1,0,1]:
            for k in (-1,1):
                _profile(j*2.6,k*.37,[(0,.091,walnut),(.098,.113,brass),
                         (.18,.062,oak),(.683,.075,cedar),(.82,.098,walnut)],6)
        for j in range(6):
            x=(j-2.5)*.98
            # Open leaves of a book resting against a dark leather binding.
            with transform(x,.951,U(-.16,.17),U(-17,17)):
                box(0,.037,0,.556,.069,.386,pick(paint))
                for s in (-1,1):
                    for i in range(4):
                        def page(t,z):
                            return s*t*.264,.077+.028*sin(t*2.65),z
                        a=i/4;b=a+.25
                        quad(page(a,-.18),page(a,.18),page(b,.18),page(b,-.18),pale)
                    for k in range(7):
                        z=k*.041-.131
                        quad((s*.056,.094,z),(s*U(.152,.239),.111,z),(s*U(.158,.216),.112,z+.009),
                             (s*.056,.095,z+.008),slate)
            if j%2==0:
                cx=x-.399
                cyl(cx,.944,-.24,.127,.047,.096,brass,8)
                cyl(cx,1.038,-.24,.041,.041,.249,linen,8)
                ell(cx,1.328,-.24,.027,.061,.027,lit,6,4)
        for j in (-2,0,2):
            box(j,.451,-.924,.778,.137,.483,cedar)
            box(j,.545,-.924,.774,.083,.481,wine)
            for s in (-1,1):
                box(j+.29*s,.222,-.924,.112,.452,.391,walnut)


def _nave():
    # Local Y=0 coincides with the approach stair and plaza.
    box(0,-.113,-16,22,.266,16,milk)
    for x in (-4.624,4.624,-3.70,3.70):
        box(x,.024,-16,.074,.006,15.82,brass)
    # Inlaid figural stars of the central aisle, framed by dark green ribbons.
    for j in range(3):
        with transform(0,.028,-10.70-j*3.53,0,1.4):
            for i in range(48):
                a=i*pi/24;b=(i+1)*pi/24
                def p(t,r):return r*cos(t),0,r*sin(t)
                for a0,a1,c in [(.82,.846,brass),(.916,.965,silk)]:
                    quad(p(a,a0),p(a,a1),p(b,a1),p(b,a0),c)
                if i%6==0:
                    tri(p(a,.09),p(a-.39,.241),p(a,.783),gold)
                    tri(p(a,.09),p(a+.39,.241),p(a,.783),copper)
    # High central double-curved trusses, including braced end walls.
    eave=9.31
    with transform(0,0,-16.06):
        _roof(eave,12.29,17.20,10.01,True)
    for sx in (-1,1):
        X=W*sx
        beam((X,eave-.26,-24.17),(X,eave-.26,-7.73),.309,cedar,6)
        beam((X,eave+.066,-24.17),(X,eave+.066,-7.73),.137,cane,6)
        # Lower lateral reading rooms.
        with transform(7.96*sx,0,-16.07):
            _roof(6.367,7.347,17.336,3.68,False)
        box(10.722*sx,3.245,-16,.452,6.49,15.72,sand)
        box(7.68*sx,3.112,-23.901,5.49,6.320,.266,cream)
        for i in range(4):
            z0=POSTS[i];z1=POSTS[i+1]
            with transform(X,0,(z0+z1)*.5,90*sx):
                _vault(0,0,0,z0-z1,6.317,True)
                _balcony(z0-z1,6.385,0,2)
                box(0,6.316,0,z0-z1,.231,.467,cedar)
            with transform(sx*10.995,0,(z0+z1)*.5,90*sx):
                _window(-.775,.93,0,1.31,4.55,2)
                _window(.775,.93,0,1.31,4.55,2)
            if i<3 and (sx==1 or i>1):_shelf(sx*10.377,(z0+z1)*.5,-90*sx)
            yz=(z0+z1)*.5
            box(X,7.544,yz,.22,.193,z0-z1,cedar)
            box(X,8.97,yz,.22,.088,z0-z1,oak)
            box(X,8.27,yz,.13,1.436,.143,cane)
            for j in (-1,1):
                with transform(sx*4.918,0,yz+j*.819,90*sx):
                    _window(0,7.629,0,1.515,1.467,1)
        for i,z in enumerate(POSTS):
            _pillar(X,0,z,eave,.379,True)
            _pillar(sx*10.584,0,z,6.44,.294,True)
            beam((X,6.268,z),(sx*10.75,6.268,z),.211,walnut,6)
            beam((X,eave-.327,z),(X*.49,eave+2.483,z),.119,oak,5)
            tube(bez((X,7.136,z),(X*.948,9.592,z),
                     (X*.34,10.339,z),(0,18.878,z),14),.146,cedar,6)
            tube(bez((X,7.118,z+.132),(X*.948,9.592,z+.132),
                     (X*.34,10.339,z+.132),(0,18.869,z+.132),14),.032,gold,5)
            if i==0:
                _textile(X,2.83,z+.586,1.023,5.054,wine if sx==-1 else silk)
            elif (i==2 and sx==1) or (i==3 and sx==-1):
                _textile(X,3.682,z+.385,.753,3.39,'#304c42')
        # Raised lateral decoration at either side of the high central entrance.
        for j in (0,1):
            x=sx*(6.393+2.823*j)
            _vault(x,0,-8.234,2.811,6.151,True)
        _pillar(7.749*sx,0,-8.232,6.351,.232,True)
        box(7.78*sx,6.25,-8.239,5.89,.34,.59,walnut)
        if sx==1:_tables(8.41,-14.334,90)
        else:_lounge()
        # Galleries on the inner sides of both reading alcoves.
        box(7.68*sx,6.251,-16.01,5.465,.269,15.87,oak)
        for j in range(6):
            X=sx*(5.43+.918*j)
            box(X,6.034,-16.014,.126,.217,15.803,walnut)
        _ivy(sx*(7.31 if sx<0 else 8.89),6.53,-7.833,3.07,1.82,sx<0)
        with transform(sx*7.878,0,-7.779):
            _balcony(5.437,.034,0,4)
            box(0,.129,0,5.554,.204,.419,dove)
            _ivy(.617 if sx>0 else -1.734,1.08,.221,1.994,2.509,sx>0)
    for i,z in enumerate(POSTS):
        if i<4:_vault(0,0,z,2*W,9.087,True)
        if i>0:
            beam((0,eave-.143,z),(0,18.865,z),.124,oak,5)
            beam((-W,8.977,z),(W,8.977,z),.182,bark,6)
            beam((-W,8.815,z+.122),(W,8.815,z+.122),.049,gold,5)
            if i==2:
                beam((0,8.929,z),(0,7.496,z),.055,brass,5)
                _pendants(0,6.105,z,1.349,8)
            elif i in (1,3):
                for x in (-3.43,3.43):
                    beam((x,8.923,z),(x,4.751,z),.033,brass,4)
                    _lantern(x,4.335,z,1.314)
        for s in (-1,1):
            tube(bez((s*W,3.642,z),(s*W*.73,6.134,z),
                     (s*W*.44,7.876,z),(0,8.758,z),10),.072,cane,5)
            beam((s*W*.928,7.31,z),(s*W*.46,8.893,z),.094,oak,5)
            for k in range(1,6):
                t=k*.167
                x=s*W*t
                y=eave+10.01*(1-abs(x/6.145))**1.43
                if i<4:beam((x,y-.15,z),(x,y-.15,POSTS[i+1]),.085,cedar,5)
    _archive_wall()
    _archive_details()
    _rose(0,12.067,-7.699,2.036)
    for s in (-1,1):
        _window(2.79*s,9.443,-8.201,1.126,2.011,2)
        # Ribs leaving the upper rafter and supporting the front rose.
        tube(bez((4.51*s,9.009,-7.948),(2.95*s,9.095,-7.905),
                 (1.715*s,10.256,-7.707),(1.578*s,11.503,-7.729),8),.101,gold,5)
        _lantern(s*3.425,3.923,-8.12,1.06)
        beam((s*3.425,4.22,-8.12),(s*3.425,6.35,-8.12),.046,gold,5)


def _arcade(w,b,h,z,bays,detail,rails=True):
    dx=w/bays
    box(0,b+h-.153,z,w+.338,.29,.401,walnut)
    box(0,b+h+.036,z,w+.529,.123,.473,cane)
    for k in range(bays+1):
        x=(k-.5*bays)*dx
        _pillar(x,b,z,h,min(.267,.059*dx),detail)
        if k<bays:
            _vault(x+dx*.5,b,z,dx,h-.18,detail)
    if rails:_balcony(w,b+.023,z+.188,bays)


def _house(x,b,z,angle,w,d,floors,rise,terrace,kind):
    h={'inn':4.124,'loggia':5.146,'loft':3.961,'library':4.431,'hall':4.62,'chalet':4.368}[kind]
    with transform(x,b,z,angle):
        if terrace:
            box(0,.5*terrace-.11,0,w+.286,terrace+.22,d+.084,dove)
            for side in [0,180]:
                with transform(0,0,0,side):
                    n=int(w/3)
                    for j in range(n+1):
                        X=w*(j/n-.5)
                        box(X,terrace/2,d*.5+.07,.431,terrace,.499,cream)
                        if j<n:
                            for k in range(int(terrace/4.33)):
                                _window(X+w*.5/n,.34+k*4.09,d*.5+.08,.47*w/n,3.33,0)
        b=terrace
        box(0,b+.07,0,w+.49,.36,d+.32,cream)
        box(0,b+.286,0,w+.366,.129,d+.167,ash)
        b+=.32
        n=max(2,round(w/3.38))
        m=max(2,round(d/3.77))
        half=d*.5
        for k in range(floors):
            y=b+h*k
            recess=.952
            if kind=='loggia':recess=3.947 if k==0 else 5.243
            elif kind=='inn':recess=2.79 if k==1 else 1.731
            elif kind=='chalet':recess=2.115
            elif k==1:recess=1.893
            for side in (-1,1):
                with transform(0,0,0,0 if side==1 else 180):
                    back=half-(recess if side==1 else .483)
                    if side==1:
                        for j in range(n):
                            X=w*((j+.5)/n-.5)
                            _readers_bay(X,y,back,w/n,h,1 if k==0 and kind!='loggia' else 0)
                        _porch(w,y,h,half,n,k>0)
                        if k==1 and kind in ('loggia','inn'):
                            _bench(w*.263,y+.042,back+.791,w*.276)
                            for i in range(2):
                                _ivy((.193-.517*i)*w,y+h-.197,half+.144,1.82,1.825,i==1)
                    else:
                        box(0,y+h*.5,back-.174,w-.38,h,.312,cream)
                        for j in range(n):
                            X=w*((j+.5)/n-.5)
                            _window(X,y+.883,back+.013,w/n*.484,2.681,0)
                    _arcade(w,y,h,half,n,k==floors-1 and side==1,k>0)
                    with transform(w*.5,0,0,90):
                        depth=d-recess-.476
                        C=side*(recess-.476)*.5
                        box(C,y+h*.5,-.33,depth,h,.327,sand)
                        for j in range(m):
                            _window(C+depth*((j+.5)/m-.5),y+.958,-.131,depth/m*.501,h*.634,1)
                        _arcade(d,y,h,0,m,False,k>0)
            box(0,y+h-.054,0,w+.383,.211,d+.24,cedar)
        y=b+h*floors
        if kind in ('inn','loggia','hall'):
            _hip(y,w+1.86,d+1.913,rise,.735 if kind=='inn' else .392)
            if kind=='inn':
                _dormer(-w*.151,y+.742,half-.495,2.594,2.257)
                _chimney(w*.283,y-.076,-1.214,rise+1.647)
            elif kind=='loggia':
                _ivy(w*.307,y-.391,half+.263,w*.28,3.114)
                for j in (-1,1):
                    _textile(j*w*.372,y-h+.398,half-.393,1.516,h-.764,
                             '#304c42' if j>0 else linen)
            else:_chimney(w*.238,y-.097,-1.674,rise+1.192)
        elif kind=='chalet':
            with transform(0,0,0,90):
                _roof(y,d+1.563,w+1.61,rise,False)
            _dormer(w*.194,y+.881,half-.738,2.762,2.726)
        else:
            _roof(y,w+1.34,d+1.56,rise,True)
            _gable_lights(y,half,w,rise)
            _ivy(-w*.374,y-.191,half+.281,2.319,1.928,True)
        if kind in ('inn','loggia'):
            _rainwater(w,d,y,b)
            for side in [-1,1]:
                for i in range(4):
                    X=w*.5*side
                    Z=half-(i+.44)*d/4
                    beam((X,y-.915,Z),(X+.877*side,y-.108,Z),.16,walnut,5)
            for j in range(11):
                box((j-5)*w*.092,y-.151,0,.186,.27,d+1.807,walnut)


def _west():
    with transform(0,12.6,0):
        _nave()
        # Offset shafts, beginning above the reading gallery.
        _turret(-8.296,6.152,-19.519,2.44,16.59,8.98,True)
        _turret(8.306,6.15,-18.326,2.363,13.616,3.111,True,True)
        _turret(-9.43,6.161,-10.983,1.322,10.369,5.391,False)
        _chimney(9.41,6.16,-11.071,6.741)


def _bank():
    _house(24.53,14,-1.86,-9,12.58,11.11,2,4.614,0,'loggia')
    _house(38.462,14,-4.53,-15,8.97,12.76,2,7.36,4.828,'chalet')
    _house(25.887,14,-15.786,-22,13.56,10.142,2,7.46,8.28,'library')
    _house(36.667,14,-25.383,-22,12.683,13.134,3,6.485,11.614,'hall')
    _turret(19.571,14,-11.778,2.83,18.883,4.31,True,True)
    _turret(34.299,14,-10.321,2.464,25.55,9.74)
    _turret(41.955,14,-15.468,2.427,16.721,4.183,True,True)
    _turret(26.892,14,-27.647,3.248,25.756,10.119)
    _turret(19.736,14,-28.494,1.851,17.241,6.341,False)
    # Freestanding, valley-facing pergola on the lower terraces.
    with transform(35.32,14.023,3.753,-2):
        box(0,.125,0,11.341,.32,2.995,sand)
        _arcade(11.105,.291,4.79,1.157,4,True,False)
        _arcade(11.105,.291,4.79,-1.157,4,False,False)
        _roof(5.107,12.38,3.946,3.466)
    with transform(18.449,14.023,-21.776,-90):
        box(0,1.342,0,10.121,2.901,4.01,dove)
        _arcade(9.73,2.811,4.847,1.661,3,True)
        _arcade(9.73,2.811,4.847,-1.661,3,False)
        _roof(7.654,11.071,4.712,4.382)


def _lodge():
    _house(-23.642,11,-2.576,11,11.727,11.593,2,4.618,0,'inn')
    _house(-24.858,11,-14.591,22,11.317,8.167,2,8.819,4.757,'loft')
    _turret(-31.494,11,-7.027,2.313,15.711,3.471,True,True)
    _turret(-18.707,11,-11.276,1.938,13.19,5.799)
    _turret(-31.421,11,-17.149,2.16,16.421,7.61,False)
    with transform(-31.351,11.011,1.606,91):
        box(0,.103,0,7.472,.27,4.43,dove)
        _arcade(7.264,.22,4.27,1.745,3,True,False)
        _arcade(7.264,.22,4.27,-1.745,3,False,False)
        _roof(4.447,8.466,4.794,3.994)


def build():
    """Append eight material groups to geo.groups and keep all earlier groups."""
    rgen.seed(91325)
    key='_valleyHouses'
    with group(key):
        _west();_bank();_lodge()
    a,b=groups.pop(key)
    codes=(b[:,0].astype('u4')<<16)|(b[:,1].astype('u4')<<8)|b[:,2]
    used=np.zeros(len(a),bool)
    for material,colors in [('Wood',wood+paint+aged+grain+[coal]),('Gold',[gold,brass,sun]),
                            ('Roof',patina+tiles+[copper,seam,dusk]),('Light',[lit,flame]),
                            ('Glass',glass+leaded+[opal,seaglass,auburn,honey,redcoal]),
                            ('Garden',vine+blooms),
                            ('Cloth',[linen,wine,silk,rust,saffron,'#304c42','#753938','#364440'])]:
        selected=np.isin(codes,[int(c[1:],16) for c in colors])
        if selected.any():groups[material+'_RiverArchive']=(a[selected],b[selected])
        used|=selected
    groups['Stone_RiverArchive']=(a[~used],b[~used])

# Bronze, weathered oak, coloured leaded panes and the leaves of the cloister.
dusk='#3e4946'
tiles=['#3d5650','#324e4f','#405d5a','#315452','#43534b','#2a4646','#445a4f']
leaded=['#46362b','#715338','#886843','#514733','#c68f50','#968062','#4a4840','#6f573c']
vine=['#37482d','#495a31','#657236','#767c41','#617543','#40503c','#a48742']
blooms=['#ad725b','#d19b75','#d5b394','#ad8a6a']
coal='#281d18'; flame='#ffbd4f';redcoal='#d06129'
aged=['#52453e','#695447','#745545','#674b39','#3d281e','#453028','#41322c','#382828']
grain=['#643623','#814935','#946042','#aa774e','#503525','#352b23']

def _ivy(x,y,z,width,h,autumn=False):
    # A tendril follows a sagging guide along the cornice. Little paired leaf
    # blades branch from individual pendants of very different lengths.
    for j in range(int(width*2.25)):
        a=x+U(-.5,.5)*width
        length=U(.12,1)**1.6*h+.28
        w=U(.031,.114); angle=U(-2,2)
        def p(t):
            return a+w*sin(t*7.62+angle)+t*.21*angle,y-length*t,z+.102*sin(2.921*t+angle)+t*.13
        tube([p(k/5) for k in range(6)],.023,vine[0],3)
        for i in range(round(8*length+5)):
            t=U(0,1)
            X,Y,Z=p(t);b=angle+2.384*i
            r=U(.082,.215)
            A=(X+r*1.45*cos(b),Y+U(-.092,.08),Z+r*sin(b))
            B=(A[0]+r*cos(b),A[1]-r*1.47,A[2]+r*sin(b))
            tri((X,Y,Z),A,B,pick(vine))
            V=(A[0]+r*sin(b),A[1]-r*.57,A[2]-r*cos(b))
            U1=(A[0]-r*sin(b),A[1]-r*.69,A[2]+r*cos(b))
            quad((X,Y,Z),V,B,U1,pick(vine))
            if autumn and i%6==0:
                for c,s in circle(4):
                    tri(A,(A[0]+.09*c,A[1]+.094*s,A[2]+.079),
                        (A[0]-.07*s,A[1]+.093*c,A[2]+.081),pick(blooms))

def _case(x,y,z,w,h,n):
    """Dark oak shelving. Hand-bound folios in groups, flat stacks and scrolls."""
    with transform(x,y,z):
        box(0,h/2,-.04,w,h,.162,coal)
        for s in (-1,1):
            box(s*w/2,h*.5,.197,.126,h,.615,walnut)
            box(s*w/2,h*.5,.517,.089,h,.054,cedar)
            box(s*w/2,.209,.222,.202,.418,.697,ink)
            box(s*w/2,h-.162,.197,.191,.242,.69,bark)
        for Y,H,W,D,C in [(h-.034,.117,.205,.733,walnut),(h+.064,.104,.325,.834,oak),
                          (h+.137,.047,.347,.853,brass),(.188,.358,.13,.645,walnut)]:
            box(0,Y,.207,w+W,H,D,C)
        pitch=(h-.404)/n
        for j in range(n):
            Y=.296+j*pitch
            box(0,Y,.212,w,.073,.561,bark)
            box(0,Y+.021,.5,w,.049,.067,oak)
            x=-w/2+.087
            while x<w/2-.19:
                Y0=Y+.035
                if x<w/2-.671 and U(0,1)<.148:
                    for k in range(pick([2,3,3,4])):
                        with transform(x+.264,Y0,.329,U(-12,14)):
                            box(0,.047,0,.471,.092,.333,pick(paint))
                            box(0,.049,.023,.445,.056,.322,pale)
                        Y0+=.096
                    x+=.59
                    continue
                thick=U(.062,.155); height=U(.57,.907)*(pitch-.03)
                depth=U(.223,.381); X=x+.5*thick
                front=.076+depth
                box(X,Y0+.5*height,.076+.5*depth,thick,height,depth,pick(paint+grain))
                box(X,Y0+height-.005,.074+.5*depth,thick*.737,.012,depth*.82,linen)
                if U(0,1)<.723:
                    for q in [.173,.759,.818]:
                        y=Y0+height*q
                        quad((x+.01,y,front+.005),(x+thick-.01,y,front+.005),
                             (x+thick-.01,y+.011,front+.005),(x+.01,y+.011,front+.005),pick([cane,brass,sun]))
                x+=thick+U(.003,.018)

def _candle(x,y,z,h):
    cyl(x,y,z,.101,.084,.026,brass,8)
    cyl(x,y+.026,z,.038,.029,h,pale,8)
    ell(x,y+.073+h,z,.024,.059,.024,lit,6,4)

def _hearth():
    # A deep, soot-lined firebox with a voussoir arch and a battered stone hood.
    with transform(-1.17,0,-23.241):
        box(0,.136,.069,3.135,.261,1.128,ash)
        box(0,.296,.088,3.192,.091,1.155,dove)
        box(0,1.17,-.411,2.716,1.805,.193,coal)
        for s in (-1,1):
            for j in range(5):
                box(1.162*s,.485+.284*j,-.031,.449,.271,.871,pick([ash,dove,slate,sand]))
            box(1.167*s,1.705,-.026,.591,.118,.972,ash)
            box(1.16*s,.44,-.029,.58,.21,.944,slate)
        for i in range(15):
            a=pi*i/15+.008;b=pi*(i+1)/15-.008
            def pt(t,r,z):return (r*cos(t),1.722+.562*r*sin(t),z)
            c=pick([dove,ash,sand,slate])
            quad(pt(a,.941,.43),pt(b,.941,.43),pt(b,1.411,.43),pt(a,1.411,.43),c)
            quad(pt(a,.941,.43),pt(b,.941,.43),pt(b,.941,-.423),pt(a,.941,-.423),slate)
            quad(pt(a,.941,.43),pt(a,1.411,.43),pt(a,1.411,-.421),pt(a,.941,-.421),ash)
            tri(pt(a,1.411,.423),pt(b,1.411,.423),(0,2.635,.372),sand)
        for x in (-1.18,1.18):box(x,2.091,-.18,.425,.704,.724,ash)
        for y,w,d,h,c in [(2.503,2.944,1.136,.153,walnut),(2.608,3.079,1.212,.057,brass),
                          (2.674,3.122,1.296,.102,bark)]:
            box(0,y,-.024,w,h,d,c)
        for x in (-1.26,-.997,.786,.989,1.093,1.264):
            _candle(x,2.732,U(.224,.45),U(.14,.436))
        for j,(y,w,d) in enumerate([(2.703,1.348,.353),(4.986,.936,.086),(8.791,.68,-.084)]):
            row=[(-w,y,-.616),(-w,y,d),(w,y,d),(w,y,-.616)]
            if j:_strip(prev,row,ash if j==1 else dove)
            prev=row
        # Inset woven banner above the mantle.
        _textile(0,2.94,.46,1.201,2.76,'#304c42')
        for i in (-1,1):
            beam((i*.615,5.707,.442),(i*.615,5.995,-.162),.048,brass,5)
        for j in range(9):
            x=U(-.824,.615)
            beam((x,.466,U(-.19,.236)),(x+U(.09,.416),.43,U(-.197,.285)),U(.044,.093),coal,6)
        for j in range(47):
            x=U(-.686,.683);z=U(-.219,.264)
            ell(x,.407,z,.116,.048,.093,pick([redcoal,coal,coal]),5,3)
            if j%2:continue
            h=U(.156,.72)*(1-.288*abs(x));a=U(-.091,.096)
            tube([(x,.402,z),(x+a,.473,z+.033),(x-a,.47+h*.45,z-.036),
                  (x+a*.5,.47+h,z)], [.074,.082,.047,.003],flame if j%3 else redcoal,5)
        for y,z in [(.503,.228),(.561,.349)]:
            beam((-.705,y,z),(.618,y+.045,z+.023),.065,ink,8)
        for j in [-1,1]:
            beam((j*.758,.351,.347),(j*.758,.779,.347),.041,ink,6)
            ell(j*.758,.779,.347,.064,.091,.064,brass,6,4)

def _ladder(x,z,h):
    with transform(x,0,z,-6):
        for s in (-1,1):
            beam((s*.293,.024,.546),(s*.293,h,0),.057,oak,6)
            ell(s*.293,h+.031,0,.081,.12,.079,brass,7,4)
        for j in range(round(h/.321)-1):
            y=(j+.94)*.321
            box(0,y,.546*(1-y/h),.631,.057,.137,bark)

def _archive_wall():
    # The ashlar behind the joinery remains visible between fittings.
    box(0,4.633,-23.934,9.88,9.365,.194,dove)
    box(0,.27,-23.754,9.446,.539,.302,walnut)
    _hearth()
    _case(-3.552,.03,-23.583,1.621,4.188,8)
    _case(1.367,.03,-23.564,1.691,4.646,9)
    _case(3.397,.03,-23.499,1.896,4.65,9)
    _ladder(2.865,-22.992,4.718)
    for x,b in [(1.563,4.841),(3.478,4.841),(-3.087,4.379)]:
        for j in range(5):
            X=x+(j%3-1)*.159+(.075 if j>2 else 0)
            r=U(.071,.081)
            y=b+r+(.129 if j>2 else 0)
            z=-23.062+U(-.048,.06)
            beam((X,y,-23.692),(X,y,z),r,pick([dove,linen,sand]),10)
            beam((X,y,z),(X,y,z+.004),r*.534,slate,9)
            beam((X,y,z-.18),(X,y,z-.145),r+.004,brass,9)
    for s in (-1,1):
        with transform(s*7.806,0,-23.57):
            if s==1:
                _case(0,.015,0,3.638,4.854,10)
                _ladder(.839,.608,4.69)
            else:
                for j in (-1,0,1):_window(j*1.302,2.173,0,1.166,3.286,2)
                _bench(0,0,1.023,3.164)
        for j in range(4):
            _window(s*(2.441+j*.665),5.284+(3-j)*.166,-23.786,.587,1.658+.314*(3-j),1)
        beam((s*4.57,5.11,-23.587),(s*2.266,5.11,-23.587),.117,walnut,6)
    # Narrow lock rail below the upper galleries.
    beam((-4.62,8.474,-23.646),(4.62,8.474,-23.646),.161,walnut,6)
    for x in (-4.522,-2.563,.243,2.291,4.417):
        beam((x,.098,-23.677),(x,8.474,-23.677),.122,cedar,6)

def _bench(x,y,z,w):
    with transform(x,y,z):
        for i in (-1,1):
            for k in (-1,1):
                box(i*(w/2-.189),.227,k*.315,.122,.428,.118,walnut)
            box(i*(w/2-.051),.631,0,.102,.608,.792,cedar)
            beam((i*(w/2-.051),.919,-.39),(i*(w/2-.051),.919,.433),.053,oak)
        box(0,.41,0,w,.174,.895,bark)
        box(0,.818,-.369,w,.822,.156,walnut)
        box(0,.561,.024,w-.181,.166,.776,'#753938')
        for j in (-.355,.255,.333):
            ell(j*w,.85,-.067,.336,.286,.244,pick([linen,'#304c42',rust]),10,6)

def _lounge():
    # Tea and a map on a low table beside the hearth.
    with transform(-9.395,0,-12.854,87):_bench(0,0,0,3.696)
    with transform(-8.017,0,-12.722,13):
        _profile(0,0,[(.024,.44,ink),(.117,.451,walnut),(.196,.247,cedar),
                      (.433,.126,walnut),(.614,.238,bark),(.721,.574,walnut)],10)
        cyl(0,.682,0,.659,.693,.096,oak,14)
        cyl(0,.773,0,.689,.67,.031,brass,14)
        box(.156,.811,-.07,.555,.011,.603,pale)
        for j in (-1,1):
            beam((.172+.258*j,.842,-.396),(.172+.258*j,.842,.273),.046,linen,8)
        for j in range(3):
            x,z=[(-.396,-.146),(-.281,.326),(.053,.463)][j]
            _profile(x,z,[(.804,.077,brass),(.84,.096,brass),(.96,.098,dove),(.981,.119,oak)],8)
            cyl(x,.958,z,.106,.104,.007,ink,8)
        _candle(.258,.813,.031,.243)
    with transform(-8.851,0,-16.079,26):
        _bench(0,0,0,2.475)
    with transform(-8.593,0,-14.627,2):
        box(0,.029,0,2.531,.013,7.51,'#364440')
        box(0,.044,0,2.258,.016,7.237,'#753938')
        for s in (-1,1):box(s*1.141,.049,0,.036,.017,7.284,linen)

def _pendants(x,y,z,r,n):
    with transform(x,y,z):
        for rad,d,h,c in [(r,.014,.062,brass),(r,.122,.046,walnut),(r,-.061,.021,gold)]:
            tube([(rad*cos(j*tau/24),d,rad*sin(j*tau/24)) for j in range(25)],h,c,6)
        for i in range(n):
            a=i*tau/n
            X=r*cos(a); Z=r*sin(a)
            if i%2==0:
                beam((0,1.477,0),(X,.11,Z),.023,brass,4)
            _lantern(X,-.343,Z,.872)
            beam((X,-.147,Z),(X,.176,Z),.033,walnut,5)

def _porch(w,b,h,z,panels,open_air):
    # A pair of curved knees carries each cantilevered bay. Exposed joists,
    # tie beams and shadowed lintels keep the upper gallery legible from below.
    for j in range(panels*2+1):
        x=w*(j/(2*panels)-.5)
        box(x,b+h-.255,z-.498,.191,.24,2.26,walnut)
        if j%2==0:
            for side in [-1,1]:
                if (j==0 and side<0) or (j==2*panels and side>0):continue
                beam((x,b+h-1.71,z-.353),(x+side*1.29,b+h-.297,z-.353),.124,cedar,5)
            tube(bez((x,b+h-1.373,z),(x,b+h-.65,z+.02),
                     (x,b+h-.359,z+.411),(x,b+h-.282,z+.667),7),.114,oak,6)
    if open_air:
        for j in range(panels):
            x=w*((j+.5)/panels-.5)
            if j%2==0:
                beam((x,b+h-.232,z-.99),(x,b+h-1.49,z-.99),.046,brass,5)
                _lantern(x,b+h-1.673,z-.99,1.073)
            if j==panels-1:
                _textile(x+.634,b+.262,z-.142,1.041,h-.533,'#753938')
        _ivy(-w*.32,b+1.096,z+.274,w*.314,1.049,True)
        _ivy(w*.237,b+1.08,z+.259,w*.161,1.74)
    else:
        box(0,b+.352,z+.166,w+.168,.654,.49,ash)
        box(0,b+.711,z+.166,w+.222,.112,.542,dove)

def _hip(y,w,d,h,stretch):
    # A shallow, flared hip over the off-centre summer loggia. Geometric
    # standing seams descend from the short ridge to the scooped eaves.
    def ring(t):
        u=(1-t)**.71
        a=w*.5*(u+(1-u)*stretch); b=d*.5*(u+(1-u)*.022)
        return [(X*a,y+h*t+.264*(1-t)**4,Z*b) for X,Z in ((1,1),(1,-1),(-1,-1),(-1,1))]
    for face in range(4):
        n=16 if face%2==0 else 20
        def p(i,t):
            v=i/n
            a=ring(t)[face-1];b=ring(t)[face]
            X,Y,Z=[x+v*(z-x) for x,z in zip(a,b)]
            return (X,Y-.353*sin(v*pi)*(1-t)**3+.352*t**6*abs(2*v-1)**4,Z)
        for j in range(n):
            a=[p(j,(i/12)**1.48) for i in range(13)]
            b=[p(j+1,(i/12)**1.48) for i in range(13)]
            _strip(a,b,pick(tiles))
            if j%2==0:tube(a,.11 if j==0 else .041,brass if j==0 else seam,5)
            q=a[0];r=b[0]
            quad(q,r,(r[0],r[1]-.326,r[2]),(q[0],q[1]-.326,q[2]),walnut)
            beam(q,r,.058,brass,4)
    a=w*.5*stretch
    tube([(a*(i/8-1),y+h+.352*(i/8-1)**4,0) for i in range(17)],.153,copper,7)
    for s in (-1,1):
        with transform(s*a,y+h+.307,0,90*s):_point(0,0,.97)

def _dormer(x,b,z,w,rise):
    with transform(x,b,z):
        box(0,.612,-.849,w,1.289,1.726,walnut)
        _roof(1.165,w+.508,2.471,rise,False)
        _window(0,.158,.061,w*.632,1.609,2)
        for s in (-1,1):
            beam((s*w/2,0,0),(s*w/2,1.186,0),.074,oak,5)

def _chimney(x,b,z,h):
    with transform(x,b,z):
        box(0,h*.5,0,1.229,h,.903,ash)
        for y,w,d,t,c in [(h-.712,1.411,1.071,.21,dove),(h-.134,1.61,1.127,.241,slate)]:
            box(0,y,0,w,t,d,c)
        for j in [-1,1]:
            r=.219
            cyl(j*.35,h,0,.283,.217,.784,bark,8)
            cyl(j*.35,h+.618,0,.285,.295,.123,walnut,8)
            cyl(j*.35,h+.753,0,r,r,.041,coal,8)

def _gable_lights(y,z,w,h):
    # Chancel openings with carved timber reveals.
    for j in (-1,0,1):
        x=w*.126*j
        _window(x,y+.145,z+.049,w*.109,h*(.424 if j else .605),2)
        for s in (-1,1):
            beam((x+s*w*.061,y,z+.024),(x+s*w*.061,y+h*.389,z+.027),.043,cane,4)
    box(0,y+.052,z+.112,w*.463,.146,.351,walnut)

def _readers_bay(x,y,z,w,h,style):
    # Grouped vertical casements recessed several metres behind the arcade.
    if style==0:
        for i in range(max(8,round(w*3))):
            n=max(8,round(w*3))
            box(x+w*((i+.5)/n-.5),y+h*.5,z,w/n-.008,h,.053,pick(aged))
    else:
        box(x,y+h*.5,z-.12,w-.005,h,.253,dove)
    count=3 if style==0 else 2
    for j in range(count):
        q=(j-(count-1)*.5)*.221*w
        _window(x+q,y+1.278,z+.073,w*.195,h*(.591-.032*abs(q)),0)
        box(x+q,y+2.317,z+.108,.048,2.156,.054,walnut)
        box(x+q,y+2.582,z+.108,w*.196,.046,.083,walnut)
    if style==1:
        for side in (-1,1):
            X=x+.325*w*side
            box(X,y+2.349,z+.144,.173*w,2.191,.095,bark)
            for k in range(8):
                box(X,y+1.418+.247*k,z+.214,.164*w,.061,.079,oak)
    box(x,y+1.178,z+.173,.852*w,.153,.47,ink)
    box(x+w*.48,y+h*.5,z+.082,.17,h,.199,bark)

def _leadwork(x,b,z,w,h):
    # Slight colour variations in the individual leaded panes replace the
    # opaque, unbroken colour of a single large window.
    n=max(3,round(h/.625))
    r=.47*w
    def p(u,t):return x+u*r,b+t*h/n,z+.014
    for k in range(n):
        for s in (-1,1):
            A=p(0,k);B=p(s,k+.5);C=p(0,k+1)
            tri(A,B,C,pick(leaded))
            tri(A,B,p(s,k),pick(glass))
            tri(C,B,p(s,k+1),pick(glass))
            tube([A,B,C],.018,ink,3)

def _sprigs(x,y,z,k=1):
    with transform(x,y,z,0,k):
        _profile(0,0,[(0,.16,slate),(.083,.153,brass),(.178,.244,dusk),
                  (.363,.215,dusk),(.433,.142,copper),(.456,.161,brass)],11)
        cyl(0,.426,0,.119,.133,.013,ink,9)
        for j in range(10):
            a=j*2.4;d=U(.232,.651);h=U(.232,.871)
            B=(d*cos(a),.515+h,d*sin(a))
            path=bez((0,.42,0),(0,.61+h*.814,0),(.7*d*cos(a),.631+h,.7*d*sin(a)),B,7)
            tube(path,.011,vine[0],4)
            for i in range(2,8):
                X,Y,Z=path[i];q=.137*(1-(i/9)**2)
                for s in (-1,1):
                    A=(X+q*cos(a+s),Y+U(.032,.093),Z+q*sin(a+s))
                    B=(X+q*1.514*cos(a+s),Y+.117,Z+q*1.514*sin(a+s))
                    quad((X,Y,Z),(A[0]+.044,A[1],A[2]),B,(A[0]-.042,A[1]-.041,A[2]),pick(vine))

def _reading_light(x,y,z):
    with transform(x,y,z):
        _profile(0,0,[(0,.16,walnut),(.056,.154,brass),(.103,.093,cane),(.191,.036,brass),
                  (.451,.025,brass),(.488,.135,oak),(.503,.161,brass)],10)
        _candle(0,.504,0,.303)

def _archive_details():
    # A carved upper gallery, scroll cabinet, reading lights and drying herbs.
    for s in (-1,1):
        with transform(s*7.771,0,-23.425):
            if s==-1:
                for i in (-1,1):
                    _textile(i*2.047,1.227,.026,.924,4.862,wine)
                _sprigs(-2.103,.018,1.543,1.057)
            else:
                _ivy(-1.479,5.177,.655,1.032,1.04)
    _reading_light(.786,4.846,-23.199)
    _sprigs(-3.652,4.374,-23.152,.914)
    for j in (-2.387,.987,3.94):
        box(j,5.023,-23.696,.11,1.112,.204,walnut)
    box(.009,5.112,-23.683,9.219,.093,.211,bark)
    # A lattice of curved, blind timber braces follows the line of the rafters.
    for side in (-1,1):
        with transform(side*2.936,0,-23.387):
            tube(bez((side*1.606,5.098,0),(side*1.338,6.713,.191),
                     (side*.938,7.213,.101),(-side*1.935,8.538,0),9),.093,oak,6)
    for side in (-1,1):
        with transform(7.767*side,0,-8.027):
            _ivy(1.142*side,6.234,.093,2.247,2.56,True)
            _ivy(1.674*side,6.195,.154,1.177,1.073)
        if side<0:
            _sprigs(-8.547,.02,-9.367,1.798)
        else:
            _sprigs(9.136,.02,-9.487,1.498)
            _sprigs(8.36,.02,-9.63,.93)

def _rainwater(w,d,y,b):
    # Jointed copper downpipe, straps, collector and a small rain garden.
    x=w*.5-.163
    z=d*.5+.357
    tube([(x,y+.074,z+.59),(x,y-.326,z+.63),(x,y-1.083,z),
          (x,b+.61,z),(x,b+.181,z+.487)],.104,copper,8)
    for k in range(5):
        Y=b+.891+(y-b-2.273)*k/4
        cyl(x,Y,z,.124,.124,.083,brass,8)
        beam((x,Y,z),(x,Y,z-.498),.041,brass,4)
    with transform(x,y-.459,z+.615):
        _profile(0,0,[(.026,.127,copper),(.401,.344,seam),(.554,.362,brass)],8)
    _ivy(x-.441,y-.123,z+.071,1.812,3.26)
