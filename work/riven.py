"""Imladris: the west garden, twin terraces and the library approach."""
from geo import *
import trees
ash='#c6bfb1';chalk='#e4ddc9';worn='#948b7c';deep='#746258'
brass='#c19451';birch='#efe0bc';copper='#446665';bright='#fff3b4';gold='#deb362'
rng=random.Random(265);U=rng.uniform
def ring(x,y,z,r,k,w,col,n=60):
    for i,(a,b) in enumerate(circle(n)):
        c,d=circle(n)[i-1]
        quad((x+c*r,y,z+d*r),(x+a*r,y,z+b*r),(x+a*k,y+w,z+b*k),(x+c*k,y+w,z+d*k),col)
def rosette(x,y,z,r,N):
    for k in [1,.95,.69,.21]:
        ring(x,y,z,k*r,(k-.017)*r,0,brass,72)
    for j in range(N):
        a=j*tau/N
        with transform(x,y+.002,z,degrees(a)):
            t=(.785 if j%2 else .94)*r
            for s in (-1,1):
                tri((0,0,r*.073),(s*r*.067,.006,r*.38),(0,.007,t),brass if s==1 else '#885431')
                arc=bez((.03,0,t),(.091*r,0,.59*r),(.26*r,0,.37*r),(.048*r,0,.233*r),10)
                tube([(s*a,b,c) for a,b,c in arc],.009,brass,4)
    cyl(x,y,z,r*.08,r*.073,.034,gold,16)
def light(x,y,z,h):
    with transform(x,y,z,0,h):
        for b,t,r,R,c in [(0,.04,.163,.168,worn),(.04,.073,.137,.118,brass),(.073,.17,.108,.058,deep),(.17,.61,.05,.02,brass),(.61,.635,.057,.052,brass),(.635,.86,.023,.015,deep),(.86,.90,.032,.115,brass),(.9,.915,.117,.132,gold)]:
            cyl(0,b,0,r,R,t-b,c,10)
        for a,b in circle(5):
            branch=bez((0,.36,0),(.19*a,.67,.19*b),(.05*a,.79,.05*b),(.143*a,.91,.143*b),11)
            top=bez(branch[-1],(.18*a,1.03,.18*b),(.03*a,1.1,.03*b),(0,1.2,0),8)
            tube(branch+top[1:],.008,brass,5)
        ell(0,1,0,.079,.134,.079,bright,12,8)
        cyl(0,1.165,0,.028,0,.105,gold,7)
def facade(x,z,w,y,angle,n):
    with transform(x,0,z,angle):
        for j in range(n):
            with transform((j+.5-n/2)*w/n,0,.009):
                r=w/n*.403
                H=y-1.53-r*1.36
                for i in range(14):
                    def pt(k,s,d):
                        return r*s*cos(pi*k/14),H+1.36*r*s*sin(pi*k/14),d
                    tri(pt(i,1,0),pt(i+1,1,0),(0,H,0),'#323a3e')
                    for F,d,col in [(1,.04,ash),(1.085,.101,deep),(1.12,.116,chalk)]:
                        quad(pt(i,F,d),pt(i+1,F,d),pt(i+1,F+.063,d),pt(i,F+.063,d),col)
                box(0,(H-1)/2,.019,2*r,H+1,.04,'#3d4342')
                for side in [-1,1]:
                    cyl(side*1.11*r,-.6,.102,.205,.133,H+.6,chalk,8)
                    box(side*1.11*r,H,.1,.494,.228,.416,worn)
                    box(side*1.19*r,y-.92,0,.252,1.43,.45,worn)
def base(x,z,w,d,y,front,n):
    box(x,(y-2)/2,z,w,y+2,d,worn)
    box(x,y-.66,z,w+.29,.285,d+.29,deep)
    box(x,y-.33,z,w+.48,.35,d+.48,ash)
    box(x,y-.079,z,w+.64,.158,d+.64,chalk)
    facade(x,z+d*.5*front,w,y,0 if front==1 else 180,n)
