"""Dress the Great East Road, the tree city and Fangorn after the main bake.

Run with Python and NumPy, e.g. python3 work/finish_north.py --source BASE --write.
BASE contains the unmodified Road13.mesh.gz ... Road18.mesh.gz from the atlas
bake (the 2.4.2 Worlds directory). With no arguments, check the finished meshes.
"""
import argparse
from contextlib import contextmanager
import gzip
from math import atan2, cos, degrees, hypot, pi, sin, tau
from pathlib import Path
import random
import struct
import sys

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'game'))
import atlas
import bake
from geo import (beam, bez, box, cyl, ell, group, groups, quad, tint, transform,
                 tri, tube)

# Source vertex and triangle counts prevent applying the pass twice.
BASE = {13:(654768,278368), 14:(543674,233062), 15:(892324,322413),
        16:(529034,231758), 17:(830551,422932), 18:(625948,286918)}
rng = random.Random()
u, pick = rng.uniform, rng.choice


@contextmanager
def material(name):
    with group(f'{name}_North{len(groups)}'):
        yield


def blocks(number, vertices, faces):
    """Replace whole source boxes, including side walls, preserving baked light."""
    first, count, thickness = {
        13:(168152,18,.16), 14:(119084,3493,.091),
        15:(204800,298,None), 16:(162912,9,.229)
    }[number]
    source = faces[first:first+12*count].reshape(count,12,3)
    corners = np.column_stack((source[:,2], source[:,3,2]))
    cap = vertices[corners]
    xyz = cap['xyz']
    depth = xyz[:,0,1] - vertices['xyz'][source[:,0,0],1]
    assert np.max(np.ptp(xyz[:,:,1],axis=1)) < .0001
    assert np.min(depth) > .08
    if thickness:
        assert np.allclose(depth,thickness,atol=.0001)
    keep = np.ones(len(faces),bool)
    keep[first:first+12*count] = False
    return keep, cap, depth


class Paving:
    """Worn corners, dark bedding and an upper chamfer. Finish 68 carries UVs."""
    def __init__(self):
        self.v = []
        self.f = []

    def cut(self, centre, axis, width, length, height, colour, wear):
        edges = [u(.42,1.83)*wear for _ in range(4)]
        bevel = wear*u(.47,.81)
        a,b = width/2,length/2
        half = np.array([a,b])
        left = np.array([-axis[1],axis[0]])
        data = np.zeros(24,dtype=bake.VERTEX)
        seed = rng.randrange(251)
        for level, inset in enumerate([0,0,bevel]):
            x,z = half-inset
            r,s,t,w = edges
            outline = np.array([(-x,z-r),(-x+r,z),(x-s,z),(x,z-s),
                                (x,-z+t),(x-t,-z),(-x+w,-z),(-x,-z+w)])
            h = [-height, -bevel*.84, 0][level]
            v = data[8*level:8*level+8]
            v['xyz'][:,(0,2)] = centre[[0,2]] + outline @ np.array([axis,left])
            v['xyz'][:,1] = centre[1]+h
            v['normal'][:,1] = 1
            v['rgba'][:,:3] = np.rint(colour*[.36,.72,1.][level]).clip(0,255)
            v['rgba'][:,3] = seed
            v['finish'][:,:2] = np.rint(127.5*(1+outline/half)).clip(0,255)
            v['finish'][:,2] = 68
        q = 24*len(self.v)
        self.v.append(data)
        for i in range(8):
            a,b = q+i,q+(i+1)%8
            for k in [0,8]:
                self.f.extend([(a+k,b+k,b+k+8),(a+k,b+k+8,a+k+8)])
        for i in range(1,7):
            self.f.extend([(q,q+i+1,q+i),(q+16,q+16+i,q+17+i)])

    def lay(self, number, cap, depth):
        for i, (record, thickness) in enumerate(zip(cap, depth)):
            pos = record['xyz']
            p = pos.mean(0)
            colour = record['rgba'][:,:3].mean(0)
            axis = pos[1,[0,2]]-pos[0,[0,2]]
            width = np.linalg.norm(axis)
            axis /= width
            length = np.linalg.norm(pos[2]-pos[1])
            if number==13:
                # Straight joints across the walking direction prevent overlapping tops.
                p[1] += u(-.006,.005)
                axis = np.array([1.,0.])
                length = u(.569,.592)
            elif number==15:
                # Leave the footings of the old beacon exposed.
                if hypot(p[0],p[2]) < 2.57:
                    continue
                p[1] += u(.01,.032)
            elif number==16:
                length = .591
            cuts = 1
            if number==13 and i%4!=0:
                cuts = 2
            if number==16:
                cuts = 5 + i%2
            marks = [0]+[(j+u(-.13,.13))*width/cuts for j in range(1,cuts)]+[width]
            for a,b in zip(marks,marks[1:]):
                c = p.copy()
                c[[0,2]] += axis*((a+b-width)*.5)
                c[1] += u(-.001,.001)
                self.cut(c, axis, b-a-(.008 if cuts>1 else 0), length, thickness,
                         colour*u(.92,1.06), {13:.032,14:.014,15:.043,16:.031}[number])
        return np.concatenate(self.v), np.asarray(self.f,dtype='<u4')


