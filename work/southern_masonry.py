"""Apply southern architectural finishes to the Road19–24 base meshes.

Run once with NumPy after the original road bake, before packaging. A repeated
run on an already dressed scene verifies its index bounds and skips the bake.
"""
import gzip
import random
import struct
import sys
from math import cos, sin, pi, tau, degrees, radians
from pathlib import Path

import numpy as np

from finish_stone import VERTEX, courses
from geo import box, group, transform, quad, tube, tint, groups, ell, beam

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'game'))
import atlas
import bake

BASE = {19:856630, 20:814027, 21:884818, 22:1046605, 23:988064, 24:752059}


def paving(width, length, colour):
    cap = np.zeros(4, dtype=VERTEX)
    cap['p'] = [(-width/2,0,0), (width/2,0,0), (-width/2,0,length), (width/2,0,length)]
    cap['color'][:,:3] = colour
    return courses((0,length/2,.019,width,length,0),cap,0)


def golden_hall(vertices, rng):
    # Model the overlapping courses of reed along each side of the high roof.
    # Follow the original five planes of the pitch, including the lifted eaves.
    with group('Roof_Bindings'):
        for sign in (-1,1):
            for j in range(1,14):
                u = j/14
                m = int(u*5)/5
                sag = (.55*sin(pi*m)*(1-5*(u-m))+.55*sin(pi*(m+.2))*5*(u-m))
                y = 38.45+8.7906*(1-u)-sag
                x = -1+sign*9.66*u
                points = [(x,y+.041+.27*(k/16)**6,-7+13.54*k/16) for k in range(-16,17)]
                tube(points,.067,tint('#bc8531',rng.uniform(.85,1.08)),5)
    with group('Wood_Bargeboard'):
        for sign in (-1,1):
            for z in (6.57,-20.57):
                for j in range(17):
                    u = (j+.4)/17
                    y = 38.45+8.79*(1-u)-.55*sin(pi*u)+.27
                    x = -1+sign*9.66*u
                    beam((x,y,z),(x-sign*.22,y-.42,z),.101,'#563425',6,.045)
    # Individually cut stair caps along the hillside approach.
    p = vertices['p']
    index = np.flatnonzero((p[:,2]>16) & (abs(p[:,0])<10) & (vertices['tag'][:,2]==0))
    chunks, faces = [], []
    for j in range(146):
        z = 16.42+j*.33
        x = -1-.076*(z-16)+1.13*sin(.18*(z-16))
        ends = p[index]
        ends = ends[(abs(ends[:,2]-z-.195)<.0001)&(abs(ends[:,0]-x-2.55)<.0001)]
        if not len(ends):
            continue
        stone, triangles = paving(5.07,.316,[100,91,69])
        stone['p'] += (x,ends[:,1].max()+.002,z-.158)
        stone['color'][:,3] = (stone['color'][:,3].astype(int)+j*47)%251
        faces.append(triangles+len(chunks)*len(stone))
        chunks.append(stone)
    assert len(chunks)==146
    return np.concatenate(chunks), np.concatenate(faces)


def hornburg():
    slabs, triangles = paving(5.06,37.8,[102,106,103])
    x,y,z = slabs['p'].copy().T
    t = z/37.8
    slabs['p'][:,0] = -19+20*t**1.37+x
    slabs['p'][:,1] = 13.33-10.94*t+y+.018
    slabs['p'][:,2] = 9.1+32*t-1.28*t*x/2.63
    # Graded buttresses, each with its own weather cap and drain.
    with group('Lime_Buttress'):
        for j in range(12):
            a = radians(3.5+j*2.49)
            with transform(1.5+86*sin(a),0,-76+86*cos(a),degrees(a)):
                box(0,4,.41,1.16,10.1,2.3,'#757c77')
                box(0,9.09,.49,1.32,.28,2.45,'#a9aca2')
                box(0,10.13,.28,.78,1.96,1.94,'#878d87')
                box(0,11.06,.87,1.09,.23,1.25,'#9e9e94')
                box(0,10.83,1.271,.34,.18,.07,'#222722')
    return slabs,triangles


def white_city():
    # Projecting white corbels sit below the drip course on the seven walls.
    with group('Lime_Gondor'):
        for level,r in enumerate([63,55,46.2,38.34,30.6,22.6,14.35]):
            y = 9.5+8.36*level
            n = int(r*1.11)
            for j in range(n):
                a = (j+.5)*tau/n
                with transform(r*sin(a),y,r*cos(a),degrees(a)):
                    for side in (-1,1):
                        box(side*1.48,-1.32,.27,.48,.68,.65,'#d0cdbd')
                        box(side*1.48,-1.84,.22,.33,.53,.48,'#bcbcb4')
                    if j%3:
                        for sign in (-1,1):
                            box(.83*sign,-4.8,.365,.21,1.86,.066,'#495257')
                            box(.83*sign,-5.77,.374,.49,.13,.28,'#cccbc2')
                        box(0,-3.66,.29,2.57,.156,.42,'#dddbd6')
                    if j%4==1:
                        box(0,-7.38,.48,4.88,.21,.29,'#e3ded2')
    with group('Gold_Gondor'):
        for i in range(12):
            a = i*tau/12
            with transform(3.36*sin(a),79,-3.2+3.36*cos(a),degrees(a)):
                beam((0,0,0),(0,5.6,0),.088,'#c7a66b',5)


