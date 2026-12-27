"""Imladris footbridge. All stations use the same analytic walk height as the game."""
from geo import *

PEARL='#b9b6a8'
MILK='#d7d3c5'
FOOT='#909392'
JADE='#476865'
TEAL='#42524b'
COPPER='#887249'
LEAF='#d8ae63'
GOLD='#f0cf81'
PATINA='#44635c'
Z0=12.
Z1=46.
L=Z1-Z0
POST=[12.26+33.48*j/12 for j in range(13)]

def h(z):
    return 8.6+2.2*sin(pi*(z-12)/34)

def rail(side,z,dy):
    # The rail bows outside the curb at the votive lamp on the western edge.
    recess=.414*exp(-((z-27.50)/.83)**4) if side<0 else 0.
    return (side*(3.025+recess),h(z)+dy,z)

def leaf(x,y,z,theta,dr,dy,w,col):
    d,e=cos(theta),sin(theta)
    def point(t,k,up):
        return x+t*d*dr-k*e*w,y+t*dy+up*w,z+t*e*dr+k*d*w
    a,b=point(0,0,0),point(1,0,-.22)
    c,dn=point(.38,1,0),point(.42,-1,0)
    q=point(.49,0,.55)
    tri(a,c,q,col);tri(c,b,q,col)
    tri(b,dn,q,tint(col,.88));tri(dn,a,q,tint(col,.72))

def lathe(x,y,z,profile,n):
    for j,(off,r,col) in enumerate(profile):
        A=[(x+c*r,y+off,z+s*r) for c,s in circle(n)]
        if j:
            for i in range(n):quad(B[i-1],B[i],A[i],A[i-1],col)
        B=A

def curb(s,z):
    return 3.14+(.414*exp(-((z-27.50)/.83)**4) if s<0 else 0.)

def road():
    rng=random.Random(84922)
    with group('Stone_Bridge_Causeway'):
        for j in range(68):
            z0=12+.5*j;z1=z0+.5
            def p(x,z,off):return x,h(z)+off,z
            def strip(x,X,k,K,c):
                quad(p(x,z0,k),p(X,z0,K),p(X,z1,K),p(x,z1,k),c)
            strip(-3.2,3.2,-.032,-.032,FOOT)
            strip(-3.12,3.12,-.697,-.697,FOOT)
            for s in [-1,1]:
                for x,X,k,K,c in [(3.2,3.2,-.032,-.205,PEARL),(3.2,3.14,-.205,-.262,MILK),
                    (3.14,3.08,-.262,-.29,JADE),(3.08,3.08,-.29,-.57,FOOT),(3.08,3.12,-.57,-.614,PEARL),
                    (3.12,3.12,-.614,-.697,PEARL)]:
                    strip(s*x,s*X,k,K,c)
                strip(s*2.282,s*2.626,0,0,TEAL)
                strip(s*2.62,s*3.20,0,0,tint(PEARL,rng.uniform(.946,1.002)))
            # Stagger the flag joints like coursed masonry. A few longer
            # replacements cross a joint; very short pieces are avoided.
            cuts=[-2.283]
            if j%2:cuts.append(-1.771+rng.uniform(-.131,.177))
            while cuts[-1]<.901:
                cuts.append(cuts[-1]+rng.uniform(.704,1.342))
            if cuts[-1]>1.835:cuts.pop()
            cuts.append(2.283)
            for lo,hi in zip(cuts,cuts[1:]):
                a=lo+.007;b=hi-.007;c=z0+.006;d=z1-.006
                base=[p(a,c,-.032),p(b,c,-.032),p(b,d,-.032),p(a,d,-.032)]
                upper=[p(a+.008,c+.008,0),p(b-.008,c+.008,0),p(b-.008,d-.008,0),p(a+.008,d-.008,0)]
                col=tint(rng.choice([PEARL,PEARL,'#b2b3af','#bcb8ac','#adada2']),
                         rng.uniform(.911,1.047)*(1.024 if abs(a+b)<2.91 else .954))
                quad(*upper,col)
                for i in range(4):
                    quad(base[i-1],base[i],upper[i],upper[i-1],tint(col,.88))
        for s in [-1,1]:
            for j in range(136):
                def section(z):
                    outer=curb(s,z)+.05
                    return [(s*x,h(z)+y,z) for x,y in ((outer-.32,-.025),(outer-.32,.135),(outer-.29,.175),
                        (outer-.036,.175),(outer,.138),(outer,-.19),(min(outer-.16,3.014),-.22))]
                A,B=section(Z0+j*.25),section(Z0+(j+1)*.25)
                for i in range(6):quad(A[i],A[i+1],B[i+1],B[i],MILK if i in (1,2,3) else PEARL)
            for z in (12,46):
                box(s*3.032,h(z)+.066,z,.326,.21,.026,PEARL)

