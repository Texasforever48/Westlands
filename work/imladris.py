"""Replace the old buildings, bridge alignment and stair after inset_metals.py.

Use --write to finish Worlds/Valley.mesh.gz, or --raw to make a preview.
Build work/west-ao.dylib first with clang++ -O3 -std=c++17 -dynamiclib.
"""
import argparse
import gzip
import struct
import sys
from math import cos, sin, pi, tau
from pathlib import Path

import numpy as np
from finish_stone import ROOT, VERTEX, courses
from geo import group, groups, tube, beam, box, quad, cyl, bez, ell, transform, tint
import riven
import valley_palaces

sys.path.insert(0, str(ROOT / 'game'))
import atlas
import bake

PEARL, PALE, DOVE, ASH = '#f1efea', '#e4e4e3', '#c3c7cb', '#9198a0'
GOLD = '#cbb17a'
START, LANDING, END, Z = 15.65, 25.60, 42.60, 9.25
HALF, LEVEL = 1.55, 14.25
BAYS = np.linspace(LANDING, END, 5)


def keys(a):
    return np.ascontiguousarray(a.reshape(-1,9)).view('V36').ravel()


def relocate(v,f):
    # The previous archive occupied one contiguous run in the 2.4.2 bake.
    # Verify both ends before replacing it, and compact away the unused vertices.
    assert len(v)==2620480 and len(f)==1353535
    bridge,first,last=1358173,1473705,2264656
    assert np.array_equal(f[528692],np.arange(bridge,bridge+3))
    assert np.array_equal(f[621364],np.arange(first,first+3))
    assert np.array_equal(f[1127643],np.arange(last,last+3))
    keep=(f[:,0]<first)|(f[:,0]>=last)
    assert not np.any((f[keep]>=first)&(f[keep]<last))
    f=gate(v,f[keep])
    f=clear_walk(v,f)
    # Replace the old stair flight, nosings and foundations under the steps.
    later=np.flatnonzero(f[:,0]>=last)
    x,y,z=v['p'][f[later]].transpose(2,0,1)
    stairs=(abs(x)<4.55).all(1)&(z.min(1)>-8.43)&(z.max(1)<3.52)&(y.min(1)>8.19)
    stairs&=(y.max(1)>8.67)|(np.ptp(y,axis=1)<.01)&(y.min(1)>8.616)
    f=np.delete(f,later[stairs],axis=0)
    x,y,z=v['p'].T
    index=np.arange(len(v))
    crossing=((index>=bridge)&(index<first))|((index>=last)&(abs(x)<4.16))
    lane=crossing&(z>12)&(z<46)
    u=(z[lane]-12)*(pi/34)
    x[lane]+=3.4*np.sin(u)**2
    # Transform normals with the inverse transpose of the bridge bend.
    norm=v['n'][lane]
    norm[:,2]-=norm[:,0]*(3.4*pi/34)*np.sin(2*u)
    v['n'][lane]=norm/np.maximum(np.linalg.norm(norm,axis=1,keepdims=True),1e-6)
    # Retain the inlaid floor, reading stand and lamp on the new upper shelf.
    upper=(index>=last)&(abs(x)<12.1)&(z<-7.41)
    x[upper]-=6
    y[upper]+=3.2
    # Cut the new western wall out of the pre-existing rock shelf.
    cut=(index<bridge)&(v['tag'][:,2]==255)&(z>-26.6)&(z<-7)&(x>-18.2)&(x<5.83)
    y[cut]=np.minimum(y[cut],15.31)
    used=np.zeros(len(v),dtype=bool)
    used[f]=True
    return v[used],(np.cumsum(used,dtype='<u4')-1)[f]


def great_stair():
    caps=[]
    with group('Bed_HighStair'):
        for i in range(40):
            t=(i+.5)/40
            y=8.60+(i+1)*.18
            z=3-11*t
            box(0,(8.27+y)/2,z,7.944,y-8.304,.275,DOVE)
            caps.append((0,z,y,7.926,.275,0))
    p=groups['Bed_HighStair'][0]
    p[:,:,0]-=(3-p[:,:,2])*6/11
    with group('Marble_StairWalls'):
        for s in (-1,1):
            x=3.94*s
            for off,r,c in [(-.526,.307,DOVE),(.056,.262,PALE),(.863,.119,PEARL)]:
                beam((x,8.6+off,3),(x-6,15.8+off,-8),r,c,10)
            for j in range(21):
                t=j/20
                cyl(x-6*t,8.6+7.2*t,3-11*t,.122,.077,.882,PALE,8)
            quad((x,8.4,3),(x-6,8.4,-8),(x-6,15.8,-8),(x,8.65,3),DOVE)
            for j in range(6):
                t=j/5
                X,Y,Q=x-6*t,8.6+7.2*t,3-11*t
                cyl(X,Y+.02,Q,.22,.136,1.036,PEARL)
                ell(X,Y+1.11,Q,.148,.227,.148,GOLD)
    return caps


