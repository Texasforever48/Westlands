"""Distant coastal ranges. West points along -Z."""
from geo import *
def _ease(t):
    f=np.clip(t,0.,1.)
    return f*f*(3.-2.*f)

def _fb(x,z,scale,seed):
    # Smooth seeded value noise in a rotated terrain domain.
    r=np.random.default_rng(seed).uniform(-1.,1.,(193,193))
    a=(x*.833+z*.553)/scale+83.46
    b=(z*.833-x*.553)/scale+99.82
    i=np.floor(a).astype(int)%192;j=np.floor(b).astype(int)%192
    u=_ease(a%1);v=_ease(b%1)
    return ((1-u)*r[i,j]+u*r[i+1,j])*(1-v)+((1-u)*r[i,j+1]+u*r[i+1,j+1])*v

def _relief(x,z):
    d=np.hypot(x/111.,(z+31)/125.)
    a=np.abs(x)
    # Two long spurs sweep out to sea and then turn away from the last ship.
    west=np.interp(z,[-352,-311,-268,-239,-218,-191,-182,-153,-126,-111,-74,-38,13,45,85],
                   [227,174,148,177,153,113,95,71,39,25,31,47,34,21,-10])
    east=np.interp(z,[-352,-325,-293,-275,-249,-226,-205,-182,-169,-147,-131,-109,-51,14,45,85],
                   [257,228,211,172,164,119,137,133,93,60,40,23,42,37,18,-10])
    fold=_fb(x,z,31.,214)+.38*_fb(x,z,15.,216)+.17*_fb(x,z,7.,217)
    cliff=_fb(x,z,9.,285)
    fine=_fb(x,z,3.95,280)
    offset=np.where(x<0,west,east)+12.6*fold+3.2*cliff
    coast=(a-offset)*1.38
    # Shifting the coordinates rather than just adding noise to the altitude
    # makes the ridges fork, break and bend around the small, wooded valleys.
    u=x+8.1*fold+1.25*cliff
    v=z+10.*_fb(x,z,38.,219)+2.3*cliff
    mass=np.zeros_like(x)
    for X,Z,h,w,b,s in [
        (-69,-100,36,41,54,.24),(-85,-58,44,52,71,-.13),
        (-129,-125,71,38,74,-.34),(-149,-70,63,68,82,-.47),
        (-156,-174,84,57,63,-.3),(-185,-193,51,77,56,.58),
        (-227,-210,63,64,76,.21),(-204,-259,36,61,44,-.73),
        (-213,-86,112,72,102,-.24),(-262,-40,86,58,108,.27),
        (-98,18,45,51,64,.18),(-147,48,73,71,83,-.61),
        (-198,55,104,57,78,.3),(-91,92,46,49,53,.13),
        (-168,142,77,72,85,.51),(-231,154,57,84,100,-.6),
        (-99,200,99,67,109,-.3),(-149,224,82,99,90,.41),
        (-27,195,54,81,69,-.67),(26,262,81,84,95,-.24),
        (58,165,48,64,86,-.35),(107,219,111,83,90,.1),
        (165,198,77,63,113,.51),(206,101,103,72,86,-.35),
        (245,147,87,48,116,.09),(90,93,56,52,68,-.49),
        (147,47,87,62,77,-.47),(202,-21,119,94,95,-.49),
        (243,-112,89,48,96,.51),(96,-7,48,42,64,.18),
        (134,-52,63,48,84,.32),(165,-132,78,64,86,.44),
        (93,-86,43,48,79,.22),(119,-136,63,47,65,.48),
        (165,-174,51,86,54,.27),(191,-225,69,82,71,-.48),
        (251,-247,38,46,58,-.46),(234,39,69,54,74,.12)]:
        X0=u-X;Z0=v-Z
        q=np.hypot((X0*cos(s)+Z0*sin(s))/w,(Z0*cos(s)-X0*sin(s))/b)
        mass=np.maximum(mass,h*np.maximum(0,1.-q*.827)**1.23)
    ridges=1.-np.abs(_fb(x*.83,z*1.42,21.,517)+.36*cliff+.13*fine)
    h=12.2+.92*mass+4.2*fold+(ridges-.49)*(6.1+.17*mass)+(1.5+.047*mass)*fine
    h=np.minimum(h,coast)
    # Offshore skerries, deliberately separated into asymmetric banks.
    for X,Z,w,b,H in [(-80,-207,18,15,9),(-63,-218,8,5,3),(-124,-261,22,9,10),
                      (75,-201,17,9,7),(89,-189,7,6,4),(105,-264,20,12,13),
                      (131,-279,13,7,5),(-42,-158,9,6,6),(-51,-167,9,7,5)]:
        h=np.maximum(h,H*(1.-np.hypot((x-X)/w,(z-Z)/b))+.92*cliff+.49*fine)
    # Break the far outline into long irregular coastal summits.
    oceanW=x+11.*np.sin(z*.046)+27.*np.cos(z*.013+.39)+12.7*fold
    oceanN=z+18.*np.sin(x*.037+.61)+34.*np.cos(x*.011+1.)+14.37*fold
    edge=304.-((oceanW**4)+(oceanN*.944)**4)**.25
    edge=np.minimum(edge,np.minimum(324.-a,342.-np.abs(z)))
    bound=edge*1.35-4.8+1.65*cliff
    h=np.minimum(h,bound)
    # Keep the central channel entirely clear, then roll under the existing
    # detailed cliffs. The last plateau continues directly behind the hall.
    h=np.where(z<-100,np.minimum(h,a-11.+z*.12),h)
    inset=np.maximum(-3.2,h)
    h=-3.2+(inset+3.2)*_ease((d-.646)/.328)
    beneath=np.clip(7.91+.173*(z-63.)+1.75*fold+.34*cliff,3.7,11.31)
    corridor=_ease((z-58.)/13.)*_ease((34.-a)/12.)
    h=np.maximum(h,beneath*corridor-3.20*(1.-corridor))
    h=np.minimum(h,11.26+np.maximum(0,z-85)*.86+np.maximum(0,a-23.)*.82)
    h=np.maximum(-3.2,np.minimum(h,bound))
    return h