def broken_span(rng):
    # Cut each voussoir separately and lose the lower corners to the river.
    r = .397*10.2
    with group('Lime_Anduin'):
        for k in (-3,-2,-1,1,2,3):
            for side in (-1,1):
                for j in range(19):
                    a,b = (j+.026)*pi/19,(j+.974)*pi/19
                    wide = .698 if j==9 else rng.uniform(.47,.58)
                    col = tint('#b4ac99',rng.uniform(.77,1.1))
                    def wedge(t,outer,z):
                        v = r+(wide if outer else .021)
                        return (10.2*k+v*cos(t),6.73-r+v*sin(t),-12+side*z)
                    back = [wedge(t,d,2.647) for t,d in [(a,0),(a,1),(b,1),(b,0)]]
                    front = [wedge(t,d,2.87+rng.uniform(-.045,.048)) for t,d in [(a,0),(a,1),(b,1),(b,0)]]
                    quad(*front,col)
                    for i in range(4):
                        quad(back[i],back[i-1],front[i-1],front[i],tint(col,.71))
    with group('Rock_Anduin'):
        for j in range(135):
            a = rng.uniform(0,tau)
            d = rng.uniform(.75,3.2)
            s = rng.uniform(.18,.85)
            x = (5.1 if j%2 else -5.1)+cos(a)*d
            ell(x,.21-.125*d,-12+sin(a)*d,s,s*rng.uniform(.55,1.23),s*.76,
                tint('#666255',rng.uniform(.78,1.34)),6,3)


def moon_bridge():
    stones,triangles = paving(3.49,77.60,[27,35,39])
    stones['p'] += (-1,10.312,13.53)
    # Inlaid pale stones flank the dark central causeway.
    with group('Obsidian_Tooth'):
        for side in (-1,1):
            for j in range(54):
                z = 14.11+j*1.424
                box(-1+1.87*side,10.72,z,.46,.72,1.371,'#414550')
                box(-1+1.87*side,11.089,z,.516,.123,1.392,'#555d67')
    with group('Wisp_Causeway'):
        for side in (-1,1):
            for j in range(27):
                x,z = -1+side*1.593,14.72+j*2.848
                for d in (-1,1):
                    beam((x,10.351,z),(x-side*.174,10.351,z+d*.365),.016,'#628a7c',4)
    return stones,triangles


def clinker(vertices,faces,rng):
    # Fused islands of basalt follow the actual molten facets of the cone.
    magma = faces[vertices['tag'][faces[:,0],2]==147]
    triangles = vertices['p'][magma]
    centres = triangles.mean(axis=1)
    near = (centres[:,1]>16)&(centres[:,2]>-22)&(np.linalg.norm(centres[:,[0,2]]-[0,-20],axis=1)>14)
    centres = centres[near]
    with group('Rock_Crust'):
        for x,y,z in centres[::3]:
            scale = rng.uniform(.06,.38)
            ell(x,y+.007,z,scale*1.22,scale*.61,scale*.95,
                tint('#423330',rng.uniform(.59,1.27)),5,3)


def finish(i):
    path = ROOT/'Worlds'/f'Road{i}.mesh.gz'
    with gzip.open(path,'rb') as stream:
        n,count = struct.unpack('<II',stream.read(8))
        vertices = np.frombuffer(stream.read(32*n),dtype=VERTEX)
        faces = np.frombuffer(stream.read(),dtype='<u4').reshape(-1,3)
    assert faces.size==count and faces.max()<n and len(vertices)==n
    if n!=BASE[i]:
        if n<BASE[i] or faces.max()<BASE[i]:
            raise ValueError('Unexpected source '+str(i))
        print(i,'already finished')
        return
    groups.clear()
    rng = random.Random(i*374)
    additions = {19:lambda:golden_hall(vertices,rng),20:hornburg,21:white_city,
                 22:lambda:broken_span(rng),23:moon_bridge,24:lambda:clinker(vertices,faces,rng)}
    geometry = additions[i]()
    points,index = [vertices],[faces.ravel()]
    if geometry is not None:
        slabs,tri = geometry
        points.append(slabs)
        index.append(tri.ravel()+n)
        n += len(slabs)
    for data in atlas.paint(groups,0):
        extra,ids = bake.bake_part(*data)
        points.append(extra.view(VERTEX))
        index.append(ids.ravel()+n)
        n += len(extra)
    v = np.concatenate(points)
    f = np.concatenate(index).astype('<u4')
    assert len(v)==n and np.isfinite(v['p']).all() and f.max()<n and f.size%3==0
    print(i,'added',len(v)-BASE[i],'vertices and',(len(f)-count)//3,'faces')
    scratch = path.with_suffix('.partial')
    with scratch.open('wb') as file, gzip.GzipFile(filename=path.stem,fileobj=file,mode='wb',mtime=0,compresslevel=6) as stream:
        stream.write(struct.pack('<II',n,len(f)))
        stream.write(v.tobytes())
        stream.write(f.tobytes())
    scratch.replace(path)


if __name__=='__main__':
    for number in range(19,25):
        finish(number)