def parapet(x,z,X,Z,y):
    d=hypot(X-x,Z-z);n=ceil(d/1.9)
    with transform((x+X)*.5,y,(z+Z)*.5,degrees(atan2(z-Z,X-x))):
        for h,w,k,c in [(.081,.162,.392,worn),(.189,.062,.362,chalk),(.99,.094,.283,ash),(1.058,.037,.292,brass)]:
            box(0,h,0,d,w,k,c)
        for j in range(n+1):
            x=(j/n-.5)*d
            cyl(x,.19,0,.142,.078,.74,ash,8)
            cyl(x,.914,0,.111,.17,.124,worn,8)
            if j%3==0:
                ell(x,1.11,0,.117,.185,.117,brass,8,5)
            if j:
                b=d/n
                for s in [-1,1]:
                    X=x-b*.5
                    tube(bez((X,.205,0),(X+s*.11,.67,0),(X+s*b*.46,.64,0),(X+s*b*.46,.965,0),9),.044,brass,6)
                    tube(bez((X,.947,0),(X+s*b*.13,.61,0),(X+s*b*.24,.32,0),(X+s*b*.5,.21,0),8),.045,worn,5)
def tome():
    with transform(0,12.6,-21.67):
        for y,r,t,h,c in [(0,.79,.81,.1,deep),(.1,.69,.45,.23,brass),(.33,.42,.32,.36,worn),(.69,.32,.61,.29,ash),(.98,.69,.73,.095,gold)]:
            cyl(0,y,0,r,t,h,c,10)
        box(0,1.081,0,1.93,.139,1.24,'#60402b')
        # Inclined walnut lectern and leather-covered boards under the folios.
        for width,depth,y,dz,col in [(.882,.564,1.154,.088,'#543622'),(.859,.531,1.174,.088,'#6d3725')]:
            for s in (-1,1):
                X=s*width
                quad((X,1.139,-depth),(X,1.139,depth),(X,y,depth),(X,y+dz,-depth),col)
                z=s*depth; Y=y+dz*(1-s)*.5
                quad((-width,1.137,z),(width,1.137,z),(width,Y,z),(-width,Y,z),col)
            quad((-width,y,depth),(width,y,depth),(width,y+dz,-depth),(-width,y+dz,-depth),col)
        for s in (-1,1):
            beam((s*.864,1.183,.548),(s*.864,1.264,-.542),.019,brass,6)
        for side in [-1,1]:
            x=side*.92
            beam((x,1.151,-.6),(x,1.151,.6),.035,gold)
            def page(a,b,i=0):
                return (side*a*.82,1.169+.116*sin(pi*a*.79)+.094*(1-b)+i,b-.5)
            for h,c in [(-.013,'#754022'),(.017,'#bda572'),(.036,'#b18c57'),(.042,'#fff1d1')]:
                for j in range(12):
                    a,b=j/12,(j+1)/12
                    quad(page(a,0,h),page(b,0,h),page(b,1,h),page(a,1,h),c)
            # Slightly uneven page edges follow the arch of the open book.
            def edge(a,b,t):
                x,y,z=page(a,b,.042)
                return x,y*t+(1-t)*(1.173+.088*(1-b)),z
            for j in range(9):
                c=['#af8553','#dabd85','#d1b57f','#c9ab72'][j%4]
                for b in (0,1):
                    for k in range(12):
                        v=k/12; V=(k+1)/12
                        quad(edge(v,b,j/9),edge(V,b,j/9),edge(V,b,(j+1)/9),edge(v,b,(j+1)/9),c)
                quad(edge(1,0,j/9),edge(1,1,j/9),edge(1,1,(j+1)/9),edge(1,0,(j+1)/9),c)
            for j in range(12):
                for k in range(5):
                    a=.128+k*.154
                    if j in (0,1) and k==0:continue
                    b=a+U(.071,.142)
                    q=.13+j*.064
                    for t in range(7):
                        X=a+(b-a)*t/7
                        s=U(.007,.022)
                        beam(page(X,q,.048),page(X+.014,q-s,.048),.0037,'#664335',4)
            for a in (.06,.935):tube([page(a,b,.049) for b in (.045,.95)],.006,brass)
        for i in range(13):
            a=i*tau/13
            ell(cos(a)*.54,1.025,sin(a)*.53,.033,.046,.033,bright,6,4)
def planters():
    for x,z,r in [(-9.8,4,2.25),(10.,5.6,1.81),(-8.,50.,2.01),(8.,49.,2.01),(-12.9,60.,1.9),(12.9,60.,1.9)]:
        y=8.6
        for b,u,d,c in [(0,1.11,.17,worn),(.17,1.,.33,ash),(.5,1.053,.123,brass)]:
            cyl(x,y+b,z,r*u,r*(u+.012),d,c,20)
        cyl(x,y+.617,z,r*.91,r*.91,.043,'#38433b',20)
        for j in range(8):
            a=j*tau/8
            ell(x+r*cos(a)*1.021,8.968,z+r*sin(a)*1.021,.069,.132,.067,brass,6,4)