def _conifer(x,y,z,h,rng):
    # Distant pine branch whorls with a shadowed underside and broken silhouette.
    u=rng.uniform
    rad=u(.139,.247)*h
    tip=(x+u(-.11,.11)*h,y+h,z+u(-.085,.085)*h)
    c=rng.choice(('#364e39','#455137','#455938','#475938','#42513a','#364536','#4f5933','#565e3b'))
    if rng.random()<.06:c=rng.choice(('#746f3e','#866633','#855b31'))
    a=u(0,2*pi)
    base=(x,y-h*.19,z)
    for i,(t,f) in enumerate(((.14,1.),(.41,.66),(.47,.85),(.76,.42))):
        ring=[]
        for j in range(4):
            ang=a+j*pi/2+i*.49
            r=rad*f*u(.77,1.19)
            ring.append((x+cos(ang)*r,y+h*(t+u(-.062,.047)),z+sin(ang)*r))
        for j in range(4):
            if i==0:tri(base,ring[j],ring[j-1],tint(c,u(.46,.71)))
            else:quad(prev[j],ring[j],ring[j-1],prev[j-1],tint(c,u(.76,1.19)*(.65 if i==2 else 1)))
            if i==3:tri(ring[j],ring[j-1],tip,tint(c,u(.89,1.19)))
        prev=ring

def coast():
    # More samples near the human-scale harbour. The low rim continues below sea level.
    rng=np.random.default_rng(289)
    def knots(half,spacing,outer,far):
        v=np.r_[np.arange(0,half,spacing),np.arange(half,outer,far)]
        return np.r_[-v[:0:-1],v]
    x,z=np.meshgrid(knots(122,2.82,328,4.84),knots(151,3.09,353,5.41))
    x+=rng.uniform(-.69,.69,x.shape)
    z+=rng.uniform(-.70,.70,z.shape)
    h=_relief(x,z)
    m=np.stack([x,h,z],axis=-1).astype('f')
    a,b,c,d=m[:-1,:-1],m[1:,:-1],m[1:,1:],m[:-1,1:]
    triarray=np.concatenate([np.stack([a,b,c],2).reshape(-1,3,3),np.stack([c,d,a],2).reshape(-1,3,3)])
    triarray=triarray[triarray[:,:,1].max(1)>-2.89]
    nn=np.cross(triarray[:,1]-triarray[:,0],triarray[:,2]-triarray[:,0])
    steep=nn[:,1]/np.linalg.norm(nn,axis=1)
    x,y,z=triarray.mean(1).T
    forest=_fb(x,z,23.,517)+.62*_fb(x,z,11.,871)+.27*_fb(x,z,4.1,877)
    green=_ease((steep-.42)*1.85+.33+.27*forest)*_ease((y-.2)/4.5)*_ease((97.-y)/35.)
    woods=_ease((forest+.56)*.97)*green
    col=(1.-green[:,None])*np.array([135.,129.,115.])+green[:,None]*np.array([101.,109.,68.])
    col=col*(1.-woods[:,None]) + np.array([64.,81.,49.])*woods[:,None]
    lum=.853+.148*_fb(x,z,13.,814)+rng.uniform(-.087,.11,len(x))
    col*=lum[:,None]*np.clip(.76+y[:,None]*.051,.61,1.)
    groups['Outer_Coast']=(triarray,(col.clip(0.,255.)+.5).astype('u1'))
    candidates=np.flatnonzero((y>3.3)&(y<84.)&(steep>.49)&(np.hypot(x/111.,(z+31.)/125.)>.903)&((np.abs(x)>26.)|(z>91.)))
    p=(1.64*woods+.13)*np.exp(-.008*np.maximum(0,np.hypot(x,z)-92))
    p=p[candidates];p/=p.sum()
    n=max(0,min(1810,(93000-len(triarray))//32))
    selected=rng.choice(candidates,size=n,replace=False,p=p)
    rand=random.Random(334)
    with group('Outer_Woods'):
        for j in selected:
            w=rng.dirichlet((2.,2.,2.))
            X,Y,Z=w@triarray[j]
            _conifer(float(X),float(Y)-.45,float(Z),rand.uniform(4.27,9.01)*(.88+.29*woods[j]),rand)
