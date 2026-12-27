"""Additional fitted ornament and garden details for the Grey Havens.

Coordinates follow haven.py. This module has no side effects until detail()
is called and has its own independent vegetation noise sequence.
"""
from geo import group, transform, tri, quad, ell, tube, cyl, beam, circle, tint, bez
from math import cos, sin, tau, pi, sqrt
from random import Random

GOLD='#b79561'
PEWTER='#719096'
BLUE='#286778'
PORCELAIN='#d6dcdc'
SILVER='#a8b7bb'
JADE='#276166'
VERDIGRIS='#496863'


def _collar(rings, n=12):
    """Turn successive profiles without internal caps."""
    for j,(r,y,c) in enumerate(rings):
        loop=[(r*x,y,r*z) for x,z in circle(n)]
        if j:
            for i in range(n):
                quad(prev[i-1],prev[i],loop[i],loop[i-1],c)
        prev=loop


def _lamps():
    for x,z in [(-5.6,25.83),(7.1,25.72),(19.25,20.05),(-14.46,18.03),(3.9948,-5.19)]:
        yield x,2.15,z,.96, x in (7.1,3.9948)
    for s in (-1,1):
        for j in range(3):
            yield s*(9+j*4.5),12.15,53.73,1.,False
            yield s*(8.3+j*3.6),2.15,35,.94,False
        for j in range(4):
            yield s*5.43,3.43+10*j/3,34+j*19/3,.687,(s==1 and j==3)


def _lantern(guide):
    # The main globe at y=2.91 is intentionally left clear of all metalwork.
    _collar([(.483,-.031,BLUE),(.479,.072,SILVER),(.444,.089,PORCELAIN),
             (.404,.091,GOLD),(.399,.102,JADE),(.315,.141,SILVER),
             (.278,.184,PORCELAIN),(.212,.195,GOLD)],12)
    _collar([(.102,.73,BLUE),(.103,.805,VERDIGRIS),(.071,.841,GOLD),(.059,.85,BLUE)],10)
    _collar([(.261,2.658,GOLD),(.418,2.751,VERDIGRIS),
             (.429,2.768,GOLD),(.435,2.79,BLUE),(.419,2.825,GOLD),
             (.243,2.832,PEWTER),(.196,2.809,GOLD)],16)
    n=6 if guide else 4
    for j in range(n):
        with transform(0,0,0,j*360/n):
            # Slim tapered petals, open at eye level.
            arc=bez((0,2.801,.39),(.037,3.139,.371),
                    (.081,3.112,.086),(0,3.413,.049),6)
            tube(arc,[.035,.029,.026,.022,.018,.014,.009],GOLD,4)
            quad((0,2.825,.428),(.044,2.874,.396),(0,3.025,.344),
                 (-.044,2.874,.396),BLUE)
            tri((0,2.824,.398),(.044,2.874,.396),(0,2.969,.381),GOLD)
            if guide:
                tip=(0,3.184,.13)
                for s in (-1,1):
                    tube([(s*.167,2.806,.28),(s*.196,2.97,.278),
                          (s*.104,3.08,.211),tip],.0115,GOLD,3)
                quad((0,.09,.435),(.085,.09,.421),(0,.15,.306),(-.085,.09,.421),JADE)
    cyl(0,3.388,0,.075,.088,.054,GOLD,8)
    cyl(0,3.442,0,.088,.005,.196 if guide else .13,GOLD,8)
    if guide:
        for c,s in circle(8):
            tube([(.262*c,.158,.262*s),(.272*c,.283,.272*s),
                  (.176*c,.524,.176*s),(.069*c,.846,.069*s)], [.026,.039,.03,.016],GOLD,4)
        ell(0,1.81,0,.101,.149,.101,BLUE,8,4)
        cyl(0,1.774,0,.106,.106,.047,GOLD,12)


