"""Fit the tower and library stonework, then add castings and planting.

Run after finish_stone.py on the packed worlds. To reproduce this pass from
v2.4.2, unpack that revision's two .mesh.gz files into a source directory
and use --source DIRECTORY. Only --write replaces the installed meshes.
"""
import argparse
import gzip
import struct
import sys
from math import sin, cos, pi, tau
from pathlib import Path
from random import Random

import numpy as np

from finish_stone import ROOT, ASHLAR, PAVER, MORTAR, VERTEX, courses
from geo import group, groups, transform, beam, tube, bez, ell, tri, quad, cyl, box
from river_bridge import h, leaf, POST

sys.path.insert(0, str(ROOT / 'game'))
import atlas
import bake


class World:
    def __init__(self, source, name):
        self.name = name
        self.path = ROOT / 'Worlds' / (name + '.mesh.gz')
        self.rng = Random(128653)
        with gzip.open(source / self.path.name, 'rb') as data:
            count, size = struct.unpack('<II', data.read(8))
            self.v = np.frombuffer(data.read(count * 32), dtype=VERTEX)
            self.f = np.frombuffer(data.read(), dtype='<u4').reshape(-1, 3).copy()
        assert self.f.size == size and self.f.max() < count
        p = self.v['p'][self.f]
        self.lo, self.hi = p.min(axis=1), p.max(axis=1)
        self.x, self.y, self.z = ((self.lo + self.hi) / 2).T
        self.width, self.height, self.depth = (self.hi - self.lo).T
        self.kind = self.v['tag'][self.f[:, 0], 2]
        self.keep = np.ones(len(self.f), dtype=bool)
        self.extra, self.triangles = [], []
        self.offset = count

    def add(self, verts, faces):
        self.extra.append(verts)
        self.triangles.append(np.asarray(faces, dtype='<u4').reshape(-1, 3) + self.offset)
        self.offset += len(verts)

    def fit(self, mask, divisions, expected):
        """Replace selected planar tops, keeping every riser and side intact."""
        rows = np.flatnonzero(mask).reshape(-1, 2)
        assert len(rows) == expected
        for pair in rows:
            a, b = pair
            assert b == a + 1 and np.array_equal(self.lo[a], self.lo[b])
            assert np.array_equal(self.hi[a], self.hi[b])
            v = self.v[np.unique(self.f[pair])].copy()
            assert len(v) == 4
            # The chamber already has a dark solid underlay. Recess tread
            # tops behind the new flags to form a bed for their joints.
            if divisions > 1:
                v['p'][:, 1] -= .015
                v['tag'][:, 2] = MORTAR
                self.add(v, np.searchsorted(np.unique(self.f[pair]), self.f[pair]))
            self.keep[pair] = False
            x, y, z = self.lo[a]
            w, _, d = self.hi[a] - self.lo[a]
            color = v['color'][:, :3].mean(axis=0)
            cuts = np.linspace(x, x+w, divisions+1)
            for i in range(1, divisions):
                cuts[i] += self.rng.uniform(-.184, .184)
            for l, r in zip(cuts[:-1], cuts[1:]):
                self.slab(l, r, z, z+d, y, color)

    def slab(self, left, right, front, back, y, color):
        """Eight irregular corners, with independent wear on the upper course."""
        rand = self.rng.uniform
        seed = self.rng.randrange(255)
        tone = color * rand(.903, 1.071)
        worn = [rand(.007, .03) + .054 * self.rng.random()**5 for _ in range(4)]
        v = np.zeros(16, dtype=VERTEX)
        for level, lip in enumerate([.002, rand(.011, .022)]):
            l, r, f, b = left+lip, right-lip, front+lip, back-lip
            ring = [(l, f+worn[0]), (l, b-worn[1]), (l+worn[1], b), (r-worn[2], b),
                    (r, b-worn[2]), (r, f+worn[3]), (r-worn[3], f), (l+worn[0], f)]
            top = y + (rand(-.0014, .0007) if level else -.016)
            for k, (x, z) in enumerate(ring):
                u = (x-left)/(right-left)
                t = (z-front)/(back-front)
                v[k+8*level] = ((x, top, z), (0, 1, 0),
                                (*np.rint(tone * (1 if level else .51)), seed),
                                (round(u*255), round(t*255), ASHLAR, 0))
        faces = []
        for i in range(8):
            j = (i+1) % 8
            faces.extend([(i, j, j+8), (i, j+8, i+8)])
        faces.extend((8, 8+i, 9+i) for i in range(1, 7))
        self.add(v, faces)

    def bed(self, y, width, depth):
        # Split only the bed vertices. Stone walls share some of the corners.
        mask = ((abs(self.y-y) < .0001) & (self.height < .0001) &
                (abs(self.width-width) < .001) & (abs(self.depth-depth) < .001))
        assert mask.sum() == 2
        keys, local = np.unique(self.f[mask].ravel(), return_inverse=True)
        v = self.v[keys].copy()
        v['tag'][:] = (0, 0, MORTAR, 0)
        self.f[mask] = self.offset + local.reshape(-1, 3)
        self.extra.append(v)
        self.offset += len(v)

    def valley(self):
        self.bed(12.60, 22.64, 16.92)
        hall = ((abs(self.y-12.62) < .0001) & (self.height < .0001) &
                (abs(self.width-22) < .001) & (abs(self.depth-16) < .001))
        assert hall.sum() == 2
        cap = self.v[np.unique(self.f[hall])]
        self.keep[hall] = False
        flags, triangles = courses((0, -16, 12.62, 22, 16, 0), cap, 0)
        flags['p'][flags['p'][:, 1] < 12.61, 1] -= .0024
        self.add(flags, triangles)
        stairs = ((abs(self.y - (8.6+(3-self.z)*4/11+1/12)) < .001) &
                  (self.height < .001) & (abs(self.width-8.2) < .001))
        self.fit(stairs, 6, 24)
        valley_details()

    def tower(self):
        # Each flag on the causeway is an eight-triangle fan. Preserve
        # the original chipped kerbs, split seams and irregular fractures.
        flat = ((abs(self.y-2) < .03) & (self.height == 0) & (abs(self.x) < 5.51)
                & (self.z > 38) & (self.z < 108) & (self.kind == 0))
        ids = np.flatnonzero(flat)
        centres = self.v['p'][self.f[:, 2]]
        first = ids[(centres[ids] == centres[ids+35]).all(axis=1)]
        fans = first[:, None] + np.arange(8)*5
        assert len(fans) == 456 and flat[fans].all()
        assert np.all(centres[fans] == centres[first, None])
        for fan in fans:
            old, local = np.unique(self.f[fan].ravel(), return_inverse=True)
            v = self.v[old].copy()
            p = v['p'][:, (0, 2)]
            v['tag'][:, :2] = np.rint((p-p.min(axis=0))/np.ptp(p, axis=0)*255)
            v['tag'][:, 2] = PAVER
            v['color'][:, 3] = self.rng.randrange(255)
            self.add(v, local)
        self.keep[fans] = False
        self.bed(11.986, 26, 26)
        steps = ((abs(self.y-(2+10*(39.25-self.z)/26)) < .001) &
                 (self.height < .001) & (abs(self.width-5.148) < .001))
        self.fit(steps, 4, 104)
        chamber = ((abs(self.y-12) < .0001) & (self.height < .001) &
                   (abs(self.width-1.613) < .001) & (abs(self.depth-1.613) < .001))
        self.fit(chamber, 1, 256)
        # The summit table has an existing flat substrate at 83.69.
        for i in range(12):
            for j in range(12):
                x, z = (i-6)*1.671, (j-6)*1.671
                self.slab(x, x+1.671, z, z+1.671, 83.719, np.array([11, 14, 19]))
        tower_details()

    def run(self, write):
        library = 15.8 if np.any(self.kind==72) else 12.6
        if np.any((self.kind==MORTAR) & (abs(self.y-(library if self.name=='Valley' else 11.986))<.0001)
                  & (self.width>20) & (self.depth>14)):
            print(self.name, 'already fitted')
            return
        groups.clear()
        if self.name == 'Valley':
            self.valley()
        else:
            self.tower()
        for name, xyz, rgba, attrs, indices in atlas.paint(groups, 0):
            v, f = bake.bake_part(name, xyz, rgba, attrs, indices)
            self.add(v.view(VERTEX), f)
        added = np.concatenate(self.extra)
        faces = np.concatenate([self.f[self.keep], *self.triangles])
        assert np.isfinite(added['p']).all() and np.isfinite(added['n']).all()
        assert faces.max() < self.offset
        # Guard against duplicating exact face geometry at any material boundary.
        xyz = added['p'][faces[self.keep.sum():] - len(self.v)]
        corners = np.sort(xyz.view('V12').reshape(-1,3), axis=1).view('V36')
        assert len(np.unique(corners)) == len(corners), 'Duplicate face in added stone or fittings'
        print(self.name, 'added vertices', len(added), 'net triangles', len(faces)-len(self.f))
        if not write:
            return
        tmp = self.path.with_suffix('.part')
        with tmp.open('wb') as out, gzip.GzipFile(filename=self.path.stem, fileobj=out, mode='wb',
                                                   compresslevel=6, mtime=0) as data:
            data.write(struct.pack('<II', self.offset, faces.size))
            data.write(self.v.tobytes())
            data.write(added.tobytes())
            data.write(faces.tobytes())
        tmp.replace(self.path)