COURT_GROVE=[(-9.8,4,11.84,2.25),(10.,5.6,9.91,1.81),(-8.,50.,10.38,2.01),
             (8.,49.,8.33,2.01),(-12.9,60.,12.07,1.9),(12.9,60.,13.27,1.9)]

def grove():
    for x,z,h,r in COURT_GROVE:
        trees.tree(x,9.2,z,h,x<0 or z==49,True)

def undergrowth():
    import river_bridge as rb
    rnd=random.Random(6121)
    u=rnd.uniform
    with group('Garden_CourtyardHerbs'):
        for x,z,h,r in COURT_GROVE:
            for j in range(33):
                a=j*2.399;d=r*u(.26,.83)
                X=x+d*cos(a);Z=z+d*sin(a)
                t=u(.231,.614)*(1+.265*sin(3*a))
                for k in range(7):
                    e=k*2.399+a
                    rb.leaf(X,9.213,Z,e,.343*u(.651,1.072),t*u(.38,1.14),
                            u(.041,.084),rnd.choice(['#43482c','#686c35','#576030','#476340']))
            for j in range(4):
                a=u(0,tau)
                X=x+.621*r*cos(a);Z=z+.62*r*sin(a)
                col=rnd.choice(['#ab734d','#a69a6e','#865150','#a57965','#dac491'])
                for k in range(6):
                    xx=X+u(-.262,.26);zz=Z+u(-.252,.257)
                    b=9.243+u(.296,.635)
                    beam((X,9.221,Z),(xx,b,zz),.014,'#73804d',3)
                    for m in range(5):
                        rb.leaf(xx,b,zz,m*tau/5,.082,.016,.043,col)

def create():
    import valley_land,river_bridge,valley_houses
    valley_land.build()
    river_bridge.build()
    valley_houses.build()
    with group('Stone_Field'):
        base(0,55,34,18,8.6,-1,9)
        base(0,2,32,20,8.6,1,9)
        base(0,-16.12,22,16.28,12.6,1,7)
        for i in range(24):
            y=8.6+(i+1)/6
            z=3-(i+.5)*11/24
            box(0,(y+8.4)/2,z,8.2,y-8.4,11/24+.005,tint(ash,U(.91,1.015)))
            box(0,y-.03,z+.194,8.28,.07,.127,chalk)
            for side in (-1,1):
                box(4.06*side,(y+8.76)/2,z,.37,y-7.82,11/24+.019,worn)
        for side in (-1,1):
            for h,r,c in [(9.12,.31,ash),(9.37,.11,brass)]:
                beam((4.01*side,h,3),(4.01*side,h+4,-8),r,c,9)
            parapet(3.25*side,46,16.93*side,46,8.6)
            parapet(3.24*side,12,16*side,12,8.6)
            parapet(15.94*side,12,15.94*side,-6,8.6)
            parapet(16.95*side,46,16.95*side,64,8.6)
            light(4.29*side,8.61,3.18,2.34)
        planters()
        tome()
        light(-2.89,8.6+2.2*sin(pi*15.5/34),27.5,2.23)
        light(-7.26,8.6,5.08,2.17)
        light(2.85,12.61,-9.56,2.06)
    with group('Gold_Mosaic'):
        rosette(0,8.614,6.93,3.27,10)
        ring(0,8.614,53.72,3.57,3.632,0,deep)
        for side in [-1,1]:
            box(side*3.15,8.613,53,.049,.013,14,brass)
            box(side*3.15,8.613,7.49,.049,.013,9,brass)
    with group('Leaf_Goldwood'):grove()
    undergrowth()
    wet_banks()
    leaf_drift()

