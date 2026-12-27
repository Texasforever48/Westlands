"""Bake the untextured harbour GLB to the two packed Metal geometry buffers.

    work/py -B game/bake.py

Meter-space positions, linear UNORM8 colours, and the existing finish mask
are consumed directly by the native renderer. Sea geometry is generated there.
"""
import json
import struct
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
COAST = ROOT / 'build' / 'Coast.mesh'
LEAVES = ROOT / 'build' / 'Leaves.mesh'
VERTEX = np.dtype([('xyz', '<f4', 3), ('normal', '<f4', 3),
                   ('rgba', 'u1', 4), ('finish', 'u1', 4)])
LEAF = np.dtype([('xyz', '<f4', 3), ('radius', '<f4'), ('rgba', 'u1', 4)])
assert VERTEX.itemsize == 32 and LEAF.itemsize == 20


def groups(path):
    raw = path.read_bytes()
    magic, version, length, size, js = struct.unpack_from('<4sIII4s', raw)
    assert (magic, version, length, js) == (b'glTF', 2, len(raw), b'JSON')
    doc = json.loads(raw[20:20+size])
    nbytes, marker = struct.unpack_from('<I4s', raw, 20+size)
    binary = memoryview(raw)[28+size:]
    assert marker == b'BIN\0' and len(binary) == nbytes

    def array(i):
        spec = doc['accessors'][i]
        view = doc['bufferViews'][spec['bufferView']]
        dtype = np.dtype({5121:'u1', 5123:'<u2', 5125:'<u4', 5126:'<f4'}[spec['componentType']])
        cols = {'SCALAR':1, 'VEC3':3, 'VEC4':4}[spec['type']]
        offset = spec.get('byteOffset', 0) + view.get('byteOffset', 0)
        return np.ndarray((spec['count'], cols), dtype, binary, offset,
                          strides=(view.get('byteStride', cols*dtype.itemsize), dtype.itemsize))

    for node in doc['nodes']:
        name = node['name']
        if name == 'Sea_of_Belegaer':
            continue
        if any(k in node for k in ('matrix', 'translation', 'rotation', 'scale')):
            raise ValueError('Expected the baked, world-space export')
        for p in doc['meshes'][node['mesh']]['primitives']:
            a = p['attributes']
            assert p.get('mode', 4) == 4
            verts, colors, finish = (array(a[k]) for k in ('POSITION','COLOR_0','_FINISH'))
            assert colors.dtype == finish.dtype == 'u1' and verts.shape[1] == 3
            faces = array(p['indices']).reshape(-1, 3).astype('i')
            yield name, verts, colors, finish, faces


def packed_rgb(rgb):
    r, g, b = rgb[:, :3].T.astype('u4')
    return (r << 16) | (g << 8) | b


def palette(hex_codes, stone=False):
    """Enumerate baked-AO variants of the known bronze and gilt colours."""
    result = []
    for code in hex_codes:
        srgb = np.array(list(bytes.fromhex(code)), dtype='f') / 255
        # The quay's less saturated metal passes through the same stone
        # white balance as the masonry in the source GLB.
        if stone and np.ptp(srgb) < .215 and srgb[0] > .31:
            l = srgb @ [.33, .55, .12]
            srgb = np.minimum(1., (.034 + l*1.093) * np.array([.989,1.,1.011])).astype('f')
        linear = np.where(srgb<.04045, srgb/12.92, ((srgb+.055)/1.055)**2.4)
        ao = np.linspace(0, .8, 8001)[:, None]
        cc = np.rint(255 * linear * np.exp(-ao * [1.32,1.15,.91]))
        result.append(packed_rgb(cc))
    return np.unique(np.concatenate(result))


GILT = palette(['b79561'], stone=True)
QUAY = palette(['6c5440','635440','867152'], stone=True)
SHIP = palette(['8c6c47','b79b68','98734d'])


def tags(name, xyz, colors, finishes, faces):
    """Per-triangle masks prevent interpolated metal/wood category changes."""
    out = finishes[faces[:, 0]].copy()
    assert np.all(finishes[faces] == out[:, None])
    if name == 'Sea_Birds':
        out[:, 3] = 255
    elif name == 'Outer_Coast':
        out[:, 2] = 245
    elif not np.any(out[:, 3]) and not np.any(out[:, 2] > 128):
        code = packed_rgb(colors)
        if name == 'Last_Ship':
            # The shipwright emits the boarding bridge after the stem.
            assert len(faces)==52960
            out[:,2]=41
            out[30984:35004,2]=30
            metal = np.all(np.isin(code, SHIP)[faces], axis=1) & (out[:, 1] == 60)
        else:
            metal = np.all(np.isin(code, GILT)[faces], axis=1)
            if name in ('White_Quay', 'Stair_of_the_West'):
                # Only raised hardware can use the neutralised metal swatches.
                # This avoids false matches from dark stone and keeps rope tan.
                center = xyz[faces].mean(axis=1)
                x, y, z = center.T
                if name == 'White_Quay':
                    hardware = y > 2.151
                else:
                    floor = np.clip((z-34.) / 19., 0., 1.)*10. + 2.15
                    roundel = ((np.abs(y-12.166) < .003) & (np.hypot(x,z-61.25) < 4.48))
                    roundel |= ((np.abs(y-2.174) < .003) & (np.hypot(x,z-29.41) < 3.16))
                    hardware = roundel | ((y > floor+.15) & (np.abs(x)>5.1))
                metal |= np.all(np.isin(code, QUAY)[faces], axis=1) & hardware
        out[metal & (out[:, 0]==0), 1] = 9
    return out