def trim(y, radius, thick, color, n=48):
    tube([(radius*cos(j*tau/n), y, radius*sin(j*tau/n)) for j in range(n+1)], thick, color, 6)


def valley_details():
    rng = Random(26863)
    rand = rng.uniform
    brass, gold, verdigris = '#b58441', '#dfbc78', '#427470'
    with group('Gold_Archivolt'):
        # A pair of sculpted fans on the crown stone. The bridge's rail
        # is a little over three metres from the centre of the road.
        for side in (-1, 1):
            with transform(side*3.13, 9.85, 29, side*90):
                for sign in [-1, 1]:
                    arc = bez((0, -.38, .13), (sign*.37, -.06, .19),
                              (sign*.49, .18, .15), (sign*1.53, .314, .015), 16)
                    tube(arc, [.059-.0028*j for j in range(17)], gold, 6)
                    for k in range(5):
                        x, y, z = arc[2*k+2]
                        tube(bez((x,y,z), (x+sign*.24,y+.083,z),
                                 (x+sign*.36,y-.066,z), (x+sign*.46,y-.112,z-.05), 6),
                             [.046, .048, .044, .038, .03, .016, .004], brass, 5)
                for r, depth, tone in [(.44,.075,brass),(.375,.134,verdigris),(.327,.154,gold)]:
                    tube([(r*cos(j*tau/36), r*sin(j*tau/36), depth) for j in range(37)],
                         .035, tone, 6)
                for j in range(8):
                    a = j*pi/4
                    for side in [-1, 1]:
                        tri((.082*cos(a),.082*sin(a),.208),(.316*cos(a),.316*sin(a),.155),
                            (.177*cos(a+.291*side),.177*sin(a+.291*side),.168),
                            gold if side == 1 else brass)
                ell(0,0,.202,.112,.112,.074,verdigris,10,6)
        # Hammered vine and collars on the reading stand.
        with transform(0,12.6,-21.67):
            for y, r in [(.098,.797),(.332,.443),(.686,.326),(.963,.606),(1.024,.713)]:
                trim(y, r, .014, gold, 28)
            for k in range(10):
                with transform(angle=36*k+18):
                    for sign in (-1, 1):
                        tube(bez((0,.33,.442),(.198*sign,.53,.37),(.039*sign,.77,.212),
                                 (.134*sign,.96,.576),10),.016,brass,5)
                    ell(0,.586,.362,.043,.074,.024,verdigris,7,5)
                    beam((0,.966,.592),(0,1.012,.702),.025,brass,6)
            for sign in [-1,1]:
                for x in [-.85, -.79, .79, .85]:
                    ell(x,1.079,sign*.618,.018,.018,.015,gold,7,4)
                for y in [1.022,1.14]:
                    beam((-.956,y,.621*sign),(.956,y,.621*sign),.009,brass,6)
    with group('Cloth_Bookmark'):
        with transform(0,12.6,-21.67):
            points = [(.007,1.285,.194),(.009,1.230,.501),(.028,1.168,.592),
                      (.041,1.145,.632),(.023,.96,.641),(.092,.726,.684)]
            for p, q in zip(points, points[1:]):
                quad(p, (p[0]+.041,*p[1:]), (q[0]+.041,*q[1:]), q, '#8e3543')
            tri(points[-1],(.133,.726,.684),(.109,.677,.692),'#8e3543')

    with group('Garden_Bruinen'):
        # Threaded creepers spill out from the parapets and wet masonry
        # by the channel mouths. Leave the centre of the span unobstructed.
        plants = []
        for side in (-1, 1):
            for anchor in (POST[1], POST[4], POST[8], POST[11]):
                for k in range(6):
                    z = anchor + rand(-.94,.94)
                    plants.append((side*3.109,h(z)+.065,z,side,0,rand(.63,2.62)))
        for x, y, z, width in [(-28,11,6.1,4.6),(34,14,6.2,8.4)]:
            for sign in (-1, 1):
                for _ in range(17):
                    plants.append((x+sign*(width/2+rand(.07,3.85)),y+.09,z+.28,0,1,rand(1.47,4.91)))
        for x in [-14.9,-11.9,-5.54,5.48,8.3,14.77]:
            for _ in range(8):
                plants.append((x+rand(-.69,.69),8.67,11.94,0,1,rand(.54,1.996)))
        for x, y, z, dx, dz, length in plants:
            reach = 2.15 if dz and y > 10 else .51 if dz else .279
            point = (x+dx*reach+rand(-.135,.135), y-length, z+dz*reach+rand(-.115,.115))
            path = bez((x,y,z), (x+dx*reach*1.34,y+.396,z+dz*reach*1.34),
                       (x+dx*reach,y-.61*length,z+dz*reach), point, 11)
            tube(path,.012,'#3d4528',4)
            for j,(a,b,c) in enumerate(path):
                for side in [-1,1]:
                    theta = j*2.414+side*1.16
                    leaf(a,b,c,theta,rand(.101,.236),rand(-.18,.035),rand(.052,.107),
                         rng.choice(['#506135','#3a5840','#667744','#768041','#707e3b']))
                if rng.random()<.145:
                    for k in range(5):
                        leaf(a,b,c,k*tau/5,.074,.023,.042,rng.choice(['#ebdfc1','#dcad8e','#c2abca']))
    with group('Petal_FallenLeaves'):
        # A light drift rather than a uniform scatter. The valley has a
        # golden tree on the west side and a green one on the east side.
        for x,z in [(-9.8,4),(-8,50),(8,49)]:
            for _ in range(113):
                angle = rand(0,tau)
                r = rand(2.27,4.14)
                a,c = x+cos(angle)*r,z+sin(angle)*r
                if z > 46 and c < 46.26:
                    continue
                leaf(a,8.605,c,angle+.7,rand(.098,.206),rand(.008,.022),rand(.026,.052),
                     rng.choice(['#a75a25','#b77729','#d4ad4a','#966339','#a58a42']))


