"""The tower of the meridian. Four fluted rock spines grow from a single base.
Y is elevation in metres. The great stair approaches from positive Z.
"""
from math import pi,tau,sin,cos
from random import Random
from geo import transform, group, groups, box, quad, tri, tube, beam, cyl, ell, circle, bez, np

# The upper cut faces are bluer where the stone cleaves across the bedding.
R=Random(4201)
b0='#2d3039'; b1='#303541'; b2='#363c49'; b3='#424957'; b4='#494f59'; b5='#34333d'
seam='#222633'; shadow='#282b36'
rock=[b0,b1,b2,b3,b4,b5]
nickel='#9099a4'; silver='#bcc5ce'; pewter='#646e7e'
bronze='#b58b59'
azure=['#648fae','#76a9bd','#96b7d5','#577993','#bed3dd','#486082']
fire=['#d69658','#913f25','#885238','#c47843']
ice='#cee8f8'; ember='#ffc375'; darkglass='#344961'
W=11.25
SPRING=23.8

def _strip(A,B,c):
    for i in range(1,len(A)):quad(A[i-1],A[i],B[i],B[i-1],c)

def _arc(w,b,t,z,n=10):
    # Half a pointed voussoir, parameterised from the impost up to the crown.
    h=t-b
    return bez((w,b,z),(w,b+h*.365,z),(w*.72,t-h*.347,z),(0,t,z),n)

def _diamond(x,y,z,w,h,d,c):
    ring=[(x-w,y,z),(x,y+h,z),(x+w,y,z),(x,y-h,z)]
    for i in range(4):tri(ring[i-1],ring[i],(x,y,z+d),c)