def norm(x):
    return np.sqrt(np.einsum('ij,ij->i', x, x))


def unite(size, a, b):
    """Connected components of corners joined across smooth manifold edges."""
    parent = np.arange(size, dtype='i')
    while len(a):
        x, y = parent[a], parent[b]
        low, high = np.minimum(x,y), np.maximum(x,y)
        np.minimum.at(parent, high, low)
        while True:
            shortened = parent[parent]
            if np.array_equal(shortened, parent):
                break
            parent = shortened
        pending = parent[a] != parent[b]
        a, b = a[pending], b[pending]
    return parent


def corners(name, points, faces, face_normal, finish):
    """Angle weighted corner normals with crease and non-manifold barriers.

    Coincident vertices have separate colour records in the source file. Only
    matching endpoints of a *shared edge* can smooth: a detached leaf, a mast
    meeting the deck, or two facade details touching at a tip cannot merge.
    """
    positions = np.ascontiguousarray(points + np.float32(0))
    _, inverse = np.unique(positions.view('V12').ravel(), return_inverse=True)
    ids = inverse[faces].ravel()
    start = np.arange(len(ids), dtype='i')
    end = start + 1
    end[2::3] -= 3
    to = ids[end]
    edge = (np.minimum(ids, to).astype('u8') << 32) | np.maximum(ids, to).astype('u8')
    order = np.argsort(edge, kind='stable').astype('i')
    w = edge[order]
    cuts = np.r_[0, np.flatnonzero(w[1:] != w[:-1])+1, len(w)]
    pair = cuts[:-1][np.diff(cuts)==2]
    a, b = order[pair], order[pair+1]
    i, j = a//3, b//3
    # Preserve winding and flat architectural breaks. Do not average opposite
    # normals from double-sided strips or overlapping caps.
    crease = 49.
    if np.any(finish[:,3] == 153):
        crease = 72.
    elif name in ('Last_Ship','Cliff_Faces','Stone_Spurs'):
        crease = 62.
    elif name in ('Ered_Luin','Outer_Coast'):
        crease = 54.
    cos_angle = np.einsum('ij,ij->i', face_normal[i], face_normal[j])
    ok = (ids[a] == to[b]) & (cos_angle > np.cos(np.deg2rad(crease)))
    ok &= np.all(finish[i] == finish[j], axis=1)
    a, b = a[ok], b[ok]
    island = unite(len(ids), np.r_[a, end[a]], np.r_[end[b], b])
    tris = points[faces].astype('d')
    u = np.roll(tris, -1, axis=1) - tris
    v = -np.roll(u, 1, axis=1)
    angles = np.arctan2(norm(np.cross(u,v).reshape(-1,3)), np.einsum('ijk,ijk->ij',u,v).ravel())
    raw = np.repeat(face_normal, 3, axis=0)
    avg = np.column_stack([np.bincount(island, weights=angles*val, minlength=len(ids))
                           for val in raw.T])[island]
    avg /= np.maximum(norm(avg)[:,None], 1e-18)
    # Guard against tightly folded topology and pinched fans.
    revert = np.einsum('ij,ij->i',avg,raw) < .32
    avg[revert] = raw[revert]
    return avg


