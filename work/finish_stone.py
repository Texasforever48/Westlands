"""Clean the terrace caps and give individually modelled paving stones local UVs.

Use on the packed mesh after baking. With no argument, verify both checked-in
worlds. Pass --write to finish newly baked meshes in Worlds.
"""
from pathlib import Path
import argparse
import gzip
import random
import struct
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
VERTEX = np.dtype([('p', '<f4', 3), ('n', '<f4', 3), ('color', 'u1', 4), ('tag', 'u1', 4)])
PAVER, MORTAR, ASHLAR = 68, 69, 70
# The foundation boxes and the projecting dressed stone caps share a top
# plane. Only the exposed, larger cap may contribute to colour or shadow.
# Each record is (centre X, centre Z, elevation, width, depth, overhang).
TERRACES = {
    'Coast': [(.5, 32, 2.146, 41, 14, .285), (0, 45, 2.14, 31.2, 17.8, .285),
              (0, 65, 12.15, 46, 24, .285), (0, 76.1, 12.125, 30, 18, .285)],
    'Valley': [(0, 55, 8.6, 34, 18, .32), (0, 2, 8.6, 32, 20, .32),
               (0, -16.12, 12.6, 22, 16.28, .32)]
}


def remove_rose_overlays(vertices, faces, keep):
    """The compass roses are now part of the paving material in Light.metal."""
    p = vertices['p']
    for height, centre, radius in [(2.174, 29.41, 3.13), (12.166, 61.25, 4.46)]:
        # Include the pin and bezel. Their bases otherwise float over the stones.
        inside = (p[:, 0]**2 + (p[:, 2] - centre)**2 <= (radius + .001)**2)
        inside &= (p[:, 1] > height - .002) & (p[:, 1] < height + .018)
        selected = inside[faces].all(axis=1)
        if not selected.any():
            continue
        tags = vertices['tag'][faces[selected, 0]]
        counts = np.unique(tags, axis=0, return_counts=True)
        expected = {(0, 0, 0, 0): 268, (0, 0, 65, 0): 8,
                    (0, 9, 0, 0): 124, (0, 9, 65, 0): 784}
        if dict(zip(map(tuple, counts[0]), counts[1])) != expected:
            raise ValueError(f'Review the compass geometry at {centre}')
        keep[selected] = False


def courses(bounds, cap, start):
    """Lay courses of cut stone above a recessed mortar bed, preserving baked light."""
    x, z, y, width, depth, lip = bounds
    rng = random.Random(round((z + 120) * 1000))
    left, right = x-width/2-lip, x+width/2+lip
    front, back = z-depth/2-lip, z+depth/2+lip
    rows = max(1, round((back-front)/.64))
    course = (back-front)/rows
    corners = cap['p'][:, (0,2)]
    colours = cap['color'][:, :3].astype(float)
    stones, indices = [], []
    for row in range(rows):
        low, high = front + course*row, front + course*(row+1)
        cuts = [left]
        while right - cuts[-1] > 1.64:
            size = rng.uniform(.93,1.51) if len(cuts)>1 or row%2==0 else rng.uniform(.43,.83)
            cuts.append(min(right-.51, cuts[-1]+size))
        cuts.append(right)
        for a, b in zip(cuts, cuts[1:]):
            weights = np.where(corners[:,0] < x, right-(a+b)/2, (a+b)/2-left)
            weights *= np.where(corners[:,1] < z, back-(low+high)/2, (low+high)/2-front)
            tint = (weights @ colours) / weights.sum()
            top = y + rng.uniform(-.0018,.0018)
            seed = rng.randrange(255)
            # Each corner loses a different amount of stone to wear.
            ends = [rng.uniform(.006,.019) + .031*rng.random()**7 for _ in range(4)]
            stone = np.zeros(16, dtype=VERTEX)
            for level in (0,1):
                inset = .003 if not level else rng.uniform(.011,.019)
                l, r, f, k = a+inset, b-inset, low+inset, high-inset
                for i, (X,Z) in enumerate([(l,f+ends[0]), (l,k-ends[1]), (l+ends[1],k),
                                          (r-ends[2],k), (r,k-ends[2]), (r,f+ends[3]),
                                          (r-ends[3],f), (l+ends[0],f)]):
                    v = stone[i+8*level]
                    u, t = (X-a)/(b-a), (Z-low)/(high-low)
                    v['p'] = (X, top if level else y-.018, Z)
                    v['n'] = (0,1,0)
                    v['tag'] = (round(255*u),round(255*t),ASHLAR,0)
                    v['color'][:3] = np.rint(tint * (1. if level else .51))
                    v['color'][3] = seed
            q = start + len(stones)*16
            for i in range(8):
                j = (i+1)%8
                indices.extend([(q+i,q+j,q+8+j), (q+i,q+8+j,q+8+i)])
            for i in range(1,7):
                indices.append((q+8,q+8+i,q+9+i))
            stones.append(stone)
    return np.concatenate(stones), np.asarray(indices,dtype='<u4')