def wet_banks():
    """Split ribs either side of the two occupied ledges. The wet central
    spillway has a recessed, dark face, with no bare thread of floating floor."""
    import valley_land as v
    rnd=random.Random(77411)
    u=rnd.uniform
    rooting=[]
    with group('Rock_Millrace'):
        for X,Y,Z,w in [(-28,11,6.1,4.6),(34,14,6.2,8.4)]:
            for s in (-1,1):
                a=X+s*(w*.5+.79)
                for j in range(6):
                    x=a+s*j*.553
                    d=Z+(.448 if j<2 else .961)+u(.03,.75)
                    ht=Y-u(-.176,1.18)
                    rx=u(.98,1.488)
                    q=v._crag(rnd,x,-.24,d,rx,u(1.134,1.621),ht,True)
                    if j in (1,2,4):rooting.append(q)
                    for k in range(3):
                        q=v._crag(rnd,x+u(-.43,.31),-.41,d+u(1.087,2.011),
                                  u(.47,1.073),u(.51,1.243),ht*u(.436,.919),True)
                        if k==2:rooting.append(q)
            # Stone throat behind the flowing sheet.
            for j in range(8):
                x=X+w*(j/7-.5)
                v._crag(rnd,x,-.28,Z-.657,w*.188,.717,Y-.469,True)
            for j in range(6):
                x=X+(j-2.5)*.165*w
                box(x,Y-.481,Z-.372,w*.163,.723,.649,'#626b61')
        # End the straight garden retaining walls in outcrops at water level.
        for x,z,r,h in [(-15.1,12.41,2.56,7.62),(-13.14,13.17,1.61,5.75),
                        (14.95,12.41,1.51,6.38),(16.33,12.69,1.97,7.29),
                        (-11.72,45.72,2.813,4.98),(15.39,45.146,2.191,7.273)]:
            for j in range(8):
                a=u(0,tau); k=u(.437,1.04)
                q=v._crag(rnd,x+.55*r*cos(a),-.347,z+.41*r*sin(a),
                          r*k,.891*r*k,h*u(.287,1),True)
                if j%3==0:rooting.append(q)
    with group('Garden_RockHarebells'):
        import river_bridge as rb
        for X,Y,Z in rooting:
            for j in range(8):
                a=u(0,tau);k=u(.202,.715)
                for l in range(3):
                    b=a+u(-.65,.65)
                    rb.leaf(X,Y-.18,Z,b,k,u(.163,.477),.142,rnd.choice(['#485338','#536341','#7e7d4b','#576347']))
            for j in range(rnd.randrange(1,5)):
                x=X+u(-.3,.3); d=u(.722,2.213)
                arc=bez((X,Y-.086,Z),(x,Y+.213,Z+1.263),(x+.068,Y-d*.38,Z+1.002),
                        (x-.16,Y-d,Z+1.221),11)
                tube(arc,.024,'#364635',3)
                for k,(a,b,c) in enumerate(arc):
                    rb.leaf(a,b,c,k*2.41,.197,u(-.151,.02),.117,rnd.choice(['#536237','#778141','#384934']))

def leaf_drift():
    import river_bridge as rb
    rnd=random.Random(794381)
    u=rnd.uniform
    # Broken pockets of windblown leaves, predominantly caught on the kerbs.
    with group('Garden_RiverLitter'):
        for x,z,n in [(-2.529,44.1,57),(2.496,45.53,24),(-2.59,39.413,17),
                      (2.61,16.459,34),(-2.571,12.74,18),(2.26,11.1,13),
                      (6.842,6.371,49),(-7.18,3.03,36),(-5.13,9.83,17),
                      (6.335,49.236,33),(-6.419,49.891,48),(2.974,52.87,12)]:
            for j in range(n):
                a=x+u(-1,1)*u(.264,1.413)
                b=z+u(-1,1)*u(.664,1.877)
                if 12<b<46 and abs(a)>2.847:continue
                theta=u(0,tau);r=u(.038,.124)
                c=rnd.choice(['#a46c2b','#aa7929','#976335','#804423','#bc8841','#886436','#d9a538'])
                def p(l,k,h):
                    X=a+r*(l*cos(theta)-k*sin(theta))
                    Z=b+r*(l*sin(theta)+k*cos(theta))
                    return X,(rb.h(Z) if 12<Z<46 else 8.6)+h,Z
                center=p(-.067,.06,.024)
                ring=[p(-.72,.0,.011),p(-.15,.317,.017),p(.031,.48,.01),
                      p(.687,.211,.013),p(1.,0,.029),p(.192,-.331,.014),p(-.136,-.381,.017)]
                for i in range(len(ring)):
                    tri(center,ring[i-1],ring[i],tint(c,u(.812,1.031)))