def bake_part(name, xyz, rgba, finish, faces):
    p = xyz[faces].astype('d')
    n = np.cross(p[:,1]-p[:,0], p[:,2]-p[:,0])
    sq = norm(n)
    ok = np.isfinite(sq) & (sq>1e-14)
    faces = faces[ok]
    n = n[ok] / sq[ok,None]
    material = tags(name, xyz, rgba, finish, faces)
    normals = corners(name, xyz, faces, n, material)
    # Weld equal attributes inside a smoothing island. Sort the resulting
    # vertices by first use for sequential fetches of the single index stream.
    ids = faces.ravel()
    attrs = np.repeat(material,3,axis=0)
    key = np.column_stack([ids.reshape(-1,1).view('u1'), attrs,
                           np.rint(normals*16383).astype('<i2').view('u1')])
    _, first, lookup = np.unique(key.view('V14').ravel(), return_index=True, return_inverse=True)
    order = np.argsort(first)
    forward = np.empty(len(order), dtype='<u4')
    forward[order] = np.arange(len(order), dtype='<u4')
    idx = forward[lookup]
    ix = first[order]
    verts = np.empty(len(ix), dtype=VERTEX)
    verts['xyz'] = xyz[ids[ix]]
    verts['normal'] = normals[ix]
    verts['rgba'] = rgba[ids[ix]]
    verts['finish'] = attrs[ix]
    assert np.all(verts['rgba'][idx] == rgba[ids])
    assert np.all(verts['xyz'][idx] == xyz[ids])
    assert np.all(verts['finish'][idx] == attrs)
    return verts, idx


def randoms():
    # Reproduce the garden stream from west-core.js with a fixed draw order.
    seed = 87
    while True:
        seed = seed * 16807 % 2147483647
        yield seed / 2147483647


def foliage(xyz, rgba, finish, rng):
    source = np.flatnonzero(finish[:,3] == 153)
    result = np.empty(len(source), dtype=LEAF)
    indices = np.empty(len(source), dtype='i')
    shade = np.empty(len(source))
    offset = np.empty((len(source),3))
    radii = np.empty(len(source))
    count = 0
    for i, y in zip(source, xyz[source,1].tolist()):
        if next(rng) > .52:
            continue
        indices[count] = i
        radii[count] = .18 if y < .9 else .26+.75*next(rng)
        shade[count] = .31+.67*next(rng)
        offset[count] = (next(rng)-.5, next(rng)-.5, next(rng)-.5)
        count += 1
    ix = indices[:count]
    out = result[:count]
    out['radius'] = radii[:count]
    out['xyz'] = xyz[ix]+radii[:count,None]*offset[:count]*[.37,.4,.37]
    out['rgba'][:,:3] = np.rint(rgba[ix,:3]*shade[:count,None]).astype('u1')
    out['rgba'][:,3] = rgba[ix,3]
    return out


def verify():
    with COAST.open('rb') as f:
        nv, ni = struct.unpack('<II', f.read(8))
    assert COAST.stat().st_size == 8+32*nv+4*ni and ni%3 == 0
    vertices = np.memmap(COAST, dtype=VERTEX, offset=8, mode='r', shape=(nv,))
    idx = np.memmap(COAST, dtype='<u4', offset=8+32*nv, mode='r', shape=(ni,))
    assert idx.max()<nv and idx.min()==0
    assert np.isfinite(vertices['xyz']).all()
    assert (np.abs(norm(vertices['normal'])-1.) < 2e-6).all()
    mask = vertices['finish']
    assert not np.any(mask[:,2]==197)
    with LEAVES.open('rb') as f:
        count, = struct.unpack('<I', f.read(4))
    assert LEAVES.stat().st_size == 4+20*count
    leaves = np.memmap(LEAVES, dtype=LEAF, offset=4, mode='r', shape=(count,))
    assert np.isfinite(leaves['xyz']).all()
    assert np.all((leaves['radius'] >= .18) & (leaves['radius'] <= 1.01))
    print(f'Coast.mesh   {nv:,} vertices, {ni:,} indices, {ni//3:,} triangles, {COAST.stat().st_size:,} bytes')
    print(f'Leaves.mesh  {count:,} points, {LEAVES.stat().st_size:,} bytes')
    print('Tags (vertices):', {key:int(np.sum(mask[:,k]==v)) for key,k,v in
          [('bronze',1,9),('birds',3,255),('outer',2,245),('wood',1,60),('sail',1,255)]})


def main():
    COAST.parent.mkdir(parents=True, exist_ok=True)
    stream = randoms()
    vertices, indices, leaves = [], [], []
    offset = skipped = 0
    for name, xyz, rgba, flags, faces in groups(ROOT/'work'/'west.glb'):
        v, idx = bake_part(name, xyz, rgba, flags, faces)
        if np.any(flags[:,3] == 153):
            leaves.append(foliage(xyz, rgba, flags, stream))
        vertices.append(v)
        indices.append(idx+np.uint32(offset))
        offset += len(v)
        skipped += len(faces)-len(idx)//3
    with COAST.open('wb') as f:
        f.write(struct.pack('<II',offset,sum(map(len,indices))))
        for block in vertices+indices:
            block.tofile(f)
    with LEAVES.open('wb') as f:
        f.write(struct.pack('<I',sum(map(len,leaves))))
        for block in leaves:
            block.tofile(f)
    print(f'Processed {len(vertices)} groups, omitted sea, skipped {skipped} degenerate faces.')
    verify()


if __name__ == '__main__':
    main()
