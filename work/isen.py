"""The high road and the star chamber. One metre per unit."""
from geo import *
from pathlib import Path
dark, slate, silver, iron, bronze, gold = '#242a35','#474f5a','#adb8be','#363f49','#855a34','#dda152'
rng=random.Random(5921)
U=rng.uniform


def flagstone(x0,x1,z0,z1,kerb):
    """An irregular bedded slab, with chipped arrises inset from the joints."""
    cy=(z0+z1)*.5
    cx=(x0+x1)*.5
    edge=abs(cx)>4.3
    w=(x1-x0)*.5-U(.004,.016)
    d=(z1-z0)*.5-U(.005,.017)
    base=rng.choice(('#555753','#545556','#575852','#5d5f60','#646663','#605f5b','#635f58'))
    if kerb:base='#424748' if abs(cx)>4.9 else '#737165'
    tone=tint(base,U(.87,1.042))
    top=2.0+U(-.008,.006) if not edge else 2.0+U(-.026,.019)
    nodes=[]
    for i,(u,v) in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)]):
        c=min(w,d)*U(.012,.079)
        if rng.random()<(.31 if edge else .12): c=min(w,d)*U(.18,.52)
        pt1=((w-c)*u,v*d)
        pt2=(u*w,(d-c*U(.36,1.61))*v)
        nodes.extend((pt2,pt1) if i%2==0 else (pt1,pt2))
    rim=[];bed=[];low=[]
    for u,v in nodes:
        lip=U(.007,.022)
        rim.append((cx+u*(1-lip/w),top,cy+v*(1-lip/d)))
        bed.append((cx+u,top-lip,cy+v))
        low.append((cx+u,1.849,cy+v))
    for j in range(8):
        tri(rim[j],rim[j-1],(cx,top,cy),tone)
        quad(rim[j],rim[j-1],bed[j-1],bed[j],tint(tone,U(.98,1.105)))
        quad(bed[j],bed[j-1],low[j-1],low[j],tint(tone,.761))
    # Old fractures start from an edge; their forks taper before the middle.
    if rng.random()<(.17 if edge else .092):
        sign=rng.choice((-1,1))
        sx,sz=sign*w*.95,d*U(-.55,.55)
        length=U(.55,1.46)
        drift=U(-.48,.48)
        y=top+.0018
        q=[(cx+sx*(1-t*length),y,cy+sz+d*(drift*t+U(-.122,.122))) for t in (i/9 for i in range(10))]
        for i,(a,b) in enumerate(zip(q,q[1:])):
            width=.013*(1-i/9)
            quad(a,b,(b[0],y,b[2]+width*.88),(a[0],y,a[2]+width),'#333638')
            if i in (2,5) and rng.random()<.63:
                tri(a,(a[0],y,a[2]+width),(a[0]-sign*.11,y,a[2]-copysign(.13,a[2]-cy)),'#40403b')

def margins():
    patches=[(rng.choice((-1,1)),U(39.1,107.6),U(.54,1.6)) for _ in range(53)]
    with group('Rock_Causeway'):
        for side,z,size in patches:
            for i in range(rng.randrange(5,18)):
                x=side*(5.481-abs(rng.gauss(0,.49)))
                Z=z+U(-.48,.48)*size
                d=U(.011,.071)*(1 if abs(x)>4.47 else .54)
                with transform(x,2.001,Z,U(-85,85)):
                    ell(0,0,0,d*1.23,d*.69,d*.718,tint('#58554e',U(.59,1.29)),5,3)
    with group('Grass_Verge'):
        for side,z,size in patches:
            for j in range(rng.randrange(2,7)):
                x=side*rng.choice([5.48,5.48,5.48,4.92,4.51])
                Z=z+U(-.6,.6)*size
                h=U(.068,.236) if abs(x)>5.3 else U(.051,.13)
                for i in range(rng.randrange(6,18)):
                    a=U(0,tau);dx,dz=cos(a),sin(a)
                    X=x+U(-.024,.024);zz=Z+U(-.054,.054)
                    height=h*U(.6,1.21);bend=h*U(.28,1.1)
                    stem=rng.choice(('#58573d','#737044','#737556','#5d623d','#756641'))
                    tri((X-.013*dz,1.965,zz+.013*dx),(X+.013*dz,1.965,zz-.013*dx),
                        (X+dx*bend,1.995+height,zz+dz*bend),tint(stem,U(.65,1.16)))