def leaves(args,added):
    source=ROOT/'Worlds'/'ValleyLeaves.mesh.gz'
    with gzip.open(args.foliage or source,'rb') as src:
        count,=struct.unpack('<I',src.read(4))
        plants=np.frombuffer(src.read(),dtype=bake.LEAF)
    assert len(plants)==count
    x,y,z=plants['xyz'].T
    deck=8.60+(LEVEL-8.60)*np.clip((x-START)/(LANDING-START),0,1)
    prune=(x>START-.95)&(x<END+1.45)&(abs(z-Z)<2.53)&(y>deck-1.9)&(y<deck+8)
    plants=np.concatenate([plants[~prune],*added])
    result=struct.pack('<I',len(plants))+plants.tobytes()
    if args.raw:
        args.raw.with_name('ValleyLeaves.mesh').write_bytes(result)
    if args.write:
        store(source,result)


def store(target,data):
    stage=target.with_suffix('.partial')
    with stage.open('wb') as file, gzip.GzipFile(filename=target.stem,fileobj=file,mode='wb',
                                                 mtime=0,compresslevel=6) as stream:
        stream.write(data)
    stage.replace(target)


def gate(v,f):
    with group('Remove'):
        riven.parapet(15.94,12,15.94,-6,8.6)
    old = groups.pop('Remove')[0]
    p = v['p']
    selected = np.flatnonzero(abs(p[f[:,0],0]-15.94)<.3)
    hit = selected[np.isin(keys(p[f[selected]]),keys(old))]
    assert len(hit)==len(old)
    with group('Stone_Gate'):
        riven.parapet(15.94,12,15.94,10.86,8.6)
        riven.parapet(15.94,7.64,15.94,-6,8.6)
    return np.delete(f,hit,axis=0)


def clear_walk(v,f):
    # Set back the ledge under the stair and trim branches above the new walk.
    x,y,z = v['p'].T
    deck = 8.60+(LEVEL-8.60)*np.clip((x-START)/(LANDING-START),0,1)
    verge = (x>START-.57)&(x<END+.78)&(z>6.65)&(z<11.71)
    kinds,wind = v['tag'][:,2:].T
    rock = verge & (kinds==255) & (y<deck+6)
    ceiling = deck-.70+np.maximum(7.80-z,0)*3.06
    y[rock] = np.minimum(y[rock],ceiling[rock])
    branches = verge & (wind>=142) & (z>7.26) & (y>deck-1.6) & (y<deck+7)
    return f[~branches[f].any(axis=1)]


def pier(x):
    # A buttress flares into the rock. Recessed collars catch the spray.
    for y,r,s,h,c in [(-1,1.23,.93,2.21,ASH),(1.21,.93,.74,.46,DOVE),
                      (1.67,.74,.515,8.64,DOVE),(10.31,.52,.72,.32,PALE),
                      (10.63,.77,.77,.17,DOVE),(10.8,.74,.91,.31,PALE)]:
        cyl(x,y,Z,r,s,h,c,16)
    box(x,11.39,Z,1.17,.69,3.02,DOVE)
    for side in (-1,1):
        z = Z+side*1.28
        cyl(x,-.8,z,.85,.446,10.99,ASH,12)
        cyl(x,10.19,z,.46,.69,.95,DOVE,12)
        cyl(x,11.14,z,.73,.73,.16,PALE,12)
        cyl(x,11.3,z,.71,.57,.22,DOVE,12)
        for y in (1.47,1.81,9.92):
            radius=.86-y*.036
            cyl(x,y,z,radius,radius,.126,PALE)


def span(x):
    # Build a full barrel with dressed voussoirs and a projecting archivolt.
    for k in range(19):
        a,b = pi*k/19,pi*(k+1)/19
        def edge(t,r,z):
            return (x+r*cos(t),11.48+1.06*r*sin(t),Z+z)
        l,r = 1.595,1.986 if k!=9 else 2.077
        c = tint(DOVE,.91+.025*((k*17)%7))
        quad(edge(a,l,-1.52),edge(b,l,-1.52),edge(b,l,1.52),edge(a,l,1.52),ASH)
        for s in (-1,1):
            d=s*1.52
            quad(edge(a,l,d),edge(b,l,d),edge(b,r,d),edge(a,r,d),c)
            quad(edge(a,r,d),edge(b,r,d),(x+2.125*cos(b),13.85,Z+d),(x+2.125*cos(a),13.85,Z+d),ASH)
    for s in (-1,1):
        for r,w in ((1.59,.068),(1.93,.052)):
            tube([edge(i*pi/38,r,s*1.524) for i in range(39)],w,PALE,7)