def tower_details():
    brass, silver, copper, blue = '#b79359', '#a2aeba', '#806448', '#43516c'
    with group('Gold_Meridian'):
        # The meridian table at the summit. Recesses show bare slate,
        # with low bronze beds, a raised rim and folded metal blades.
        with transform(0,83.739,0):
            for y,r,width,c in [(0,6.66,.057,copper),(.043,6.41,.042,silver),(.025,5.48,.058,brass),
                                (.032,3.727,.039,copper),(.043,1.81,.062,brass),(.098,1.44,.041,silver)]:
                trim(y,r,width,c,96)
            for k in range(48):
                with transform(angle=k*7.5):
                    reach = 6.247 if k%6==0 else 5.997 if k%2==0 else 5.79
                    beam((0,.038,5.589),(0,.034,reach),.036 if k%6 else .065,brass,6)
                    if k%3:
                        continue
                    z = 5.28 if k%6==0 else 3.48
                    for side in (-1, 1):
                        a,b,c,d = (0,.079,1.846),(.342*side,.012,2.614),(0,.053,z),(0,.19,2.514)
                        tri(a,b,d,brass if side==1 else blue)
                        tri(b,c,d,silver if side==1 else copper)
            cyl(0,-.031,0,1.317,1.198,.178,blue,32)
            cyl(0,.135,0,.83,.567,.187,copper,24)
            trim(.29,.635,.036,brass)
            ell(0,.319,0,.443,.135,.443,silver,16,7)
        # Thin twisted edging and twelve green stones on the palantir cup.
        with transform(0,12,-5.5):
            for s in [-1,1]:
                edge=[]
                for i in range(217):
                    t=i*tau/216
                    r=.572+s*.004*cos(t*12)
                    edge.append((r*cos(t),1.428+s*.027*sin(t*12),r*sin(t)))
                tube(edge,.006,brass,5)
            for i in range(12):
                with transform(angle=i*30):
                    ell(0,1.428,.578,.017,.017,.013,silver,8,5)
                    ell(0,1.428,.589,.011,.011,.007,'#4b8379',8,5)
        # Small brass rule, a wax stamp and chained watch on the writing mat.
        with transform(-8.82,12,0,90):
            with transform(-.883,.031,1.447,3.3):
                with transform(-.58,1.103,.533,-4):
                    box(0,0,0,.583,.012,.052,brass)
                    for i in range(29):
                        z=.02 if i%5 else .04
                        box((i-14)*.019,.006,0,.003,.003,z,copper)
                with transform(-1.637,1.097,.39):
                    cyl(0,0,0,.077,.065,.044,copper,12)
                    cyl(0,.043,0,.051,.019,.06,brass,12)
                    ell(0,.149,0,.044,.074,.044,'#964432',9,6)
                with transform(-.824,1.105,.197):
                    cyl(0,0,0,.087,.089,.025,copper,20)
                    trim(.027,.086,.008,brass,24)
                    cyl(0,.024,0,.078,.077,.007,blue,20)
                    for j in range(12):
                        with transform(angle=j*30):
                            beam((0,.032,.056),(0,.032,.071),.002,silver,4)
                    beam((0,.033,0),(.047,.034,.031),.003,brass,5)
                    beam((0,.033,0),(-.026,.034,.013),.004,brass,5)
                    tube(bez((-.088,.021,0),(-.149,.007,-.17),(-.17,.017,.041),
                             (-.203,.015,.144),14),.004,brass,5)
        # Finial collars and crossed supports on the stair lights.
        for side in (-1,1):
            for k in range(7):
                z = 38.51-k*4
                y = 2+10*(39-z)/26
                with transform(side*5.59,y+.9,z):
                    for dy,r,col in [(1.49,.74,copper),(1.671,.709,silver),(2.037,.561,brass)]:
                        trim(dy,r,.037,col,16)
                    for j in range(4):
                        with transform(angle=45+j*90):
                            tube(bez((0,1.736,.613),(.211,1.84,.551),
                                     (.136,2.003,.524),(0,2.175,.51),6),.032,brass,5)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=ROOT / 'Worlds')
    parser.add_argument('--write', action='store_true')
    options = parser.parse_args()
    for world in ('Valley','Tower'):
        World(options.source, world).run(options.write)