def arch():
    rng=random.Random(9204)
    # A full barrel with nested projecting archivolts. Two sloping tracery
    # screens carry the deck across the open spaces above the haunches.
    with group('Stone_Bridge_Moonspan'):
        def point(x,a,r):
            return (x, .016+(9.014+r)*sin(a),29+(16.12+r)*cos(a))
        for j in range(84):
            a,b=j*pi/84,(j+1)*pi/84
            for s in [-1,1]:
                section=[(0,0),(2.28,0),(2.44,-.103),(2.79,-.103),(2.89,.012),
                    (2.89,.138),(2.79,.194),(2.76,.887),(2.88,.932),(2.88,1.049),(0,1.049)]
                c=tint(PEARL,rng.uniform(.885,1.045))
                for k,((x,r),(X,R)) in enumerate(zip(section,section[1:])):
                    quad(point(s*x,a,r),point(s*X,a,R),point(s*X,b,R),point(s*x,b,r),
                         FOOT if k==0 else c if k==6 else MILK if k in (2,4,8) else JADE)
        for s in [-1,1]:
            for end in [-1,1]:
                x=s*2.55
                z=29+end*15.58
                cyl(x,-1.82,z,1.36,.834,4.29,FOOT,12)
                cyl(x,2.38,z,.946,.845,.27,PEARL,12)
                cyl(x,2.65,z,.755,.46,5.81,PEARL,12)
                for delta in [6.38,9.42,12.28,14.39]:
                    z=29+end*delta
                    bottom=.014+10.032*sqrt(1-(delta/17.17)**2)
                    top=h(z)-.61
                    L=(x,bottom-.14,z)
                    beam(L,(x,top,z),.115,JADE,7,.17)
                    for k in (-1,1):
                        reach=k*min(2.13,(top-bottom)*.91)
                        tube(bez(L,(x,bottom+.53*(top-bottom),z),(x,h(z+reach)-.73,z+reach*.54),
                                 (x,h(z+reach)-.63,z+reach),7),
                             [.17,.139,.105,.094,.12,.15,.185,.22],PEARL,7)
        for end in (-1,1):
            z=29+end*16.35
            box(0,.6,z,5.02,3.36,1.26,FOOT)
            box(0,2.22,z,5.27,.23,1.33,PEARL)
            for x in [-1.41,0,1.41]:
                box(x,5.2,z,.51,6.08,.74,PEARL)
    with group('Gold_Bridge_Archivolts'):
        for s in (-1,1):
            for r in (.23,.835):
                tube([point(s*2.817,i*pi/80,r) for i in range(81)],.047,LEAF,6)
            for j in range(17):
                a=(j+.5)*pi/17
                ell(*point(s*2.796,a,.515),.085,.171,.158,LEAF,6,4)