def sigil(x,y,z):
    with transform(x,y,z,23):
        for Y,D,R,V,c in [(0,.18,.74,.674,iron),(.16,.11,.636,.56,silver),(.262,.17,.58,.42,dark),(.43,.77,.344,.272,slate),(1.2,.17,.28,.55,dark),(1.366,.089,.51,.52,silver),(1.448,.21,.44,.286,iron)]:
            cyl(0,Y,0,R,V,D,c,8)
        ell(0,1.983,0,.255,.38,.255,'#fff3b4',16,10)
        for i in range(8):
            with transform(angle=i*45):
                beam((0,.24,.47),(0,1.28,.29),.065,iron,5,.034)
                beam((0,1.31,.31),(0,1.89,.49),.096,slate,5,.05)
                beam((0,1.89,.49),(0,2.69,.34),.053,silver,5,.005)
                beam((0,1.78,.43),(0,1.96,.53),.035,gold,5,.034)
                beam((0,1.96,.53),(0,2.12,.44),.035,gold,5,.034)
                quad((-.078,.662,.346),(0,.754,.347),(.078,.662,.346),(0,.491,.354),silver)
def approach():
    rng.seed(5921)
    with group('Stone_HighRoad'):
        box(0,1.862,73,11,.114,70,'#303331')
        z=38
        while z<108:
            end=min(108,z+U(.765,1.535))
            if 108-end<.676:end=108
            n=rng.randrange(4,8)
            joints=[-4.506]+[-4.506+9.012*i/n+U(-.37,.37) for i in range(1,n)]+[4.506]
            for a,b in zip(joints,joints[1:]):flagstone(a,b,z,end,False)
            z=end
        for side in (-1,1):
            for l,r in ((4.506,4.92),(4.92,5.5)):
                z=38
                while z<108:
                    end=min(108,z+U(1.16,2.54))
                    if 108-end<.62:end=108
                    flagstone(*sorted((l*side,r*side)),z,end,True)
                    z=end
    margins()
    # Preserve the existing stair tints, originally following 700 paving slabs.
    rng.seed(5921)
    rng.getrandbits(700*64)
    with group('Obsidian_Ascent'):
        for i in range(52):
            z=39-(i+.5)*.5
            y=2+10*(i+1)/52
            for s in [-1,1]:
                box(2.577*s,y-.113,z,5.148,.226,.499,tint(slate,U(.89,1.08)))
                box(4.748*s,y+.003,z,.047,.008,.498,'#99a4aa')
                box(4.625*s,y+.003,z,.075,.008,.498,'#929693')
                box(5.32*s,y-.48,z,.48,2.175,.501,dark)
                box(5.32*s,y+.66,z,.598,.129,.501,slate)
            box(0,(y+1.652)*.5-.067,z,10.89,y-1.92,.5,iron)
            box(0,y-.046,z+.245,9.998,.044,.04,'#676d74')
        for s in [-1,1]:
            x=s*5.59
            for i in range(7):
                z=38.51-i*4
                y=2+10*(39-z)/26
                box(x,1.93+(y-1.01)*.5,z,1.076,y-1.01,1.53,dark)
                for r,w,h,c in [(0,.91,.19,slate),(.197,.79,1.55,iron),(1.53,.851,.16,'#646f78'),(1.68,.674,.46,dark)]:
                    cyl(x,y+.9+r,z,w,w*.853,h,c,8)
                for a in range(4):
                    with transform(x,y+.9,z,45+90*a):
                        beam((0,.23,.671),(0,2.808,.498),.142,iron,5,.021)
                ell(x,y+3.168,z,.196,.49,.196,'#fff3b4',8,6)
            for x1 in [5.13,5.55]:
                beam((s*x1,2.707,39),(s*x1,12.707,13),.096,'#79838e',8)
    with group('Obsidian_Sentinels'):
        for mark in [(-3.78,2,64),(3.82,2,41.2),(-3.41,12,10.52)]:
            sigil(*mark)
