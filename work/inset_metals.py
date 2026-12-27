"""Retire raised veneer from the inland dials after running finish_inland.py.

The analytic outlines in Light.metal are evaluated directly on the stone.
Inspect with no arguments. Use --write to apply to a freshly dressed world.
"""
import argparse
import gzip
import struct
import numpy as np
from finish_stone import ROOT, VERTEX


def finish(name, write):
    path = ROOT / 'Worlds' / (name+'.mesh.gz')
    with gzip.open(path,'rb') as src:
        n, size = struct.unpack('<II',src.read(8))
        v = np.frombuffer(src.read(n*32),dtype=VERTEX)
        f = np.frombuffer(src.read(),dtype='<u4').reshape(-1,3)
    assert size == f.size and f.max() < n
    x,y,z = v['p'].T
    _,metal,kind,wind = v['tag'].T
    keep = np.ones(len(f),dtype=bool)

    def remove(inside, expected, label):
        hit = inside[f].all(axis=1)
        count = int(hit.sum())
        print(label, count, 'of', expected, 'overlay triangles')
        if count not in (0,expected):
            raise ValueError('Check the boundary of '+label)
        keep[hit] = False

    if name=='Tower':
        remove((abs(y-12.015)<.0001) & (x*x+(z+5.5)**2<4.29**2) &
               (kind==0) & (wind==0), 1792, 'Orthanc dial')
    else:
        remove((abs(y-8.626)<.023) & (x*x+(z-6.93)**2<3.28**2) &
               (kind==0) & (metal==9), 2336, 'Courtyard flower')
        deck = 8.6+2.2*np.sin((z-12)*np.pi/34)
        remove((y>deck+.004) & (y<deck+.012) & (x*x+(z-29)**2<1.24**2) &
               (kind==0) & (metal==9), 1056, 'Bridge leaves')
        for i in range(3):
            remove((abs(y-12.628)<.0001) & (x*x+(z+10.7+i*3.53)**2<1.36**2) &
                   ((metal==9)|(kind==105)|(kind==157)), 208, 'Library star '+str(i+1))
    if keep.all():
        return
    if not write:
        raise ValueError('Overlays are still present in '+name)
    faces = f[keep]
    temporary = path.with_suffix('.inset')
    with temporary.open('wb') as file, gzip.GzipFile(filename=path.stem,mode='wb',fileobj=file,mtime=0,compresslevel=6) as dst:
        dst.write(struct.pack('<II',n,faces.size))
        dst.write(v.tobytes())
        dst.write(faces.tobytes())
    temporary.replace(path)


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    for place in ('Valley','Tower'):
        finish(place,args.write)
