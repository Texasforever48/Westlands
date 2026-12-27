"""Finer, area-weighted sprigs on the closest broadleaf trees."""
import numpy as np
import bake

def secondary(tris, colors):
    rng=np.random.default_rng(1730)
    a,b,c=tris.transpose(1,0,2)
    area=np.linalg.norm(np.cross(b-a,c-a),axis=1)*.5
    amount=np.minimum(98,(area*11.42+rng.random(len(area))).astype('i'))
    ix=np.repeat(np.arange(len(tris)),amount)
    result=np.empty(len(ix),dtype=bake.LEAF)
    w=rng.dirichlet([.84,.84,.84],size=len(ix))
    p=np.einsum('ij,ijk->ik',w,tris[ix])
    result['xyz']=p+rng.normal(0,.136,p.shape)
    result['radius']=rng.uniform(.39,.99,len(p))
    chroma=rng.uniform(.61,1.35,len(p))*np.clip(1.+(result['xyz'][:,1]-p[:,1])*.87,.58,1.57)
    result['rgba'][:,:3]=np.rint(colors[ix,:3]*chroma[:,None]*[1.09,1.06,.94]).clip(0,255)
    result['rgba'][:,3]=255
    return result