def turned(profile, material, count=56):
    """Spin a carved profile; separate bevels catch natural light at the rim."""
    for (y,r),(Y,R) in zip(profile,profile[1:]):
        ring=circle(count)
        for i,(a,b) in enumerate(ring):
            c,d=ring[i-1]
            if r and R:quad((a*r,y,b*r),(c*r,y,d*r),(c*R,Y,d*R),(a*R,Y,b*R),material)
            elif r:tri((a*r,y,b*r),(c*r,y,d*r),(0,Y,0),material)
            elif R:tri((0,y,0),(a*R,Y,b*R),(c*R,Y,d*R),material)

def stone():
    # A very low foot, a thick neck of fluted stone and a turned bowl.
    # The spherical seat has the same curvature and centre as the crystal.
    basalt='#29282a'; graphite='#373638'; ironstone='#212328'
    oldbronze='#69523b'; worn='#937759'
    with transform(0,12,-5.5):
        with group('Obsidian_Cradle'):
            turned([(.008,1.271),(.048,1.271),(.097,1.23),(.105,1.214),(.105,1.103),
                    (.137,1.091),(.186,1.027),(.204,1.003),(.204,0)],graphite,20)
            turned([(.203,.861),(.215,.877),(.248,.877),(.295,.804),(.305,.757),(.356,.744),
                    (.369,.704),(.369,.632),(.408,.6),(.416,.59),(.416,0)],basalt,20)
            turned([(.414,.586),(.468,.573),(.547,.463),(.638,.392),(.737,.359),(.982,.359),
                    (1.071,.38),(1.13,.412),(1.145,.44),(1.194,.44),(1.234,.398)],ironstone)
            for i in range(20):
                with transform(angle=18*i+9):
                    tube([(0,.464,.546),(0,.559,.451),(0,.638,.388),(0,.739,.355),
                          (0,.98,.354),(0,1.072,.374),(0,1.132,.402)],
                         [.02,.028,.027,.025,.025,.024,.016],graphite,7)
            turned([(1.23,.38),(1.25,.433),(1.264,.45),(1.282,.502),(1.295,.517),(1.36,.532),
                    (1.387,.551),(1.442,.57),(1.47,.568),(1.486,.554),(1.49,.41),
                    (1.47,.368),(1.436,.302),(1.4,.218),(1.359,0)],basalt,80)
        with group('Gold_CradleFittings'):
            for y,r,w,c in [(.103,1.152,.012,oldbronze),(.297,.792,.011,oldbronze),(.414,.586,.009,worn),
                            (1.153,.441,.011,oldbronze),(1.207,.426,.009,worn),
                            (1.293,.519,.009,worn),(1.378,.55,.011,oldbronze)]:
                turned([(y-w,r-w*.74),(y-w*.64,r),(y,r+w*.31),(y+w*.64,r),(y+w,r-w*.74)],c)
            turned([(1.481,.483),(1.512,.478),(1.53,.457),(1.538,.441),(1.538,.437),(1.514,.411)],oldbronze,80)
            # Three bronze lobes hug the lower latitude of the ball.
            for i in range(3):
                with transform(angle=120*i+56):
                    def skin(t,q):
                        a=.293+t*.854
                        metal=.111*(1-t)**.736+.007
                        b=metal*q/.646
                        r=.646+.034*(1-q*q)
                        return r*sin(b)*sin(a),2-r*cos(a),r*cos(b)*sin(a)
                    for j in range(18):
                        t=j/18
                        for k in range(6):
                            q=k/3-1
                            quad(skin(t,q),skin(t,q+1/3),skin(t+1/18,q+1/3),skin(t+1/18,q),
                                 worn if k in (0,5) else oldbronze)
                    tube([skin(i/18,0) for i in range(8,19)],.0053,worn,6)
            for i in range(48):
                with transform(angle=7.5*i):
                    y=1.332
                    beam((-.017,y-.022,.526),(.017,y+.022,.538),.0039,oldbronze,4)
        with group('Lava_SeeingStone'):
            ell(0,2,0,.636,.636,.636,'#27355b',84,44)

def create():
    import orthanc, orthanc_props, isengard_land
    orthanc.build()
    orthanc_props.build()
    isengard_land.build()
    approach();stone()
    items=isengard_land.obstacles()
    coords='\n'.join('    P(%.4f,%.4f,%.4f),'%(x,z,r+.29) for x,z,r in items)
    (Path(__file__).resolve().parent.parent/'game'/'Trees.swift').write_text('// Generated from work/isengard_land.py by isen.create(). Tree and boulder footprints.\nlet meadow:[P] = [\n'+coords+'\n]\n')