def canopy(x,z,metal):
    # Two nested lancets and a narrow leaf in each spandrel.
    for side in (-1,1):
        foot = x+side*2.125
        if metal:
            tube(bez((foot,17.3,z),(foot,19.08,z+.105),(x+.61*side,19.26,z+.105),
                     (x,20.13,z+.105)),.026,GOLD)
        else:
            tube(bez((foot,17.05,z),(foot,19.21,z),(x+.61*side,19.35,z),
                     (x,20.19,z)),.112,PEARL,8)
            tube(bez((foot,16.96,z),(foot,18.62,z),(x+.49*side,18.89,z),
                     (x,20.16,z)),.061,DOVE)
            tube(bez((foot,17.66,z),(foot-.36*side,18.72,z),(foot-.24*side,19.33,z),
                     (foot,19.86,z)),.048,PALE)
            tube(bez((foot,19.86,z),(foot,19.31,z),(x+.77*side,19.14,z),
                     (x+.52*side,19.10,z)),.051,PEARL)
            tube(bez((foot,16.9,z),(foot,18.42,z),(x+.64*side,19.55,Z),
                     (x,20.56,Z)),.083,PALE,7)


def column(x,z):
    base = [(0,.31),(.21,.31),(.32,.227),(.395,.232),(.54,.164),
            (2.72,.121),(2.896,.177),(3.051,.185),(3.312,.327),(3.41,.31)]
    for i,((y,r),(top,t)) in enumerate(zip(base,base[1:])):
        cyl(x,LEVEL+y,z,r,t,top-y,PALE if i%3==0 else PEARL,12)
    for j in range(6):
        a=j*tau/6
        beam((x+.147*cos(a),14.77,z+.147*sin(a)),
             (x+.112*cos(a),17.05,z+.112*sin(a)),.036,DOVE,6,.026)


def stair():
    flags = []
    step = (LANDING-START)/32
    rise = (LEVEL-8.6)/32
    with group('Bed_Stair'):
        for k in range(32):
            x = START+(k+.5)*step
            y = 8.6+(k+1)*rise
            box(x,y-.475,Z,step,.918,3.13,DOVE)
            flags.append((x,Z,y,step,3.10,0))
        box(34.10,13.96,Z,17,.548,3.26,PALE)
        flags.append((34.1,Z,LEVEL,17,3.09,0))
    with group('Marble_Stair'):
        for s in (-1,1):
            z = Z+s*HALF
            for off,r,c in [(-.74,.187,DOVE),(-.27,.144,PALE),(.13,.102,PEARL),(1.011,.077,PALE)]:
                beam((START,8.6+off,z),(LANDING,LEVEL+off,z),r,c,8)
            quad((START,7.84,z+s*.055),(LANDING,LEVEL-.76,z+s*.055),
                 (LANDING,LEVEL+.125,z+s*.055),(START,8.725,z+s*.055),DOVE)
            for j in range(17):
                x = START+j*step*2
                y = 8.6+j*rise*2
                cyl(x,y+.09,z,.075,.043,.94,PALE,8)
                cyl(x,y+.86,z,.053,.111,.14,PEARL,8)
                if j%2==0:
                    cyl(x,y+1.06,z,.122,.091,.138,PEARL,8)
                    ell(x,y+1.24,z,.087,.156,.087,GOLD)
            for x in (18.9,22.2):
                y = 8.6+(LEVEL-8.6)*(x-START)/(LANDING-START)
                cyl(x,-1,z,.622,.368,y+.39,DOVE,12)
                cyl(x,y-.68,z,.368,.505,.18,PALE)
    return flags