def _causeway():
    # The border inlays are cut separately on each .56 m coping stone.
    # Their points follow the straight chord of the corresponding mesh face.
    for side in (-1,1):
        for i in range(51):
            z0=-3+i*.56
            x0=5.8-.0093*(z0-5)**2
            x1=5.8-.0093*(z0+.56-5)**2
            def q(f,t,dy=0):
                return (x0+(x1-x0)*t+side*f,2.1548+dy,z0+t*.56)
            for f,w,c in [(2.959,.013,GOLD),(3.211,.013,GOLD)]:
                quad(q(f,.052),q(f,.948),q(f+w,.948),q(f+w,.052),c)
            # Stylised interlocking waves in sea-glass and gilt metal.
            for sign in [-1,1]:
                def g(j,s):
                    t=j/8
                    wave=(.067*sin(pi*t)+.01*sin(2*pi*t))*sign
                    return q(3.092+wave+s*.011,.072+t*.856,.0008)
                for j in range(8):
                    quad(g(j,-1),g(j+1,-1),g(j+1,1),g(j,1),BLUE if sign==1 else PEWTER)
            quad(q(3.092,.32,.001),q(3.135,.5,.001),q(3.092,.68,.001),q(3.049,.5,.001),GOLD)
            # Echo the upper motif below the coping, visible from the ship.
            quad((x0+side*3.121,.99,z0),(x1+side*3.121,.99,z0+.56),
                 (x1+side*3.121,1.05,z0+.56),(x0+side*3.121,1.05,z0),VERDIGRIS)
    for j in range(16):
        def d(f,t):
            a=(j+t)*pi/16
            return (5.2048+cos(a)*f,2.1524,-3-sin(a)*f)
        for f,c in [(2.993,GOLD),(3.214,GOLD)]:
            quad(d(f,.055),d(f,.945),d(f+.018,.945),d(f+.018,.055),c)
        quad(d(3.117,.102),d(3.188,.5),d(3.117,.898),d(3.047,.5),BLUE)


def _star(x,y,z,rad):
    # Fitted to the existing compass rose at both landings.
    with transform(x,y,z,0,rad):
        for i in range(8):
            angle=i*pi/4
            def pt(r,a): return (r*cos(a),0,r*sin(a))
            for s in (-1,1):
                for j in range(6):
                    a=angle+s*(.072+j*.038)
                    b=angle+s*(.072+(j+1)*.038)
                    quad(pt(.859,a),pt(.859,b),pt(.873,b),pt(.873,a),JADE)
            a=angle+pi/8
            quad(pt(.451,a),pt(.678,a+.063),pt(.776,a),pt(.678,a-.063),BLUE)
            for s in (-1,1):
                tri(pt(.41,a),pt(.678,a+.067*s),pt(.692,a+.098*s),GOLD)
                tri(pt(.678,a+.067*s),pt(.692,a+.098*s),pt(.779,a),GOLD)
            quad(pt(.825,a),pt(.87,a+.061),pt(.916,a),pt(.87,a-.061),GOLD)
        cyl(0,-.001,0,.084,.079,.002,GOLD,20)
        cyl(0,.0012,0,.063,.05,.002,BLUE,16)


def _crest():
    # Relief on the seaward face of the standing guardians' plinths.
    for s in (-1,1):
        with transform(s*6.97,2.15,33.37,180,.935):
            for turn in [0,90,180,270]:
                with transform(0,1.204,0,turn):
                    def point(a,r,z=.719):return r*cos(a),r*sin(a),z
                    for k in range(24):
                        a=k*pi/12;b=(k+1)*pi/12
                        for r,R,c in [(.37,.42,PEWTER),(.436,.478,GOLD)]:
                            quad(point(a,r),point(b,r),point(b,R),point(a,R),c)
                    for k in range(8):
                        a=k*pi/4
                        b=point(a,.56 if k%2==0 else .31)
                        tri(point(a,.04,.825),point(a+.54,.147,.758),b,PORCELAIN)
                        tri(point(a,.04,.825),point(a-.54,.147,.758),b,SILVER)
                    ell(0,0,.807,.086,.089,.049,BLUE,8,4)