def shire():
    # Cut oak caps, long forged strap hinges and the little slot in the brass plate.
    with material('Wood'):
        for sign in [-1,1]:
            for j in range(7):
                x = sign*(1.29+j*.77)+.12
                z = 5.04+sin(j*.2+sign)*.46
                box(x,2.956,z,.14,.044,.14,'#704e32')
                cyl(x,2.979,z,.096,.012,.068,'#997751',4)
    with material('Bronze'):
        with transform(-1.19,2.04,4.73,-14):
            for y in [.21,.711]:
                box(.313,y,.049,.73,.061,.022,'#433d34')
                for k in range(4):
                    ell(k*.189,y,.064,.017,.017,.011,'#96825b',6,3)
                cyl(-.057,y-.082,.063,.032,.032,.166,'#514639',8)
        box(0,2.58,.204,.27,.028,.013,'#33251c')
        for sign in [-1,1]:
            for k in range(5):
                y=3.21+sign*.43
                ell(.52+k*.077,y,.185,.022,.022,.012,'#c4a56a',6,3)
            x = sign*1.43
            cyl(x,2,.543,.211,.31,.473,'#985e41',14)
            cyl(x,2.421,.543,.347,.344,.067,'#c38354',14)
            cyl(x,2.489,.543,.306,.305,.01,'#463428',14)
    with material('Garden'):
        # Tall foxgloves punctuate the low banks with drooping bells.
        for sign in (-1,1):
            for i in range(27):
                x,y,z = sign*u(1.23,3.1),2.,u(.71,2.4)
                if i<6:
                    x,y,z = sign*1.43+u(-.143,.143),2.49,.54+u(-.153,.153)
                tall = u(.49,1.23)
                lean = u(-.17,.17)
                beam((x,y,z),(x+lean,y+tall,z),.012,'#597333',4,.005)
                hue=pick(['#daa4b0','#e8ddc2','#ac6498','#855689'])
                for k in range(9):
                    t=.49+k*.054
                    a=k*2.38
                    X=x+lean*t+.034*cos(a)
                    Z=z+.034*sin(a)
                    Y=y+tall*t
                    cyl(X,Y,Z,.038-.002*k,.015,.065,tint(hue,.84+.033*k),6)
                for k in range(5):
                    a=k*2.399
                    quad((x,y,z),(x+.11*cos(a-.39),y+.121,z+.11*sin(a-.39)),
                         (x+.214*cos(a),y+.235,z+.214*sin(a)),
                         (x+.11*cos(a+.39),y+.134,z+.11*sin(a+.39)),'#587438')