def _medallion(x,y,z,r,glowing=True):
    """Two intersecting rings and a double star, in leaded glass."""
    with transform(x,y,z,0,r):
        def at(a,r,d=0):return (r*cos(a),r*sin(a),d)
        for i in range(64):
            a=i*tau/64;b=a+tau/64
            tri((0,0,0),at(a,1),at(b,1),darkglass)
            for q,s,h,j,c in [(1.11,1.048,-.038,.078,b3),(1.048,1.023,.078,.089,nickel),
                              (1.023,.954,.089,.053,b1),(.954,.93,.053,.023,silver),
                              (.749,.765,.053,.053,pewter),(.384,.416,.059,.059,nickel),
                              (.216,.24,.074,.074,bronze)]:
                quad(at(a,q,h),at(b,q,h),at(b,s,j),at(a,s,j),c)
        for i in range(16):
            a=i*tau/16
            def ray(q,s,d):
                return (q*cos(a)-s*sin(a),q*sin(a)+s*cos(a),d)
            for sign in [-1,1]:
                points=bez(ray(.226,0,.052),ray(.593,.155*sign,.05),
                           ray(.746,.192*sign,.05),ray(.937,0,.047),8)
                tube(points,.0108,silver if i%2==0 else pewter,5)
                for j in range(1,len(points)):
                    tri(points[j-1],points[j],ray(.619,0,.022),azure[(i+j//4)%6] if glowing else b4)
                tri(ray(.409,.004,.065),ray(.687,.042*sign,.064),ray(.881,0,.061),
                    ice if glowing and i%2==0 else bronze)
            tube([ray(.231,0,.066),ray(.379,.061,.077),ray(.594,0,.086),
                  ray(.379,-.061,.077),ray(.231,0,.066)],.01,b3,4)
            tri(at(a-.12,.132,.101),at(a,.39 if i%2==0 else .25,.107),at(a+.12,.132,.101),silver)
        ell(0,0,.108,.112,.112,.074,ice if glowing else nickel,12,6)

def _lancet(x,b,z,w,h,style=1,warm=False):
    """A deep bezel, timberless mullions and lozenge-shaped traceries."""
    r=.5*w
    spring=b+h-min(r*1.89,h*.362)
    tip=b+h
    color=fire if warm else azure
    with transform(x,0,z):
        for s in [-1,1]:
            line=_arc(r,spring,tip,.006,9)
            q=[(s*X,Y,Z) for X,Y,Z in line]
            # Straight lower panels split at the transoms.
            for i in range(5):
                lo=b+(spring-b)*i/5;hi=lo+(spring-b)/5
                quad((0,lo,0),(s*r,lo,0),(s*r,hi,0),(0,hi,0),R.choice(color))
            for i in range(1,len(q)):
                tri((0,spring,0),q[i-1],q[i],R.choice(color))
            q.insert(0,(s*r,b,.006))
            tube(q,min(.127,w*.077),b4,6)
            if style:
                tube([(X*.951,Y,.065) for X,Y,Z in q],min(.031,.023*w),nickel,4)
                tube([(s*r,b+.11,0),(s*r*.69,b-.145,.173),(0,b-.344,.114)],.065,b3,4)
                for k in range(5):
                    a=b+(spring-b)*k/5; d=(spring-b)*.2
                    tube([(0,a,.032),(s*r*.673,a+d*.5,.047),(0,a+d,.032)],
                         .019 if style==1 else .032,pewter,4)
                tube(bez((s*r*.89,spring,.054),(s*r*.51,spring+.04,.057),
                         (s*r*.15,tip-.38,.071),(0,tip-.05,.078),6),.033,silver,4)
            if style>1:
                tube([(s*r*.67,b,.084),(s*r*.67,spring,.084),(0,tip-.34,.08)],.054,b2,5)
                for k in range(1,5):
                    a=b+(spring-b)*k/5
                    beam((s*r,a,.033),(0,a,.033),.034,b3,5)
        if style:
            beam((0,b,.058),(0,tip,.058),.047 if style==1 else .071,b1,6)
            _diamond(0,tip-(tip-spring)*.64,.105,w*.117,w*.208,.057,ember if warm else ice)
        box(0,b-.047,0,w+.236,.13,.36,b3)
        if style>1:
            for k in range(1,5):
                _diamond(0,b+(spring-b)*k/5,.087,r*.206,r*.276,.064,bronze)

def _pier(x,z,b,h,r):
    """A bundle of cut polygonal reeds under tall staggered capitals."""
    with transform(x,b,z):
        rows=[(0,1.09),(.211,1.09),(.356,.951),(.427,.932),(.465,1.007),(.58,1.007),
              (.723,.869),(1.522,.807),(1.854,.677),(h-2.44,.627),(h-1.55,.83),
              (h-1.235,.96),(h-1.02,.931),(h-.927,.986),(h-.808,.986),(h,1.27)]
        for j,(Y,Q) in enumerate(rows):
            ring=[(Q*r*c,Y,Q*r*s) for c,s in circle(12)]
            if j:
                for k in range(12):
                    quad(prev[k-1],prev[k],ring[k],ring[k-1],nickel if j in (4,13) else rock[(k+j)%4])
            prev=ring
        for k,(c,s) in enumerate(circle(8)):
            p=[(c*r*q,y,s*r*q) for y,q in rows[6:12]]
            tube(p,.137*r,b4,5)
            tube([(X*1.161,Y,Z*1.161) for X,Y,Z in p],.033*r,nickel,4)

def _arcade(x,z,b,sp,tip,w,deep=True):
    with transform(x,0,z):
        n=13 if deep else 9
        for s in [-1,1]:
            old=None
            levels=[(0,0,.046,b1),(.088,.073,.19,pewter),(.146,.117,.211,silver),
                    (.312,.253,.116,b3),(.392,.32,.081,b1),(.42,.36,-.028,b0)]
            if not deep:levels=levels[:3]+[(.229,.146,-.053,b2)]
            for a,u,d,c in levels:
                arc=[(s*X,Y,Z) for X,Y,Z in _arc(.5*w+a,sp,tip+u,d,n)]
                arc.insert(0,(s*(.5*w+a),b,d))
                if old:_strip(old,arc,c)
                old=arc
            if deep:
                for j in (2,5,8,11):
                    A=old[j];B=old[j+1]
                    beam((A[0],A[1],.012),(B[0],B[1],.012),.069,nickel,4)

def _door():
    # Through-opening, with actual curved soffit between the exterior and chamber.
    for side in [-1,1]:
        r=5.65
        a=side*r
        q=_arc(r,SPRING,31.28,13,24)
        for z in (W,13):
            quad((a,12,z),(side*13,12,z),(side*13,34,z),(a,34,z),b2)
            for j in range(1,len(q)):
                X,Y,_=q[j-1]; Q,H,_=q[j]
                quad((side*X,Y,z),(side*Q,H,z),(side*Q,34,z),(side*X,34,z),b1)
        near=[(side*x,y,13) for x,y,z in q]
        near.insert(0,(a,12,13))
        _strip(near,[(x,y,W) for x,y,z in near],b3)
        # Archivolts rise in stages from the edges of the flight.
        prev=near
        for j,(add,up,Z,c) in enumerate([(.08,.085,13.142,b4),(.17,.18,13.171,nickel),
                          (.31,.39,13.32,b1),(.54,.67,13.455,b3),(.67,.81,13.33,shadow),
                          (.812,1.04,13.672,b4),(.905,1.139,13.734,silver),
                          (1.104,1.365,13.561,b0),(1.412,1.781,13.953,b2),
                          (1.55,1.86,14.055,pewter),(1.681,1.996,14.06,b4),
                          (1.79,2.069,13.211,b1),(1.911,2.16,12.987,b2)]):
            line=[(side*x,y,z) for x,y,z in _arc(r+add,SPRING,31.28+up,Z,24)]
            line.insert(0,(side*(r+add),12,Z))
            _strip(prev,line,c)
            if j in (3,5,8,10):
                tube(line,.098 if j%2 else .142,b4 if j%2 else b3,7)
            prev=line
        for j in range(1,23):
            a0=prev[j]; a1=prev[j+1]
            if j%3==0:continue
            beam((a0[0]*.953,a0[1]-.39,13.594),(a0[0],a0[1],13.173),.062,nickel,5)
        for j in range(3):
            _pier(side*(6.05+.59*j),13.271+.269*j,11.972,11.891,.337+.055*j)
        for i in range(19):
            X=side*6.394
            _diamond(X,13.167+.496*i,13.688,.137,.231,.04,bronze if i%4==0 else pewter)
        for j in range(3):
            z=11.56+.51*j
            arc=[(a,12,z)]+[(side*x,y,z) for x,y,_ in q]
            tube(arc,.061,pewter,5)
    _diamond(0,32.964,14.176,.673,1.641,.282,b4)
    _diamond(0,32.972,14.464,.349,1.018,.173,silver)
    _diamond(0,32.982,14.629,.122,.573,.093,ice)
    with transform(0,0,W,180):
        _arcade(0,0,12,SPRING,31.28,11.30,True)
    for i in [-1,1]:
        _lancet(i*8.79,14.07,13.031,1.864,11.5,2,True)
        _arcade(i*8.79,13.018,12.19,23.7,28.36,2.487,True)


def _pavement():
    # Continuous stone substrate, with shallow brass and nickel inlay.
    box(0,11.726,0,26,.52,26,b0)
    n=16
    for k in range(n):
        for j in range(n):
            x=((k+.5)/n-.5)*26; z=((j+.5)/n-.5)*26
            box(x,11.97,z,26/n-.012,.06,26/n-.012,R.choice([b2,b3,b4]))
    for side in (-1,1):
        for x in (4.841,4.94,5.311):
            box(side*x,12.008,0,.052,.009,22.33,silver if x==4.94 else pewter)
    with transform(0,12.015,-5.50):
        def p(a,r,d=0):return (cos(a)*r,d,sin(a)*r)
        for i in range(128):
            a=i*tau/128; b=a+tau/128
            for r,w,c in [(1.36,.092,bronze),(2.707,.047,nickel),(2.876,.037,silver),
                          (3.47,.084,pewter),(3.61,.037,bronze),(4.22,.063,nickel)]:
                quad(p(a,r),p(a,r+w),p(b,r+w),p(b,r),c)
            if i%4==0:
                for s in [-1,1]:
                    tri(p(a,1.496),p(a+.092*s,1.767),p(a,2.662 if i%8==0 else 2.191),
                        silver if s>0 else pewter)
                    tri(p(a,3.717),p(a+.073*s,3.834),p(a,4.138),
                        bronze if s>0 else nickel)
            if i%2==0:
                quad(p(a-.012,2.977),p(a+.012,2.977),p(a+.009,3.42 if i%8==0 else 3.211),
                     p(a-.009,3.42 if i%8==0 else 3.211),nickel)
    for i in range(4):
        with transform(0,12.01,0,90*i):
            for j in range(-6,7):
                x=1.51*j
                for s in (-1,1):
                    tri((x,0,10.125),(x+s*.242,0,10.421),(x,0,10.716),pewter)
            box(0,0,9.98,20,.008,.044,bronze)

def _chamber():
    _pavement()
    for rot in (0,90,270):
        with transform(0,0,0,rot):
            # Looking out from the dais. Maximum projection of the back wall at
            # walking height is 0.61 m, leaving the furnishings their own space.
            for q,h,d,c in [(12.335,.671,.425,b3),(12.694,.069,.423,nickel),
                             (13.034,.127,.287,b4),(18.632,.186,.297,b3),
                             (31.622,.329,.556,b3),(31.857,.079,.59,nickel),
                             (32.188,.52,.459,b2),(33.38,.068,.553,pewter)]:
                box(0,q,-W+d*.5,22.52,h,d,c)
            for k in range(-2,3):
                if rot==0 and abs(k)<2:continue
                _pier(4.555*k,-11.211,12,20,.432 if rot==0 else .819)
            if rot==0:
                _medallion(0,24.349,-10.966,4.549)
                for side in (-1,1):
                    x=side*7.063
                    _arcade(x,-10.983,12.203,27.07,31.17,4.073)
                    for i in [-1,1]:
                        _lancet(x+.787*i,14.14,-11.206,1.277,12.935,2)
                    _medallion(x,28.289,-10.973,.889)
                for j in range(-2,3):
                    _lancet(1.542*j,13.531,-11.221,1.141,4.825,2)
            else:
                for i in range(4):
                    x=(i-1.5)*4.555
                    _arcade(x,-10.926,12.228,26.733,31.3,3.8)
                    for side in (-1,1):
                        _lancet(x+.806*side,18.992,-11.199,1.478,8.337,2)
                    _medallion(x,28.843,-11.093,.863)
                    for k in range(3):
                        _lancet(x+(k-1)*.965,14.531,-11.194,.671,3.688,0,True)
            for side in (-1,1):
                _pier(side*10.48,-10.988,12,21,.523 if rot else .412)
    # Glasswork of the upper dome. Each of the four sectors springs from a
    # straight wall and converges at a single pendent boss, without a flat cap.
    for rot in (0,90,180,270):
        with transform(0,0,0,rot):
            def roof(u,v):
                return (W*u*(1-v),33.481+6.512*v**.629+1.454*(1-u*u)*(1-v),W*(1-v))
            for i in range(8):
                u=i*.25-1;w=u+.25
                p=[roof(u,t/12) for t in range(12)];q=[roof(w,t/12) for t in range(12)]
                _strip(p,q,b1 if i%2 else b2)
                tri(p[-1],q[-1],roof(u,1),b1)
                quad(p[0],q[0],(W*w,32.91,W),(W*u,32.91,W),b3)
                path=[(x,y-.146,z) for x,y,z in p]+[(0,39.847,0)]
                tube(path,.19 if i%2==0 else .071,b4,7)
                if i%2==0:tube([(x,y-.163,z) for x,y,z in path],.035,nickel,5)
            for k in range(5):
                x=(k-2)*4.555
                path=bez((x,32.253,11.011),(x,35.66,9.96),(x*.599,37.111,4.28),
                         (0,39.744,0),13)
                tube(path,.279,b3,7)
                tube([(x,y-.218,z-.124) for x,y,z in path],.06,silver,5)
            for i in range(3):
                x=6.11*(i-1)
                for s in [-1,1]:
                    arc=[(x+s*X,Y,10.884) for X,Y,Z in _arc(3.061,31.711,34.323,0)]
                    tube(arc,.131,pewter,5)
    cyl(0,38.887,0,.369,2.052,1.036,b4,16)
    ell(0,38.785,0,.439,.414,.439,ice,12,8)

def _spine(path,flutes=8,accent=True):
    """Polygonal shaft swept on a curved axis. Fluting is cut into its profile."""
    n=flutes*4
    profile=[1,.82,.763,.827]
    rings=[]
    for j,(x,y,z,rx,rz) in enumerate(path):
        ring=[(x+rx*c*profile[k%4],y,z+rz*s*profile[k%4]) for k,(c,s) in enumerate(circle(n))]
        if j:
            for k in range(n):
                c=[b3,b1,b0,b2][k%4]
                if j==1:c=b4
                if j==len(path)-1:c=[b4,b2,b1,b3][k%4]
                quad(prev[k-1],prev[k],ring[k],ring[k-1],c)
        rings.append(ring);prev=ring
    x,y,z,_,_=path[-1]
    for i in range(n):
        tri(ring[i-1],ring[i],(x,y+.161,z),b4)
    if accent:
        for k in range(0,n,4):
            line=[ring[k] for ring in rings]
            tube(line,[max(.012,min(.13,min(r,q)*.061)) for x,y,z,r,q in path],
                 pewter if k%8==0 else b4,5)

def _crown(i):
    # Alternating tall outer and lower inner points make all four visible in
    # silhouette from the approach. Their cross-sections flare in opposite axes.
    high=i in (1,2)
    tip=108.63 if high else 98.55
    with transform(0,0,0,45+i*90):
        axis=[(1.28,19.08,3.8,3.93),(3.31,19.02,3.79,3.89),
              (4.04,18.74,3.64,3.54),(8.98,18.38,3.37,3.0),
              (11.6,18.54,3.393,3.34),(17.4,18.061,3.23,3.12),
              (27.86,17.75,3.39,3.15),(35.107,17.21,3.48,3.79),
              (44.343,15.792,3.39,3.369),(62.622,13.758,3.135,3.46),
              (72.867,12.42,3.061,3.655),(78.21,12.1,3.132,3.761),
              (82.81,12.58,3.359,4.07),(86.76,12.89,3.434,4.23),
              (89.056,13.26,2.615,3.065),(91.473,13.57,2.045,2.481),
              (tip-5.72,14.3,1.49,1.516),(tip-2.733,15.453,.664,.731),
              (tip,16.411,.041,.051)]
        def drift(y):
            if high:return (-1 if i==1 else 1)*min(1,max(0,(y-78)/23))**1.2*8.461
            return (-1 if i==0 else 1)*min(1,max(0,(y-81)/19))**1.32*4.949
        _spine([(drift(y),y,z,w,r) for y,z,w,r in axis],12)
        for s in [-1,1]:
            for k in range(3):

                end=tip-7.87-k*2.486
                path=[]
                for y,z,w,r in axis:
                    if y>end-2.1:break
                    width=(1.221-.165*k)
                    a=.59+k*.204
                    path.append((drift(y)+s*w*a,y,z+r*(.638-.23*k),width,width*1.132))
                _,_,z,w,r=path[-1]
                path.append((drift(end)+s*(2.081+1.131*k),end,z+.962,.043,.069))
                _spine(path,5,False)
            # Peripheral vertical buttresses become shorter inward, merging
            # the square hall with the faceted shoulders of the main spine.
            for k in range(5):
                path=[]
                if k>=3 and ((i==0 and s==-1) or (i==3 and s==1)):continue
                x=3.022+.639*k
                h=33.5+k*5.3
                for y,q,t in [(1.337,1,1.21),(4.67,1,1.04),(10.54,.975,.892),
                              (16.6,.97,.89),(26.5,.937,.802),(h-3,.83,.69),(h,.814,.06)]:
                    path.append((x*q*s,y,17.587-x*.716-(1-q)*4.45,t,t*1.299))
                _spine(path,6,True)
        for k in range(9):
            a=(k-4)*pi/10
            path=[]
            for y,z,w,r in axis[:-2]:
                if y>tip-7.1:break
                path.append((drift(y)+sin(a)*w*.924,y,z+cos(a)*r*.919))
            tube(path,.126,b4 if k%2 else b3,6)


def _shaft():
    # The upper elevation is drafted on a single plane and tapered together
    # with all of its carving. Its spring and apex coincide on all four sides.
    levels=[34,37.68,40.612,48.812,60.4,68.17,72.03,73.426,76.8,81.9,83.69]
    for j in range(1,len(levels)):
        b=levels[j-1]; t=levels[j]
        for i in range(16):
            x=(i-8)*1.625
            quad((x,b,0),(x+1.625,b,0),(x+1.625,t,0),(x,t,0),rock[(i%4+j%2)%4])
    tri((-13,83.69,0),(13,83.69,0),(0,83.69,-10.043),b1)
    for side in (-1,1):
        for k in range(4):
            x=(4.309+2.042*k)*side
            _spine([(x,34,-.104,.86,1.2),(x,35.267,.462,.811,.972),
                    (x,41.963,.183,.714,.964),(x,64.3,.276,.614,.822),
                    (x,70.385,.139,.709,1.177),(x,71.732,.622,.806,1.17),
                    (x,77.073,.81,.982,1.238),(x,81.97,1.08,.967,1.626),
                    (x,84.453,1.239,.912,1.522),(x,88.56+1.108*k,1.994,.071,.087)],6)
            if k<3:
                for b,h in [(39.652,11.6-1.141*k),(57.564,9.661),(74.645,5.361)]:
                    _lancet(x+side*1.006,b,.057,.726,h,0,k==2)
            for q in range(2):
                lo=39.04+17.175*q
                path=bez((x,lo,.935),(x,lo+4.,1.319),
                         (x*.86,lo+11.,1.06),(x*.732,lo+12.08,.069),7)
                tube(path,.081,pewter,5)
        for k in range(3):
            x=(.672+1.165*k)*side
            _lancet(x,44.627,.053,.911,14.879-1.399*k,1,False)
            _lancet(x,73.721,.057,.84,6.782-.527*k,1,True)
        for j in (0,1,2,3):
            x=side*(.84+1.623*j)
            _spine([(x,80.63,.26,.54,.81),(x,83.48,.74,.623,.715),
                    (x,85.22,.856,.56,.698),(x,86.311+j*1.163,1.293,.064,.077)],5,False)
        for j in range(2):
            _pier((3.607+.439*j)*side,.189,43.74,24.647,.307)
    _arcade(0,.312,43.214,56.18,67.207,7.287,True)
    _medallion(0,62.751,.611,1.956,True)
    _arcade(0,.31,72.89,78.624,82.826,7.287,False)
    _medallion(0,39.16,.202,2.579,False)
    for y,r,c in [(34.276,.481,b1),(34.776,.137,nickel),(42.629,.16,b3),
                  (43.241,.084,pewter),(69.111,.174,b3),(71.493,.417,b3),
                  (72.192,.145,nickel),(81.726,.329,b3),(82.739,.081,nickel),
                  (83.615,.271,b4)]:
        beam((-12.995,y,.081),(12.995,y,.081),r,c,6)

def _lower(front):
    if not front:
        for z in (W,13):
            quad((-13,11.856,z),(13,11.856,z),(13,34,z),(-13,34,z),b1)
        for k in range(-2,3):
            _lancet(k*3.959,14.29,13.019,2.179,13.615,1,k%2==1)
            _arcade(k*3.959,13,12.361,26.366,30.312,2.471)
            _pier((k+.5)*3.959,13.204,12.033,20.845,.604)
            _pier((k-.5)*3.959,13.619,12.033,20.845,.376)
    for side in (-1,1):
        for k in range(3):
            X=(9.808+1.321*k)*side
            _spine([(X,1.32,13.162,1.276,1.543),(X,4.606,13.256,1.058,1.193),
                    (X,11.795,13.77,.946,1.641),(X,15.23,13.432,.746,1.113),
                    (X,22.73,13.492,.726,.981),(X,31.062,13.706,.859,1.642),
                    (X,34.761,13.265,.926,1.633),(X*.937,42.71+k*4.866,11.554,.057,.063)],7)
        for k in range(3):
            x=side*(7.29+.715*k)
            _lancet(x,29.302,13.047,.441,3.687,0)
        for t in range(3):
            X=side*(7.984+t*1.778)
            _spine([(X,1.189,13.924,1.283,2.098),(X,4.606,13.612,1.167,1.78),
                    (X,9.075,13.669,1.039,1.167),(X,13.33,13.895,.76,.809),
                    (X,17.18,13.257,.086,.08)],6)
    if not front:
        for j in range(-4,5):
            x=j*1.76
            _spine([(x,1.26,13.113,.816,1.486),(x,4.185,13.153,.685,1.275),
                    (x,9.703,13.318,.616,1.102),(x,13.421,13.199,.083,.11)],5,False)

def build():
    """Append grouped geometry, preserving geometry from the landscape and props."""
    R.seed(4201)
    with group('_meridianRock'):
        box(0,6.457,0,25.971,10.032,25.971,b1)
        _chamber()
        _door()
        for i in range(4):
            _crown(i)
            with transform(0,0,0,90*i):_lower(i==0)
    arrays=[groups.pop('_meridianRock')]
    with group('_meridianTop'):
        _shaft()
    a,c=groups.pop('_meridianTop')
    y=a[:,:,1]
    w=np.interp(y,[34,42,68,73.426,76.8,81.9,83.69,96],
                  [13,12.18,9.03,8.631,8.84,9.71,10.043,10.327])
    a[:,:,0]*=w/13
    a[:,:,2]+=w
    for i in range(4):
        arrays.append((a,c))
        a=a[:,:,[2,1,0]].copy()
        a[:,:,2]*=-1
    a,c=(np.concatenate(chunks) for chunks in zip(*arrays))
    code=65536*c[:,0].astype('i4')+256*c[:,1].astype('i4')+c[:,2]
    rest=np.ones(len(a),bool)
    for mat,colors in [('Light',[ice,ember]),('Glass',azure+fire+[darkglass]),
                       ('Stone',[nickel,silver,pewter]),('Gold',[bronze])]:
        keep=np.isin(code,[int(s[1:],16) for s in colors])
        groups[mat+'_Meridian']=a[keep],c[keep]
        rest&=~keep
    groups['Obsidian_Meridian']=a[rest],c[rest]