def _lattice():
    # The paired high windows either side of the main doorway and the fan
    # windows over it receive narrow interlaced mullions.
    with transform(0,12.15,76.1,180,1.04):
        for cx,b,h,r,z in [(-2.49,2.06,4.15,.39,6.91),
                           (2.49,2.06,4.15,.39,6.91)]:
            for k in range(4):
                y=b+k*.884
                for side in (-1,1):
                    tube([(cx,y,z+.074),(cx+side*r*.73,y+.43,z+.083),
                          (cx,y+.884,z+.074)],.025,GOLD,5)
            ell(cx,b+3.695,z+.059,.143,.28,.034,BLUE,10,5)
        for j in [-1,0,1]:
            x=j*5.51/3
            for s in (-1,1):
                tube(bez((x,8.46,7.01),(x+s*.664,9.72,7.036),
                         (x+s*.658,10.34,7.035),(x,11.54,7.015),8),.039,GOLD,5)
            for k in range(3):
                a=8.6+k*.94
                for s in (-1,1):
                    tube([(x,a,7.015),(x+s*.416,a+.47,7.036),(x,a+.94,7.015)],.023,PEWTER,4)
        # Door pulls over leaf-shaped backplates.
        for s in (-1,1):
            x=s*.29
            quad((x,1.67,7.05),(x+.115,2.07,7.05),
                 (x,2.46,7.05),(x-.115,2.07,7.05),GOLD)
            tube([(x+.148*cos(j*pi/9),1.976+.192*sin(j*pi/9),7.189)
                  for j in range(19)],.032,GOLD,6)
            beam((x,2.165,6.9),(x,2.165,7.205),.054,BLUE,8)