def bree():
    # An open willow hamper and a smaller bushel basket beside the awning.
    for x,z,s in [(2.97,2.26,1.08),(2.57,1.67,.75)]:
        with transform(x,2.066,z,0,s):
            with material('Wood'):
                cyl(0,0,0,.248,.331,.382,'#574129',18)
                for k in range(10):
                    r=.254+.0094*k
                    tube([((r+.006*(-1)**(j+k))*cos(tau*j/16),.03+k*.039,
                           (r+.006*(-1)**(j+k))*sin(tau*j/16)) for j in range(17)],
                         .018,tint('#a37a46',u(.83,1.2)),5)
                for k in range(16):
                    a=tau*k/16
                    beam((.253*cos(a),0,.253*sin(a)),(.352*cos(a),.412,.352*sin(a)),
                         .012,'#855631',5)
                for sign in (-1,1):
                    tube([(.321*sign,.39+.128*sin(j*pi/10),.142*cos(j*pi/10))
                          for j in range(11)],.024,'#a8804a',6)
            with material('Cloth'):
                for k in range(16):
                    a=k*2.399
                    r=.076*k**.5
                    ell(r*cos(a),.496-.88*r*r,r*sin(a),.074,.073,.071,
                        pick(['#ca7542','#b84926','#cc973c']),7,4)
    with transform(-4.16,2.09,2.79,16):
        with material('Metal'):
            for k in (-1,1):
                box(k*1.15,.947,.681,.078,.646,.021,'#5e5648')
                for y in (.743,.966,1.19):
                    ell(k*1.15,y,.704,.024,.024,.02,'#b69b69',7,3)
            beam((0,.62,.891),(0,.62,.972),.087,'#655d51',10,.061)
        with material('Cloth'):
            for k in range(6):
                x,z = (k%3-1)*.721,(k//3-.5)*.513
                cyl(x,1.549,z,.109,.043,.094,'#8d754c',7)
                cyl(x,1.64,z,.048,.101,.083,'#b59667',8)
                cyl(x,1.641,z,.067,.071,.024,'#574328',10)
    with transform(-3.35,2.071,-3.796,19):
        with material('Wood'):
            for x in (-2.65,0,2.65):
                box(x,3.403,.532,1.344,.238,.314,'#663b23')
                for y in (3.33,3.488):
                    box(x,y,.704,1.373,.033,.037,'#986644')
        with material('Garden'):
            for x in (-2.65,0,2.65):
                for j in range(85):
                    X=x+u(-.63,.63)
                    Z=u(.449,.671)
                    ell(X,3.535,Z,.099,u(.044,.128),.116,pick(['#304c26','#355b29','#657740']),5,3)
                    if j%3==0:
                        ell(X,3.641,Z,.052,.041,.049,pick(['#e9c297','#dd8546','#c95839']),6,3)
    # Fallen straw, clustered at the wheel and under the stall.
    with material('Wood'):
        for x,z in [(-3.3,3.34),(-1.8,3.01),(3.43,3.64),(2.7,2.86)]:
            for j in range(46):
                X=x+rng.gauss(0,.42)
                Z=z+rng.gauss(0,.42)
                a=u(-2,2)
                beam((X,2.073,Z),(X+.21*cos(a),2.097,Z+.21*sin(a)),.006,
                     pick(['#a68757','#9a7b50','#846543']),3,.002)


def weathertop():
    # Broken voussoirs surrounding a long-cold fire in the watch post.
    ash = ['#756f63','#7b766b','#8c8774','#66695f','#5e615c']
    with material('Stone'):
        for j in range(23):
            if j in (4,8,9,17,19):
                continue
            a=tau*j/23
            b=a+.253
            r=u(1.87,2.09)
            y=u(.033,.155)
            with transform(0,38.7,0):
                rings=[]
                for h,lo,hi in [(-.144,1.46,r),(y-.044,1.46,r),(y,1.5,r-.041)]:
                    rings.append([(d*cos(t),h,d*sin(t)) for d,t in
                                  [(lo,a+.01),(hi,a),(hi,b),(lo,b-.013)]])
                c=pick(ash)
                for k in range(4):
                    for l,h in zip(rings,rings[1:]):
                        quad(l[k-1],l[k],h[k],h[k-1],tint(c,.76))
                quad(*rings[-1],c)
    with material('Rock'):
        for j in range(15):
            a=tau*j/15
            ell(.706*cos(a),38.765,.706*sin(a),u(.159,.23),u(.096,.172),.177,pick(ash),7,4)
    with material('Wood'):
        for j in range(12):
            a=j*2.4
            beam((.55*cos(a),38.731,.55*sin(a)),(.11*cos(a+.73),38.793+.017*j,.11*sin(a+.73)),
                 u(.047,.095),pick(['#2f261f','#403832','#504038']),6,.043)
    with material('Garden'):
        for j in range(270):
            a=u(0,tau)
            r=u(.984,3.077)
            if sin(a*3.7)>.64:
                continue
            x,z=r*cos(a),r*sin(a)
            for k in range(6):
                w=u(-.077,.077)
                h=u(.09,.239)
                c=pick(['#998350','#857745','#6a6b3a','#818647'])
                tri((x+w-.011,38.683,z),(x+w+.011,38.681,z+.012),(x+2*w+.11,38.7+h,z-.029),c)


def durin():
    # Projecting impost blocks, fluted jambs and rain-stained stone caps.
    with material('Stone'):
        for sign in (-1,1):
            x=2.813*sign
            for j in range(-1,2):
                cyl(x+j*.129,1.461,.385,.063,.054,4.123,'#68747b',9)
            for y in (1.493,5.529):
                box(x,y,.247,.507,.13,.501,'#63727e')
            for j in range(7):
                y=1.263-j*.173
                z=.715+j*.597
                x=sign*(2.51+j*.094)
                with transform(x,y,z):
                    box(0,0,0,.368,.28,.567,'#48525f')
                    box(0,.149,0,.403,.068,.578,'#778489')
            for k in range(24):
                a=u(0,tau)
                x=sign*u(3.2,4.33)
                z=u(3.1,5.372)
                ell(x,.025,z,.284+.072*cos(a),u(.137,.42),.246,'#494f56',6,3)
    # Fine leaf veins and a narrow border of silver studs under the keystone.
    with material('Wisp'):
        for sign in (-1,1):
            for j in range(6):
                y=1.561+j*.638
                a=2.092*sign
                for d in (-1,1):
                    tube(bez((a,y,.389),(a+d*.143,y+.203,.389),
                             (a+d*.097,y+.298,.389),(a,y+.409,.389),6),.0095,'#d0effc',5)
            for k in range(11):
                a=.128+.13*k
                x=sign*2.348*cos(a)
                y=5.623+2.348*sin(a)
                ell(x,y,.383,.025,.025,.016,'#d0effc',6,3)
    with material('Metal'):
        for j in range(25):
            a=(j+.5)*pi/25
            x=2.727*cos(a)
            y=5.69+2.727*sin(a)
            beam((x,y,.238),(x,y,.344),.081,'#8a9ea6',4,.062)
            beam((x,y,.345),(x,y,.401),.057,'#78929b',4,.008)


def lorien(v, f):
    # Find pairs of triangles spanning the original 1.92 m bridges. Convert
    # each ribbon segment into a solid plank and keep the handrails in place.
    p = v['xyz'][f]
    edge = p[:,1]-p[:,0]
    starts = np.flatnonzero((np.abs(np.linalg.norm(edge,axis=1)-1.92)<.0001)
                            & (abs(edge[:,1])<.0001) & (v['finish'][f[:,0],1]==60))
    spans = np.split(starts,np.flatnonzero(np.diff(starts)>2)+1)
    assert len(spans)==9 and len(starts)==374
    keep = np.ones(len(f),bool)
    keep[starts] = keep[starts+1] = False
    with material('Wood'):
        for j in starts:
            l,r,R = p[j]
            L = p[j+1,2]
            a = .976*(r-l)
            b = .969*(L-l)
            C = (l+R)/2
            corners = [C+(u*a+v*b)/2 for u,v in [(-1,-1),(1,-1),(1,1),(-1,1)]]
            low=[X-[0,.133,0] for X in corners]
            c=tint('#85714f',u(.75,1.13))
            quad(*corners,c)
            quad(*low,tint(c,.66))
            for k in range(4):
                quad(corners[k-1],corners[k],low[k],low[k-1],tint(c,.71))
    with material('Gold'):
        for span in spans:
            for j in range(0,len(span)-2,3):
                for side in range(2):
                    a=p[span[j],side]
                    b=p[span[j+2]+1,2-side]
                    def q(t,h):
                        return tuple(a*(1-t)+b*t+[0,h,0])
                    for s in [0,1]:
                        tube(bez(q(s,.062),q(s,.44),q(.44,.28),q(.5,.493),6),.023,'#c3a661',5)
                        tube(bez(q(s,.517),q(s,.81),q(.42,.78),q(.5,.985),6),.016,'#c6ad6a',5)
                    if j%12==0:
                        x,y,z=a
                        for k in range(5):
                            t=tau*k/5
                            tube(bez((x,y+1.164,z),(x+.19*cos(t),y+1.204,z+.19*sin(t)),
                                     (x+.172*cos(t),y+1.379,z+.172*sin(t)),
                                     (x+.131*cos(t),y+1.478,z+.131*sin(t)),7),.011,'#bb9657',4)
                        cyl(x,y+1.724,z,.042,.009,.123,'#d4bb7e',6)
    # Slender hanging sprays of amber leaves beneath the principal platforms.
    with material('Garden'):
        for x,y,z,r in [(-4,20,-9,8.2),(14,17,-1,5.7),(-17,13,10,6.1)]:
            for k in range(22):
                t=u(0,pi)
                X=x+r*cos(t)
                Z=z+r*sin(t)
                L=u(.42,2.35)
                path=[(X+.072*sin(i*.48),y-.17-L*i/14,Z+.057*cos(.68*i)) for i in range(15)]
                tube(path,.014,'#7b673b',4)
                for j,(a,b,c) in enumerate(path):
                    d=(-1)**j*u(.086,.19)
                    quad((a,b,c),(a+.51*d,b-.111,c+.067),
                         (a+d,b-.211,c+.042),(a+.69*d,b-.084,c),
                         pick(['#aa842a','#bda74d','#a28234','#cfad44']))
    return keep


def fern(x,y,z,s):
    with transform(x,y,z,0,s):
        for i in range(7):
            t=i*2.398
            h=u(.28,.82)
            span=u(.23,.62)
            c=pick(['#556d32','#426437','#688438','#879733'])
            def path(f,a=0):
                return (span*f*cos(t)-a*sin(t),h*(2*f-1.34*f*f)-.023,span*f*sin(t)+a*cos(t))
            tube([path(k/6) for k in range(7)],[.011,.01,.008,.007,.006,.005,.002],c,3)
            for j in range(2,10):
                f=j*.094
                for sign in (-1,1):
                    w=.096*sign*sin(pi*f)
                    quad(path(f),path(f+.03,w*.71),path(f+.109,w),path(f+.048,w*.31),
                         tint(c,u(.89,1.17)))


def bark_gardens(vertices,faces):
    # Start each trail at a point on a real bark face. Fold the vine back
    # into the timber at both ends, varying its spread with the face size.
    p=vertices['xyz'][faces[vertices['finish'][faces[:,0],2]==143]]
    x,y,z=p.mean(axis=1).T
    normal=np.cross(p[:,1]-p[:,0],p[:,2]-p[:,0])
    area=np.linalg.norm(normal,axis=1)
    towards=np.array([2.18,3.78,9.47])-p.mean(axis=1)
    selected=(np.sum(normal*towards,axis=1)>0)&(area>.57)
    selected &= (y>1.4)&(y<7.65)&(abs(x)<8)&(z>-6)&(z<7.68)
    with material('Garden'):
        for k in np.flatnonzero(selected):
            if rng.random()>.29:
                continue
            a,b,c=p[k][p[k,:,1].argsort()]
            direction=normal[k]/area[k]
            anchor=.67*a+.33*b
            tip=.67*c+.33*b
            path=[]
            for j in range(13):
                t=j/12
                q=anchor*(1-t)+tip*t
                q=q+direction*(.048*sin(pi*t)-.011)+.073*sin(8.6*t)*(b-q)
                path.append(q)
                if j%2==1:
                    X,Y,Z=q
                    d=u(.043,.096)*(-1)**(j//2)
                    quad(q,(X+d*.38,Y+.007,Z+.071),(X+d,Y-.142,Z+.111),
                         (X,Y-.077,Z+.031),pick(['#537137','#698844','#727f35']))
            tube(path,.013,'#586031',4)
    with material('Cloth'):
        for k in np.flatnonzero(selected):
            if rng.random()>.076:
                continue
            a,b,c=p[k]
            for j in range(4):
                X,Y,Z=(a*(.23+j*.075)+b*.34+c*(.43-j*.075))
                r=u(.068,.17)
                ell(X,Y,Z,r,.035,r,'#9e8a66',8,3)
                ell(X,Y+.019,Z,.89*r,.041,.92*r,'#775331',8,4)


def fangorn():
    from road_middle import height,river
    # Use the baked landscape's bank function to set roots below the surface.
    z = np.array([u(-8,7.1) for _ in range(56)])
    x = river(z)+np.array([pick([-1,1])*u(1.31,3.85) for _ in z])
    y = height(x,z,18)
    with material('Garden'):
        for a,b,c in zip(x,y,z):
            if b>.15:
                fern(a,b-.082,c,u(.89,1.79))
        # Fronds on the fallen log are smaller than those on the banks.
        for j in range(9):
            t=u(.24,.98)
            fern(-4+3.85*t,1.636+.306*t,-.96+1.67*t,u(.42,.84))
    with material('Cloth'):
        for t in [.29,.37,.7,.93,1.16]:
            for j in range(6):
                f=t+u(-.064,.064)
                x,y,z=-4+3.85*f,1.22+.37*f+u(-.158,.23),-.96+1.67*f+.408
                r=u(.043,.144)
                ell(x,y,z,r,.035,r*.883,'#b8a674',9,4)
                ell(x,y+.011,z,.87*r,.041,.76*r,'#93562c',8,4)
    # Lichens follow the underside of the trunk instead of floating in air.
    with material('Garden'):
        for _ in range(35):
            t=u(.29,1.11)
            x,y,z=-4+3.85*t,.928+.37*t,-.96+1.67*t+.227
            tube([(x,y+.07,z),(x-.023,y-.13,z+.031),(x+.015,y-u(.27,.63),z+.078)],
                 [.022,.029,.003],pick(['#43663e','#6f8039','#4c692f']),4)


def load(path):
    raw = gzip.decompress(path.read_bytes())
    n,m = struct.unpack_from('<II',raw)
    assert len(raw)==8+n*32+m*4 and m%3==0
    v=np.frombuffer(raw,bake.VERTEX,n,8)
    f=np.frombuffer(raw,'<u4',m,8+n*32).reshape(-1,3)
    assert np.isfinite(v['xyz']).all() and np.isfinite(v['normal']).all()
    assert f.max()<n
    return v,f


def build(number, path, dest):
    v,f=load(path)
    assert (len(v),len(f))==BASE[number], 'Use the unmodified atlas bake'
    rng.seed(83723+number)
    groups.clear()
    vertices,indices=[v],[]
    if number<17:
        keep,cap,depth=blocks(number,v,f)
        stones=Paving()
        vv,ff=stones.lay(number,cap,depth)
        vertices.append(vv)
        indices.append(ff+len(v))
        [shire,bree,weathertop,durin][number-13]()
        print(number,len(stones.v),'dressed blocks')
    elif number==17:
        keep=lorien(v,f)
    else:
        keep=np.ones(len(f),bool)
        fangorn()
        bark_gardens(v,f)
    indices.insert(0,f[keep])
    for params in atlas.paint(groups,0):
        vv,ff=bake.bake_part(*params)
        indices.append(ff.reshape(-1,3)+sum(map(len,vertices)))
        vertices.append(vv)
    v=np.concatenate(vertices)
    f=np.concatenate(indices)
    # Discard vertices left unreferenced by the original stone and timber faces.
    live=np.zeros(len(v),bool)
    live[f]=True
    lookup=np.cumsum(live,dtype='<u4')-1
    v=v[live]
    f=lookup[f]
    print(number,len(v),'vertices',len(f),'faces')
    out=dest.with_suffix('.part')
    with out.open('wb') as file, gzip.GzipFile(filename=dest.stem,fileobj=file,mode='wb',
                                               compresslevel=6,mtime=0) as stream:
        stream.write(struct.pack('<II',len(v),f.size))
        stream.write(v.tobytes())
        stream.write(f.tobytes())
    verify(number,out)
    out.replace(dest)


def verify(number,path):
    v,f=load(path)
    assert len(f)>BASE[number][1]
    assert np.all(v['finish'][f][:,:,2]==v['finish'][f[:,0],2,None])
    if number<17:
        expected={13:31,14:3493,15:249,16:49}[number]
        assert np.count_nonzero(v['finish'][:,2]==68)==24*expected
    print(path.name,'verified')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path)
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--output',type=Path,default=ROOT/'Worlds')
    args=parser.parse_args()
    if args.write and args.source is None:
        parser.error('Set --source to the unmodified atlas directory')
    for number in BASE:
        name=f'Road{number}.mesh.gz'
        if args.write:
            build(number,args.source/name,args.output/name)
        else:
            verify(number,args.output/name)