def finish(name, write):
    path = ROOT / 'Worlds' / (name + '.mesh.gz')
    with gzip.open(path, 'rb') as src:
        count, indices = struct.unpack('<II', src.read(8))
        vertices = np.frombuffer(src.read(count * 32), dtype=VERTEX)
        faces = np.frombuffer(src.read(), dtype='<u4').reshape(-1, 3).copy()
    assert faces.size == indices and faces.max() < count
    points = vertices['p'][faces]
    lo, hi = points.min(axis=1), points.max(axis=1)
    x, y, z = ((lo + hi) * .5).T
    w, h, d = (hi - lo).T
    keep = np.ones(len(faces), dtype=bool)
    plazas = []
    upper = name == 'Valley' and np.any(vertices['tag'][:, 2] == 72)
    for bounds in TERRACES[name]:
        cx, cz, height, width, depth, lip = bounds
        if upper and cz == -16.12:
            cx, height = -6, 15.8
        level = (abs(x - cx) < .0001) & (abs(z - cz) < .0001) & (abs(y - height) < .0001) & (h < .0001)
        base = level & (abs(w - width) < .0001) & (abs(d - depth) < .0001)
        tiled = cz in (32,65,55,2)
        mask = (abs(x - cx) < .0001) & (abs(z - cz) < .0001) & (h < .0001)
        mask &= (abs(w - width - 2*lip) < .0001) & (abs(d - depth - 2*lip) < .0001)
        face = mask & (abs(y - height) < .0001)
        if tiled and not face.any():
            bed = mask & (abs(y - height + .015) < .0001)
            if bed.sum() != 2 or not np.all(vertices['tag'][faces[bed],2] == MORTAR):
                raise ValueError('Missing mortar bed')
            face = bed
        elif tiled:
            plazas.append((bounds, np.flatnonzero(face)))
        if face.sum() != 2 or base.sum() not in (0, 2):
            raise ValueError(f'Review {name} cap at {cx}, {cz}')
        keep[base] = False

    tags = vertices['tag'][faces[:, 0]]
    if name == 'Valley':
        # The individual stones stop at the inlaid margins of the bridge.
        centre = 3.4*np.sin(np.pi*(z-12)/34)**2 if upper else 0
        blocks = ((z > 12) & (z < 46) & (abs(x-centre) < 2.30) &
                  (abs(d - .472) < .001) & (w > .1) & (w < 2.4) &
                  (abs(y - (8.6 + 2.2*np.sin(np.pi*(z - 12)/34))) < .003))
    else:
        remove_rose_overlays(vertices, faces, keep)
        quay = ((z > -3) & (z < 25.57) & (abs(x-5.8+.0093*(z-5)**2) < 3.25) &
                (abs(y-2.15) < .012) & (d > .44) & (d < .57))
        stairs = ((z > 34) & (z < 53) & (abs(x) < 5.44) & (d > .32) & (d < .39) &
                  (abs(y - (2.15 + (z-34)*10/19)) < .17))
        blocks = (quay | stairs) & (h < .001) & (w > .32) & (w < 1.94)
    blocks &= ((tags[:, 2] == (65 if name == 'Coast' else 0)) | (tags[:, 2] == PAVER))
    blocks &= (tags[:, 3] == 0)
    # The quay curves. The halves of a skewed slab can straddle the
    # selection boundary, so classify and process each quad as a unit.
    starts = (faces[:-1,0] == faces[1:,0]) & (faces[:-1,2] == faces[1:,1])
    pairs = np.flatnonzero(starts & (blocks[:-1] | blocks[1:]))
    blocks[:] = False
    blocks[pairs] = True
    blocks[pairs+1] = True
    if not keep.all() and not write:
        raise ValueError(f'{name} still has overlapping terrace or inlay faces')
    if (tags[blocks, 2] == PAVER).all() and keep.all() and blocks.sum() > 300 and not plazas:
        assert np.count_nonzero(tags[:,2] == ASHLAR) > 20000
        print(name, 'verified', blocks.sum()//2, 'dressed blocks, no duplicate terrace tops')
        return
    if not write:
        raise ValueError(f'{name} has unfinished slabs')

    # Split the four top vertices from the bevels to keep all other finishes
    # intact. The first two mask bytes carry UV and colour alpha is a stone seed.
    added = []
    total = 0
    for k in pairs:
        pair = faces[k:k+2]
        if not blocks[k+1] or len(np.unique(pair)) != 4:
            raise ValueError(f'Missing quad at triangle {k}')
        keys, local = np.unique(pair.ravel(), return_inverse=True)
        quad = vertices[keys].copy()
        pos = quad['p']
        top = np.argsort(pos[:,2], kind='stable')
        for row in [0, 1]:
            ids = top[2*row:2*row+2]
            ids = ids[np.argsort(pos[ids,0])]
            quad['tag'][ids,0] = [0,255]
            quad['tag'][ids,1] = row*255
        quad['tag'][:,2] = PAVER
        quad['color'][:,3] = (k * 73 + k//19) % 251
        pair[:] = count + total + local.reshape(2,3)
        added.append(quad)
        total += 4
    if total < 600:
        raise ValueError('Incomplete paving layout')
    extra = []
    for bounds, pair in plazas:
        keys, local = np.unique(faces[pair].ravel(),return_inverse=True)
        bed = vertices[keys].copy()
        bed['p'][:,1] -= .015
        bed['tag'][:,2] = MORTAR
        faces[pair] = count + total + local.reshape(2,3)
        added.append(bed)
        total += len(bed)
        stones, triangles = courses(bounds, bed, count + total)
        total += len(stones)
        added.append(stones)
        extra.append(triangles)
        print(name, 'terrace at', bounds[1], len(stones)//16, 'bevelled slabs')
    trimmed = np.concatenate([faces[keep]] + extra)
    print(name, 'removed', (~keep).sum(), 'overlapping triangles and mapped', len(pairs), 'stones')
    temp = path.with_suffix('.part')
    with temp.open('wb') as raw, gzip.GzipFile(filename=path.stem, fileobj=raw, mode='wb', compresslevel=6, mtime=0) as out:
        out.write(struct.pack('<II', count + total, trimmed.size))
        out.write(vertices.tobytes())
        out.write(np.concatenate(added).tobytes())
        out.write(trimmed.tobytes())
    temp.replace(path)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    for world in TERRACES:
        finish(world, args.write)