def _gardens(rng):
    U=rng.uniform
    leaves=['#527946','#427052','#76934e','#578451','#55794c','#356846','#678752']
    ivory=['#f0eee9','#dfdfdf','#e1e8dc','#f4eee0']
    lilac=['#a997cf','#c3acf0','#9d90c9','#d5c5e4','#927ebf']

    def leaf(p,a,reach,rise,width,c):
        x,y,z=p
        u,v=cos(a),sin(a)
        def f(t,s,h):return x+u*reach*t-s*width*v,y+rise*t+h*width,z+v*reach*t+s*width*u
        tip=f(1,0,0)
        mid=f(.41,0,.946)
        for side in (-1,1):
            m=f(.42,side,.54)
            tri(p,m,mid,tint(c,.83 if side==1 else .72))
            tri(tip,mid,m,tint(c,1.14 if side==1 else 1.03))

    def spray(x,y,z,sz):
        u=U(0,tau)
        for i in range(14):
            a=u+2.39996*i
            d=(i+1)/14
            leaf((x,y,z),a,sz*(.17+.63*d)*U(.86,1.12),sz*(1.15-.9*d)*U(.8,1.2),
                 sz*U(.065,.121),rng.choice(leaves))
        for k in range(3):
            a=u+2.09*k
            x1=x+cos(a)*sz*U(.22,.49)
            z1=z+sin(a)*sz*U(.22,.49)
            y1=y+sz*U(.82,1.34)
            center=x1,y1,z1
            beam((x,y,z),center,.0063,'#65834a',3,.0034)
            r=sz*U(.064,.139)
            col=rng.choice(ivory if rng.random()<.77 else lilac)
            for j,(c,s) in enumerate(circle(5)):
                pitch=U(.22,.57)
                b=(x1+r*c,y1+r*pitch,z1+r*s)
                A=(x1+r*(.67*c+.34*s),y1+r*.14,z1+r*(.67*s-.34*c))
                B=(x1+r*(.69*c-.34*s),y1+r*.14,z1+r*(.69*s+.34*c))
                quad(center,A,b,B,tint(col,U(.84,1.09)))
            tri((x1-.25*r,y1+.13*r,z1+.12*r),(x1,y1+.13*r,z1-.21*r),
                (x1+.25*r,y1+.13*r,z1+.12*r),'#f8be56')

    def raceme(x,y,z,length):
        angle=U(0,tau);n=7
        for i in range(n):
            t=i/n
            f=length*(1-.88*t)*.168
            X=x+length*.079*sin(angle+t*2)
            Z=z+length*.039*cos(angle+t*2)
            Y=y-t*length
            c=rng.choice(lilac)
            for j in range(3):
                a=angle+2.1*j+i*.99
                tip=X+cos(a)*f,Y-.202*length,Z+sin(a)*f
                L=X+cos(a-.72)*f,Y-.081*length,Z+sin(a-.72)*f
                R=X+cos(a+.72)*f,Y-.09*length,Z+sin(a+.72)*f
                quad((X,Y,Z),L,tip,R,tint(c,U(.86,1.17)))

    def vine(x,y,z,fall,reach,bloom):
        p=[(x,y,z),(x+.02,y+.12,z+.275),
           (x+.049,y-.1,z+reach*.992),(x+.15,y-fall*.63,z+reach),
           (x+.103,y-fall,z+reach*.956)]
        tube(p,[.037,.026,.021,.015,.006],VERDIGRIS,3)
        for j in range(4):
            a,b=p[j],p[j+1]
            for k in range(6):
                t=k/6
                root=tuple(u+(v-u)*t for u,v in zip(a,b))
                leaf(root, U(-.73,.92)+(k%2)*pi,U(.135,.297),U(-.19,.081),
                     U(.055,.106),rng.choice(leaves))
        if bloom:
            for i in [2,3,4]:
                X,Y,Z=p[i]
                raceme(X,Y,Z+.03,U(.29,.644))

    # Small clumps about the roots of existing cypress trees.
    for x,y,z,r in [(-17.6,2.133,31,1.18),(-14.57,2.133,28,.84),(-12.3,2.133,28.4,.78),
                    (16.4,2.132,30.77,.88),(19.23,2.132,23.8,.73),(-11.2,2.13,21.66,.84),
                    (-15.3,12.14,55,1.03),(17.8,12.14,55,1.11),
                    (12.93,12.14,59.8,.58),(-12.93,12.14,59.8,.58),
                    (19.35,12.14,57.13,.72),(-19.35,12.14,57.13,.72)]:
        for j in range(7):
            a=j*2.3999; d=U(.45,.83)*r
            spray(x+cos(a)*d,y,z+sin(a)*d,U(.42,.87)*r)
    # Climbing flowers growing over the two arcade cornices.
    for x,y,z,angle,scale in [(11.19,2.15,27.1,22.5,1.08),(-14.7,2.14,22.1,0,.91)]:
        with transform(x,y,z,angle,scale):
            for k in range(8):
                with transform(0,0,0,45*k):
                    for j in [-1,0,1]:
                        if rng.random()<.174:continue
                        dx=j*.351+U(-.21,.21)
                        vine(dx,4.948,sqrt(3.18**2-dx**2),U(.37,1.34),.48,rng.random()<.87)
    # Green trails over the seaward balusters by the two terrace lamps.
    for s in (-1,1):
        with transform(0,12.15,53.3,180):
            for center in (7.91,11.18,15.61,19.92):
                for j in range(4):
                    vine((center+.239*j+U(-.12,.13))*s,1.016,-.07,U(.64,1.81),
                         .528,rng.random()<.57)
        # Below the polished coping, clear of the step profile.
        for k in range(3):
            z0=34+19*k/3
            for i in range(10):
                z=z0+.88+.49*i
                y=3.21+(z-34)*10/19
                with transform(s*5.50,y,z,90*s):
                    vine(0,0,.04,U(.49,1.72),.50,rng.random()<.39)
    for s in (-1,1):
        for X,Z in [(6.75,35.32),(7.24,36.17),(8.41,36.18),(7.85,37.4)]:
            for i in range(4):
                spray(X*s+U(-.21,.21),2.119,Z+U(-.21,.21),U(.37,.82))


def detail():
    with group('Quay_Detail'):
        for x,y,z,sc,guide in _lamps():
            with transform(x,y,z,0,sc):
                _lantern(guide)
        _causeway()
        _star(0,2.177,29.41,3.13)
        _star(0,12.169,61.25,4.46)
        _crest()
        _lattice()
    with group('Garden_Detail'):
        _gardens(Random(22174))