def mosaic():
    with group('Gold_Bridge_Borders'):
        for s in [-1,1]:
            for k in [2.302,2.607]:
                for j in range(68):
                    z=12+j*.5
                    quad((s*(k-.016),h(z)+.004,z),(s*(k+.016),h(z)+.004,z),
                         (s*(k+.016),h(z+.5)+.004,z+.5),(s*(k-.016),h(z+.5)+.004,z+.5),GOLD)
        # The bridge's summit is marked by a wind rose and eight inlaid leaves.
        for z,r in [(29,1.238)]:
            def polar(angle,radius,off):
                Z=z+r*sin(angle)*radius
                return (r*cos(angle)*radius,h(Z)+off,Z)
            for j in range(96):
                a,b=j*tau/96,(j+1)*tau/96
                for inner,outer,c in [(.89,.91,LEAF),(.965,1,GOLD),(.748,.76,LEAF)]:
                    quad(polar(a,inner,.006),polar(b,inner,.006),polar(b,outer,.006),polar(a,outer,.006),c)
                quad(polar(a,.91,.005),polar(b,.91,.005),polar(b,.965,.005),polar(a,.965,.005),PATINA)
            for k in range(16):
                a=k*tau/16
                for m in (-1,1):
                    for j in range(4):
                        def arc(t,d):return polar(a+m*(.115*sin(pi*t)+d),.231+t*.476,.009)
                        quad(arc(j/4,-.02),arc(j/4,.02),arc((j+1)/4,.02),arc((j+1)/4,-.02),LEAF)
                for m in (-1,1):
                    tri(polar(a,0,.01),polar(a,.882 if k%2==0 else .624,.011),
                        polar(a+m*pi/16,.143,.011),GOLD if m>0 else COPPER)

def rails():
    with group('Stone_Bridge_EdgeColonnade'):
        for s in (-1,1):
            for z in POST:
                x,y,_=rail(s,z,0)
                lathe(x,y,z,[(.12,.179,FOOT),(.241,.179,PEARL),(.308,.131,MILK),(.369,.127,PEARL),
                    (.732,.062,FOOT),(.973,.091,PEARL),(1.041,.147,MILK),(1.181,.149,PEARL),
                    (1.211,.131,MILK),(1.275,.04,PEARL)],8)
    with group('Gold_Bridge_Filigree'):
        for s in (-1,1):
            for z in POST:
                x,y,_=rail(s,z,0)
                cyl(x,y+.32,z,.135,.135,.048,LEAF,8)
                cyl(x,y+1.087,z,.166,.166,.042,LEAF,8)
                ell(x,y+1.293,z,.057,.084,.057,GOLD,7,4)
            for r,c,dy in [(.059,TEAL,1.051),(.028,GOLD,1.104),(.034,COPPER,.226)]:
                tube([rail(s,12+.125*j,dy) for j in range(273)],r,c,7)
            for a,b in zip(POST,POST[1:]):
                for section in range(3):
                    center=a+(section+.5)*(b-a)/3
                    def node(u,v):
                        return rail(s,center+u*(b-a)/3,.224+.827*v)
                    beam(node(-.5,0),node(-.5,1),.024,PATINA,5,.033)
                    for m in (-1,1):
                        def branch(points,radii,col,n):
                            coords=bez(*[(u,v,0) for u,v in points],len(radii)-1)
                            tube([node(m*u,v) for u,v,_ in coords],radii,col,n)
                        branch([(0,.054),(.017,.42),(.48,.454),(.49,.985)],
                            [.049,.039,.028,.023,.032,.05],PATINA,5)
                        branch([(.49,.07),(.20,.07),(.16,.79),(0,.856)],
                            [.026,.020,.018,.015,.021],LEAF,5)
                        branch([(.29,.556),(.083,.803),(.267,.952),(.154,.974)],
                            [.026,.018,.013,.009],COPPER,4)
                    ell(*node(0,.875),.031,.071,.038,GOLD,6,4)