def gallery():
    flags = stair()
    with group('Marble_Arcade'):
        for x in BAYS:
            pier(x)
            for s in (-1,1):
                column(x,Z+s*HALF)
                tube(bez((x,17.39,Z+s*HALF),(x,19.22,Z+s*HALF),
                         (x,19.48,Z+.61*s),(x,20.47,Z)),.091,PEARL,7)
        for start in BAYS[:-1]:
            x = start+2.125
            span(x)
            for s in (-1,1):
                canopy(x,Z+s*HALF,False)
        for s in (-1,1):
            z = Z+s*HALF
            box(34.1,13.78,z,17.28,.15,.36,DOVE)
            box(34.1,14.02,z,17.43,.124,.43,PEARL)
            box(34.1,14.16,z,17.52,.083,.385,DOVE)
        # A small open crown rises above the last bay.
        for j in range(8):
            with transform(END,20.44,Z,j*45):
                tube(bez((0,0,0),(.812,.375,0),(.548,1.679,0),(.06,2.715,0)),
                     [.095-.044*i/12 for i in range(13)],PEARL,7)
                tube(bez((0,.097,0),(.232,.48,0),(.881,.773,0),(.979,.646,0)),.056,PALE)
        cyl(END,22.95,Z,.129,0,1.912,PEARL)
    with group('Stone_Balustrade'):
        for z in (Z-HALF,Z+HALF):
            riven.parapet(LANDING,z,END,z,LEVEL)
        riven.parapet(END,Z+HALF,END,Z-HALF,LEVEL)
    with group('Gold_Vault'):
        for x in BAYS:
            for z in (Z-HALF,Z+HALF):
                cyl(x,17.179,z,.20,.21,.06,GOLD,12)
                cyl(x,14.554,z,.25,.246,.066,GOLD,12)
            if x!=END:
                for s in (-1,1):
                    canopy(x+2.125,Z+s*HALF,True)
                beam((x+2.125,20.56,Z),(x+2.125,19.4,Z),.035,GOLD)
                cyl(x+2.125,19.31,Z,.22,.042,.196,GOLD,8)
                cyl(x+2.125,18.87,Z,.024,.184,.18,GOLD,8)
        for s in (-1,1):
            z = Z+s*HALF
            beam((START,9.685,z),(LANDING,15.335,z),.034,GOLD)
        ell(END,23.48,Z,.163,.279,.163,GOLD)
    with group('Light_Lanterns'):
        for x in BAYS[:-1]:
            ell(x+2.125,19.17,Z,.123,.218,.123,'#fff3b4')
        ell(END,21.58,Z,.268,.556,.268,'#fff3b4')
    return flags


def finish(args):
    groups.clear()
    with gzip.open(args.source,'rb') as stream:
        n,count = struct.unpack('<II',stream.read(8))
        v = np.frombuffer(stream.read(n*32),VERTEX).copy()
        f = np.frombuffer(stream.read(),'<u4').reshape(-1,3).copy()
    assert len(v)==n and f.size==count and f.max()<n
    if np.any(v['tag'][:,2]==72):
        assert np.any(v['tag'][:,2]==73) and v['p'][v['tag'][:,2]==72,0].max()>END
        print('White gallery already present')
        return
    v,f = relocate(v,f)
    flags = gallery()+great_stair()
    valley_palaces.build()
    sprays=[]
    points, indices = [v],[f.ravel()]
    n = len(v)
    for bounds in flags:
        x,z,y,w,d,_ = bounds
        cap = np.zeros(4,dtype=VERTEX)
        cap['p'] = [(x+s*w/2,y,z+t*d/2) for s in (-1,1) for t in (-1,1)]
        cap['color'][:,:3] = [183,184,182]
        stones,ids = courses(bounds,cap,n)
        if z<3.01:
            stones['p'][:,0]-=(3-stones['p'][:,2])*6/11
        points.append(stones)
        indices.append(ids.ravel())
        n += len(stones)
    for data in atlas.paint(groups,args.samples):
        extra,ids = bake.bake_part(*data)
        if data[0].startswith('Marble_'):
            extra['finish'][:] = (0,0,72,0)
        if data[0].startswith('Silver_'):
            extra['finish'][:] = (0,0,73,0)
        if data[0].startswith('Leaf_'):
            sprays.append(bake.foliage(data[1],data[2],data[3],bake.randoms()))
        if data[0].startswith('Bed_'):
            extra['finish'][:] = (0,0,69,0)
        points.append(extra.view(VERTEX))
        indices.append(ids.ravel()+n)
        n += len(extra)
    v = np.concatenate(points)
    f = np.concatenate(indices).astype('<u4')
    assert f.max()<n and f.size%3==0 and np.isfinite(v['p']).all()
    print('Valley:', n,'vertices,',len(f)//3,'triangles')
    output = struct.pack('<II',n,len(f))+v.tobytes()+f.tobytes()
    if args.raw:
        args.raw.write_bytes(output)
    if args.write:
        store(ROOT/'Worlds'/'Valley.mesh.gz',output)
    leaves(args,sprays)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source',type=Path,default=ROOT/'Worlds'/'Valley.mesh.gz')
    parser.add_argument('--write',action='store_true')
    parser.add_argument('--foliage',type=Path)
    parser.add_argument('--raw',type=Path)
    parser.add_argument('--samples',type=int,default=32)
    finish(parser.parse_args())
