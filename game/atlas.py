"""Pack geo groups into Metal buffers, preserving indexed material boundaries."""
from pathlib import Path
import ctypes as c,struct,sys,numpy as np
import bake
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'work'))
import geo
from geo import rgb
dest=root/'build'
# extra shader materials are encoded by group prefix.
def unique(X):
    code=np.ascontiguousarray(X).view('V'+str(X.dtype.itemsize*X.shape[1])).ravel()
    _,i,j=np.unique(code,return_index=True,return_inverse=True)
    return X[i],np.ascontiguousarray(j.reshape(-1),dtype='i')
def paint(groups,quality):
    chunks=[]
    for name,(A,C) in groups.items():
        area=np.sum(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0])**2,1)
        keep=area>1e-16
        if not keep.any(): continue
        assert np.isfinite(A).all()
        chunks.append((name,A[keep],C[keep]))
    X,I=unique(np.concatenate([a.reshape(-1,3) for _,a,_ in chunks]))
    shadows=np.zeros(len(X),'f')
    if quality:
        s=c.CDLL(str(root/'work/west-ao.dylib')).calc_ao
        s.restype=None
        X=X.copy();X[:,2]+=12
        s(len(X),c.c_void_p(X.ctypes.data),len(I)//3,c.c_void_p(I.ctypes.data),c.c_void_p(shadows.ctypes.data),quality)
    ao=shadows[I]
    start=0
    for name,a,colors in chunks:
        p=a.reshape(-1,3)
        v=colors.astype('f')/255
        linear=np.where(v<.04045,v/12.92,((v+.055)/1.055)**2.4)
        kind=name.split('_')[0].lower()
        attr=np.zeros((len(a),4),'u1')
        if kind in ('leaf','pine','tree'): attr[:,3]=153
        if kind in ('petal','grass','garden'): attr[:,3]=142
        if kind in ('shipcloth','shiprope','shipwood'):
            attr[:,2]=41
            attr[:,1]={'shipcloth':255,'shipwood':60,'shiprope':0}[kind]
        if kind in ('wood','bark'):attr[:,1]=60
        if kind in ('gold','brass','bronze','metal'):attr[:,1]=9
        if kind in ('slate','roof','tile'):attr[:,2]=105
        if kind in ('rock','cliff','terrain'):attr[:,2]=255
        if kind=='snow':attr[:,2]=223
        if kind in ('obsidian','spire'):attr[:,2]=130
        if kind in ('falls','cascade','pool','foam','cloth','lava'):attr[:,2]={'falls':171,'cascade':171,'pool':180,'foam':190,'cloth':157,'lava':148}[kind]
        if kind=='bark' and name.endswith('_Marches'):attr[:,2]=143
        if kind=='inn':attr[:,2]=145
        if kind=='magma':attr[:,2]=147
        if kind=='wisp':attr[:,2]=146
        if kind=='light':attr[:,0]=255
        if kind=='glass':attr[:,0]=36
        for key,val in {'#fff3b4':255,'#282b29':33,'#39352c':26}.items():
            attr[np.all(colors==rgb(key),axis=1),0]=val
        if kind in ('quay','garden','stone'):
            brass=(v[:,0]>.48)&(v[:,1]<v[:,0]*.91)&(v[:,2]<v[:,1]*.73)
            attr[brass&(attr[:,0]==0)&(attr[:,3]==0),1]=9
        occ=np.maximum(ao[start:start+len(p)]-.19,0.)
        start+=len(p)
        linear=np.repeat(linear,3,axis=0)*np.exp(-occ[:,None]*[1.28,1.16,1.0])
        col=np.column_stack([np.round(linear*255).clip(0,255).astype('u1'),np.full(len(p),255,'u1')])
        q,idx=unique(np.column_stack([p.view('u1'),col,np.repeat(attr,3,axis=0)]))
        yield name,q[:,:12].copy().view('f').reshape(-1,3),q[:,12:16].copy(),q[:,16:].copy(),idx.reshape(-1,3)
def generate(title,quality=24,append=False):
    vertices=[];indexes=[];sprigs=[];off=0
    if append:
        for f,dt in [('Coast',bake.VERTEX),('Leaves',bake.LEAF)]:
            with (dest/'initial'/(f+'.mesh')).open('rb') as fh:
                n=struct.unpack('<I',fh.read(4))[0]
                if f=='Coast':
                    m=struct.unpack('<I',fh.read(4))[0]
                    vertices.append(np.fromfile(fh,dt,n));indexes.append(np.fromfile(fh,'<u4',m));off=n
                else:sprigs.append(np.fromfile(fh,dt,n))
    seed=bake.randoms()
    for name,xyz,rgba,attrs,faces in paint(geo.groups,quality):
        vs,idx=bake.bake_part(name,xyz,rgba,attrs,faces)
        if np.any(attrs[:,3]==153):
            sprigs.append(bake.foliage(xyz,rgba,attrs,seed))
        vertices.append(vs);indexes.append(idx+np.uint32(off));off+=len(vs)
    if title=='Tower':
        import canopy
        tris,colors=geo.groups['Leaf_Meadow']
        c=colors.astype('f')/255
        linear=np.where(c<.04045,c/12.92,((c+.055)/1.055)**2.4)
        sprigs.append(canopy.secondary(tris,linear*220))
    nindices=sum(map(len,indexes))
    with (dest/(title+'.mesh')).open('wb') as fh:
        fh.write(struct.pack('<II',off,nindices))
        for arr in vertices+indexes:arr.tofile(fh)
    if not sprigs:sprigs.append(np.zeros(1,dtype=bake.LEAF))
    with (dest/('Leaves.mesh' if append else title+'Leaves.mesh')).open('wb') as fh:
        fh.write(struct.pack('<I',sum(map(len,sprigs))))
        for arr in sprigs:arr.tofile(fh)
    print(title,off,'verts',nindices//3,'faces',sum(map(len,sprigs)),'sprays')
if __name__=='__main__':
    place=sys.argv[1]
    quality=int(sys.argv[2]) if len(sys.argv)>2 else 24
    if place=='Coast':
        import harbor_detail
        harbor_detail.detail()
        import quayside
        quayside.build()
        generate(place,quality,True)
    elif place=='Valley':
        import riven
        riven.create()
        generate(place,quality)
    elif place=='Tower':
        import isen
        isen.create()
        generate(place,quality)