def lamps():
    fixtures=[]
    with group('Gold_Bridge_Swanlights'):
        for s in (-1,1):
            for k in (0,12):
                z=POST[k];x,y,_=rail(s,z,0)
                stretch=.891 if k==0 else .916
                # These grow up and away from the line of sight.
                def p(dx,dy,dz=0):
                    return x+s*dx*stretch,y+dy*stretch+1.10,z+dz*stretch
                tube(bez(p(0,0),p(.04,.91),p(-.125,2.361),p(.865,2.556),13),
                     [.115,.101,.087,.071,.062,.056,.051,.049,.045,.04,.032,.025,.017,.008],PATINA,8)
                tube(bez(p(0,.65),p(.05,2.23),p(.585,1.924),p(1.235,2.041),13),
                     [.059,.059,.054,.05,.047,.042,.039,.037,.034,.033,.024,.019,.014,.007],LEAF,6)
                tube(bez(p(.21,1.67),p(.629,1.75),p(.557,2.34),p(1.187,2.05),9),.02,COPPER,5)
                for m in [-1,1]:
                    tube(bez(p(0,.258),p(0,1.139,.36*m),p(.13,1.54,.03*m),p(.142,1.68),8),.022,LEAF,5)
                    tube(bez(p(0,.262),p(0,.789,.45*m),p(.035,.73,.075*m),p(0,.68),6),.016,LEAF,5)
                pos=p(.865,1.474)
                fixtures.append(pos)
                beam(p(.865,2.062),p(.865,1.759),.018,COPPER,5)
                with transform(*pos):
                    for m in range(6):
                        c=cos(m*pi/3);d=sin(m*pi/3)
                        tube(bez((0,-.285,0),(.177*c,-.125,.177*d),(.246*c,.122,.246*d),(0,.288,0),7),.012,LEAF,4)
                    lathe(0,0,0,[(-.357,.008,LEAF),(-.207,.098,COPPER),(-.172,.123,GOLD)],8)
                    lathe(0,0,0,[(.172,.125,GOLD),(.212,.096,COPPER),(.333,.01,LEAF)],8)
    with group('Light_Bridge_Pearls'):
        for p in fixtures:ell(*p,.119,.193,.119,'#fff0a9',9,6)

def blossoms():
    rng=random.Random(68213)
    with group('Garden_Bridge_Wisteria'):
        for s in (-1,1):
            for z0 in ((13.62,17.69,32.67,35.86,43.11) if s<0 else (15.21,23.41,24.32,41.75)):
                for m in range(rng.randrange(5,14)):
                    z=z0+rng.uniform(-1.12,1.12)
                    x=s*(3.27+rng.uniform(-.05,.11))
                    y=h(z)+rng.uniform(.005,.215)
                    low=rng.uniform(1.02,3.27)
                    path=bez((s*3.12,y-.13,z),(x,y+.152,z+.182),(x+s*.19,y-low*.34,z+.25),(x-s*.09,y-low,z+.26),10)
                    tube(path,[.022-.0015*i for i in range(11)],'#525c38',4)
                    for k in range(1,10):
                        a,b,c=path[k];size=.217*(1-.041*k)
                        for j in range(2):
                            leaf(a,b,c,rng.uniform(0,tau),size,rng.uniform(-.181,.05),size*.365,
                                rng.choice(['#537039','#819d50','#3a693e','#5f813d']))
                    if m%4==1:
                        a,b,c=path[3]
                        for i in range(9):
                            theta=2.4*i
                            r=.121-.009*i
                            leaf(a+s*.143,b-i*.051,c,theta,r,-.086,r*.61,rng.choice(['#835e68','#b5a698','#94868b','#b49a86']))
                            leaf(a+s*.143,b-i*.051,c,theta+pi,r,-.108,r*.7,rng.choice(['#79665f','#bcb49b','#c7b9ac']))

def build():
    road()
    arch()
    mosaic()
    rails()
    lamps()
    blossoms()
