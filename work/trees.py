"""Scale-model coastal trees. Branch tips carry small, folded sprays.
The plant RNG is independent from the geology and buildings."""
from geo import *

_rng = random.Random(1578320)
_u = _rng.uniform
_autumn = ['#ce8127','#c99130','#d29e37','#c4742b','#ab622c','#d69a30','#bb7130']
_grove = ['#45714d','#61783d','#6d813b','#385e45','#5a733b','#4f6e3d','#758646']
_cedar = ['#305847','#284d3b','#335342','#395c48','#3a5736','#264c40']
_phi = 2.39996323

def _at(p, theta, r, dy):
    return p[0]+r*cos(theta),p[1]+dy,p[2]+r*sin(theta)

def _spray(p,w,h,col,rich):
    # Dark crown core broken up by a sunlit fringe. The short folded
    # leaflets face out at irregular angles and sometimes arch downward.
    phi = _u(0,tau)
    p0 = _at(p,phi,.09*w,-h*.78)
    p1 = _at(p,phi,-w*.11,h*.67)
    ring = [_at(p,phi+i*tau/6,w*_u(.61,.97),h*_u(-.44,.36)) for i in range(6)]
    for i in range(6):
        tri(ring[i-1],ring[i],p0,tint(col,_u(.60,.81)))
        tri(ring[i],ring[i-1],p1,tint(col,_u(.89,1.12)))
    # Each fork has differently lit faces, with two to three
    # irregular points around a common base.
    for i in range(11 if rich else 6):
        t=phi+i*_phi
        v=_u(-.69,.85)
        s=sqrt(1-v*v)
        q=_at(p,t,w*s*_u(.40,.65),h*.52*v)
        t+=_u(-.31,.31)
        r=w*_u(.41,.76)*s
        d=h*(v*_u(.39,.62)+_u(-.23,.29))
        L=_at(q,t+1.57,w*.24,-h*.06)
        R=_at(q,t-1.57,w*.21,h*.09)
        tip=_at(q,t,r,d)
        point=_at(q,t-1.06,r*.91,d*_u(.46,1.35))
        facet=tint(col,_u(.90,1.24)+.17*v)
        tri(L,R,tip,facet)
        tri(p,R,point,tint(facet,_u(.77,1.04)))
        tri(L,_at(q,t+1.09,r*.94,d+h*.14),p,tint(facet,_u(.87,1.21)))

def tree(x,y,z,h=5,gold=False,lush=True):
    col=_rng.choice(_autumn if gold else _grove)
    bark=_rng.choice(['#856e55','#8c7255','#a29272','#806952'] if gold else ['#644737','#6b5141','#59432e'])
    angle=_u(0,tau)
    dx=_u(-.06,.1)
    with transform(x,y,z,_u(0,360),h):
        if not lush:
            # From the far bank only the outline of the boughs reads.
            a=(dx,.352,0)
            beam((0,-.10,0),a,.031,bark,4,.013)
            for j in range(5):
                b=_at(a,angle+j*_phi,_u(.105,.15) if j<4 else .027,.131+j*.078+_u(-.05,.044))
                beam(a,b,.012,bark,3,.003)
                _spray(b,_u(.207,.259),_u(.208,.252),tint(col,.83+.06*j),False)
            return
        # Alternating forks supported by a tapering, crooked trunk.
        bend=(dx*.47,.19,_u(-.04,.04))
        crotch=(dx,.39,_u(-.03,.03))
        shoulder=(dx*_u(.54,1.37),.594,_u(-.034,.026))
        high=(dx+.02,.81,_u(-.07,.02))
        tube([(0,-.09,0),(0,.034,0),bend,crotch,shoulder,high],
             [.053,.036,.025,.018,.012,.005],bark,5)
        for k in range(4):
            t=angle+1.57*k
            beam((0,.075,0),(.099*cos(t),-.018,.085*sin(t)),.021,bark,3,.005)
        broad=_u(.87,1.05) if gold else _u(.99,1.16)
        loft=_u(.97,1.30) if gold else _u(.72,1.05)
        for j in range(8):
            t=angle+j*_phi+_u(-.27,.27)
            b=bend if j<2 else crotch if j<5 else shoulder
            width=broad*(.245-.010*j-.0029*j*j)*_u(.84,1.21)
            crown=_at(crotch,t,width,.082+j*.058+_u(-.038,.037))
            elbow=_at(b,t+_u(-.48,.48),.61*width,(crown[1]-b[1])*_u(.39,.68))
            tube([b,elbow,crown],[.0148-.0007*j,.009,.003],tint(bark,.85),3)
            for k in (-1,0,1):
                if k:
                    q=_at(crown,t+k*_u(.89,1.66),broad*_u(.10,.16),_u(-.068,.035))
                    beam(elbow,q,.0065,bark,3,.002)
                else:
                    q=crown
                w=_u(.093,.139)*(1 if k else 1.16)
                _spray(q,w*broad,w*loft,tint(col,_u(.77,.98)+.032*j),True)

def cypress(x,y,z,h=5):
    col=_rng.choice(_cedar)
    width=_u(.076,.134)
    dx=_u(-.047,.047)
    phi=_u(0,tau)
    with transform(x,y,z,_u(0,360),h):
        beam((0,-.14,0),(dx*.5,.53,0),.024,'#563f30',4,.011)
        # Spiral whorls with a wind-swept tip.
        for j,(t,r) in enumerate([(.127,.16),(.27,.74),(.50,.66),(.716,.49),(.98,.025)]):
            a=[_at((dx*t,t,0),phi+i*tau/5+j*.5,width*r*_u(.56,1.16),_u(-.038,.02)) for i in range(5)]
            if j:
                for i in range(5):
                    quad(a[i-1],a[i],b[i],b[i-1],tint(col,_u(.66,.84)+.058*j))
            b=a
        for j in range(31):
            t=.15+j*.025+_u(-.02,.02)
            q=(t-.13)/.84
            angle=phi+j*_phi
            w=width*(1-q**1.5)*_u(.85,1.23)
            p=(dx*t,t,0)
            base=_at(p,angle,w*.18,-.059)
            left=_at(p,angle+.47,w,_u(-.017,.037))
            right=_at(p,angle-.47,w,_u(-.029,.024))
            tip=_at(p,angle,w*.76,_u(.135,.244)*(1-q*.6))
            c=tint(col,_u(.81,1.24)+.12*q)
            tri(left,right,base,tint(c,.72))
            tri(tip,left,right,c)
            tri(tip,right,base,tint(c,.83))
            tri(tip,base,left,tint(c,1.06))
