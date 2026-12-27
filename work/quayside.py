"""Working detail for the west quay. All distances in metres.
Curved stock follows the existing coping, and the spare sail lies across
the aft bench. The gangway translates towards +X at departure: no lines
or loose goods may bridge the gap.
"""
from math import cos, sin, tau, pi, exp, sqrt, dist, atan, degrees, ceil
from random import Random
from geo import (tri, quad, circle, tube, beam, ell, cyl, bez, tint, transform,
                 group, cross, sub, unit)

def quay(z):
    return 5.8-.0093*(z-5)**2

def bench(z):
    t=(z-6)/9.34
    return -1.86+.925*2.5*(1-t**2.2)*(1+.052*t)-.235

def _lay(points, radius, hemp, fine=False):
    """Three-ply hawser. The helix is cut into one continuous surface,
    without concentric cylinders or loose strands suspended in space."""
    run=0.
    up=(0.,1.,0.)
    path=[]
    for p,q in zip(points,points[1:]):
        steps=max(1,ceil(dist(p,q)/(radius*.95)))
        for j in range(steps):
            path.append(tuple(a+(b-a)*j/steps for a,b in zip(p,q)))
    path.append(points[-1])
    n=12 if fine else 9
    for j,p in enumerate(path):
        if j:run+=dist(path[j-1],p)
        axis=unit(sub(path[min(j+1,len(path)-1)],path[max(0,j-1)]))
        v=unit(cross(axis,up))
        up=cross(v,axis)
        ring=[]
        for i,(c,s) in enumerate(circle(n)):
            angle=3*(i*tau/n-run*.69/radius)
            r=radius*(.973+.022*sin(24*run)+.021*cos(8*run)-.132*(.5+.5*cos(angle))**2)
            ring.append(tuple(a+r*(c*b+s*d) for a,b,d in zip(p,up,v)))
        if j:
            for i in range(n):
                groove=.5+.5*cos(3*((i-.5)*tau/n-(run-.5*dist(path[j-1],p))*.69/radius))
                col=tint(hemp,1.02-.14*groove**3+.036*sin(run*4.2+i*.67))
                quad(prev[i-1],prev[i],ring[i],ring[i-1],col)
        if j==0 or j==len(path)-1:
            for i in range(n):tri(p,ring[i-1],ring[i],tint(hemp,.78))
        prev=ring

def _haul():
    # Pick up the actual last turn on the inboard bronze post, then
    # spill down to a loose elongated hank on the stone below.
    x=quay(7.93)-2.594
    y=2.15+.977*(.411+.0037*54)
    p0=(x+.977*(.149+.006*sin(54*.81)),y,7.93)
    rope=bez(p0,(x+.169,y,8.16),(x+.076,2.22,8.14),(x+.082,2.18,8.42),13)
    # Start at the narrow tip. Successive layers ease towards the centre,
    # climbing the preceding turns, with one loop slipping out to the left.
    for k in range(129):
        t=k/32
        a=t*tau-pi/2
        z=9.34+(.92-.067*t)*sin(a)+.035*sin(2*a+pi*t/2)
        side=-2.559+(.313-.038*t)*cos(a)+.024*sin(a*3+.42*t)+.046*cos(a-.57*t)
        side+=.028*sin(a+t*.21)*sin(t*1.7)
        y=2.179+max(0,t-.6)*.035+.006*cos(a*2+.74*t)
        rope.append((quay(z)+side,y,z))
    rope+=bez(rope[-1],(3.17,2.286,8.65),(3.35,2.19,8.81),(3.38,2.18,9.18),10)[1:]
    rope+=bez(rope[-1],(3.41,2.18,9.45),(3.24,2.18,9.83),(3.32,2.18,9.94),10)[1:]
    _lay(rope,.034,'#a98760',True)
    beam(rope[-3],rope[-1],.0345,'#675039',12,.033)
    rng=Random(470)
    for _ in range(12):
        a=rng.uniform(0,tau)
        dx=.02*cos(a);dy=.02*sin(a)
        p=(3.32+dx,2.18+dy,9.94)
        q=(p[0]+.018+dx*.44,2.151+abs(dy)*.39,9.94+rng.uniform(.024,.074))
        beam(p,q,rng.uniform(.003,.006),'#b59b76',4,.0015)
    # The opposite side already has three flaked lines. Slip the ends of
    # two back over the coils and down to their respective belaying posts.
    for z,post,colour in [(12,11.56,'#a1815b'),(18.36,19.18,'#8e7557')]:
        cx=quay(z)+2.11
        px=quay(post)+2.594
        k=63
        p=(cx+(.247+.0059*k)*cos(k*pi/11),2.177,z+(.236+.0059*k)*sin(k*pi/11))
        if z==12:
            # A low return bight, worn slightly flat by the weight above.
            points=bez(p,(p[0]+.29,2.25,p[2]+.31),(cx+.06,2.252,z+.59),(cx-.26,2.243,z+.31),12)
            points+=bez(points[-1],(cx-.65,2.22,z-.16),(px-.42,2.23,post-.23),(px-.21,2.36,post-.22),13)[1:]
            points+=bez(points[-1],(px-.057,2.58,post-.28),(px+.15,2.55,post-.17),(px+.14,2.55,post),10)[1:]
        else:
            points=bez(p,(p[0]+.29,2.206,p[2]+.46),(cx-.55,2.16,z+.69),(cx-.65,2.18,z-.11),15)
            points+=bez(points[-1],(cx-.76,2.184,z-.84),(cx+.46,2.2,z-.85),(px-.128,2.21,post-.71),15)[1:]
            points+=bez(points[-1],(px-.119,2.23,post-.39),(px+.136,2.58,post-.21),(px+.141,2.585,post),10)[1:]
            for i in range(1,55):
                a=tau*i/23
                points.append((px+.141*cos(a),2.585+.0031*i,post+.141*sin(a)))
        _lay(points,.031,colour)

def _sailpack(onboard, cord):
    # Each fold is modelled across an actual pinched cross-section.
    # One pack rests on the aft seat; the other lies on two lifting skids.
    if onboard:
        z0,length,r,h,floor=11.105,1.86,.196,.148,2.567
        center=bench
        linen,edge,hemp='#d9cdb2','#728581','#927150'
        bands=(.178,.68)
    else:
        z0,length,r,h,floor=9.32,1.688,.147,.226,2.257
        center=lambda z:quay(z)+3.074
        linen,edge,hemp='#a6aea3','#405e60','#72543a'
        bands=(.239,.795)
    def point(t,a,extra=0):
        u=sin(a);v=cos(a)
        pinch=sum(exp(-((t-b)/.030)**2) for b in bands)
        fold=.044*sin(7*a+5*t)+.027*sin(11*a-7*t)+.013*cos(19*a+10*t)
        bulge=1+fold-.116*pinch+.045*sin(14*t+.8*a)
        bulge-=.054*exp(-((a%(2*pi)-1.335+.075*sin(7*t))/.143)**2)
        z=z0+length*(t-.5)+.013*sin(a+.52+6*t)+.013*cos(3*a-.28*t)
        x=center(z)+r*(1 if v>0 else -1)*abs(v)**.815*bulge+extra*v
        y=floor+h*max(-.013,.852+(1 if u>0 else -1)*abs(u)**.82*bulge)+extra*u
        return (x,y,z)
    if cord:
        if not onboard:
            # A short leather lifting strop tucked beneath the two lashings.
            # The middle is slightly creased where the grip has slumped.
            for i in range(29):
                t=i/28
                f=bands[0]+t*(bands[1]-bands[0])
                rise=.061*(sin(pi*t)**.82)*(1+.57*cos(2*pi*(t-.11)))
                loop=[]
                for angle in (1.33,1.48,1.63,1.78):
                    x,y,z=point(f,angle,.004)
                    loop.append((x+.012*sin(5*t),y+rise,z))
                if i:
                    for k in range(3):
                        quad(prev[k],prev[k+1],loop[k+1],loop[k],'#765036' if k!=1 else '#8f6748')
                    for k in (0,3):
                        beam(prev[k],loop[k],.0039,'#593e2e',6)
                prev=loop
        for j,b in enumerate(bands):
            for k in range(2):
                line=[point(b+(.009*k-.0045),tau*i/48,.004) for i in range(49)]
                tube(line,.0105,hemp,8)
            p=point(b,pi*.5,.003)
            ell(*p,.023,.027,.043,tint(hemp,.97),9,6)
            for k in [-1,1]:
                tail=[point(b+(i/17)**1.55*(.061+.017*j)*k,pi*.5+i*.142,.008) for i in range(12)]
                tail[0]=p
                tube(tail,[.01]*10+[.008,.0045],tint(hemp,1.03),7)
        return
    n=48
    for i in range(61):
        t=i/60
        ring=[point(t,tau*k/n) for k in range(n)]
        if i:
            for k in range(n):
                c=linen
                if i in ((3,4,55) if onboard else (6,7,8,50,51)):c=edge
                if not onboard and 18<=i<=40 and 15<=k<=26:
                    c=tint(linen,.89 if k<=24 else .79)
                if k in (9,10):c=tint(c,.92)
                if i in (2,5,56):c=tint(c,1.06)
                quad(prev[k-1],ring[k-1],ring[k],prev[k],c)
        prev=ring
    if not onboard:
        # A faded patch over the opening; skip stitches between needle holes.
        for k in range(18,41):
            beam(point((k+.03)/60,24*tau/n,.002),point((k+.51)/60,24*tau/n,.002),
                 .0019,'#d3ccb7',5)
    # A turned hem, plus an actual rolled end visible looking back from the ramp.
    for k in (10,11):
        tube([point(i/60,k*tau/n,.001) for i in range(61)],.005,tint(linen,.87 if k==10 else 1.08),5)
    for end in (0,1):
        side=2*end-1
        z=z0+side*length*.5
        x=center(z); y=floor+h*.81
        def closure(a,s):
            X,Y,Z=point(end,a)
            return (x+(X-x)*s,y+(Y-y)*s,z+(Z-z)*s+side*.012*(1-s))
        for k in range(n):
            tri((x,y,z+side*.012),closure((k-1)*tau/n,1),closure(k*tau/n,1),tint(linen,.72))
        for off,c in [(0.,.94),(.12,.83)]:
            roll=[closure(off+i*tau/27,.042+.009*i) for i in range(99)]
            tube(roll,.0095,tint(linen,c),6)

def _timber(w,h,d,color,bevel=.009):
    # A dressed beam, with worn arrises rather than perfectly sharp corners.
    x,y,z=w*.5,h*.5,d*.5
    a=bevel
    profile=[(-x,-y+a),(-x+a,-y),(x-a,-y),(x,-y+a),(x,y-a),(x-a,y),(-x+a,y),(-x,y-a)]
    def end(s,q):return [(u*q,v*q,s) for u,v in profile]
    loops=[end(-z,.94),end(a-z,1.),end(z-a,1.),end(z,.94)]
    for i,L in enumerate(loops):
        for k in range(8):
            if i:quad(prev[k-1],prev[k],L[k],L[k-1],tint(color,1.05 if k%2==0 else 1.))
            if i==0 or i==3:tri((0,0,L[k][2]),L[k-1],L[k],tint(color,.82))
        prev=L

def _skids():
    for z in (8.88,9.81):
        with transform(quay(z)+3.078,2.17,z,-5):
            _timber(.334,.047,.109,'#5e4b3c')
    for dx,c in [(-.087,'#78604a'),(.076,'#876a51')]:
        with transform(quay(9.32)+3.071+dx,2.226,9.32,-4.6):
            _timber(.155,.071,1.93,c)
    # Timber fenders below the inboard lip; they leave a clear fairway.
    for z in (8.17,11.33):
        with transform(quay(z)-3.292,1.071,z,-degrees(atan(.0186*(z-5)))):
            _timber(.249,2.111,.281,'#715a47',.023)
            for y in (.769,-.727):
                with transform(.127,y,0):
                    _timber(.177,.212,.246,'#514639',.018)
    with transform(quay(9.75)-3.4,1.373,9.75,-5):
        _timber(.159,.192,3.74,'#8c7051',.023)
    with transform(quay(9.75)-3.4,.688,9.75,-5):
        _timber(.169,.192,3.54,'#58493d',.018)

def _hardware():
    for z in (8.17,11.33):
        with transform(quay(z)-3.292,1.071,z,-degrees(atan(.0186*(z-5)))):
            for y in (.769,-.727):
                with transform(0,y,0):
                    _timber(.27,.057,.294,'#716350')
                beam((-.156,y,0),(.241,y,0),.026,'#504b3d',9)
                beam((-.141,y,0),(-.167,y,0),.051,'#756047',9,.039)
            for y in (.302,-.38):
                beam((.027,y,0),(-.224,y,0),.024,'#594d3a',9)
                beam((-.167,y,0),(-.238,y,0),.044,'#796751',10,.036)
    # Narrow bronze ladder sunk into the outer face of the pier.
    # Water level is about zero; the lowest rungs disappear below it.
    for k in (-1,1):
        z=2.91+.299*k
        x=quay(z)+3.267
        path=[(x-.11,2.14,z),(x-.11,2.377,z)]
        path.extend(bez(path[-1],(x-.11,2.688,z),(x+.224,2.643,z),(x+.224,2.4,z),13)[1:])
        path.append((x+.224,-.64,z))
        tube(path,.032,'#77684b',10)
        cyl(x-.11,2.143,z,.077,.051,.042,'#897152',12)
        for y in (.72,1.739):
            beam((x-.18,y,z),(x+.24,y,z),.029,'#655945',8)
            beam((x-.165,y,z),(x-.12,y,z),.073,'#645b45',10)
    for i in range(9):
        y=1.948-.28*i
        beam((quay(2.611)+3.491,y,2.611),(quay(3.209)+3.491,y,3.209),.026,'#837357' if i<5 else '#496059',9)

def _flowers():
    # Sea thrift in a handful of mortar joints beside the stair stringers.
    # A flower head is a cluster of tiny individual florets with a common stalk.
    rng=Random(17948)
    U=rng.uniform
    for s,j,d,colonies in [(-1,2,.1,5),(-1,3,.56,2),(1,9,.37,4),(1,10,.27,1),
                           (1,32,.74,2),(-1,43,.44,3),(-1,44,.74,1)]:
        y=2.15+10*(j+1)/54-.009
        z=34+(j+.075+.48*d)*19/54
        for m in range(colonies):
            x=s*(5.136-U(.017,.099))
            p=(x,y,z+U(-.013,.151))
            scale=U(.66,1.18)
            for n in range(24):
                a=n*2.3999+U(-.27,.27)
                r=U(.049,.244)*scale
                h=U(.069,.211)*scale
                w=U(.004,.014)
                c=rng.choice(('#476343','#5e783e','#819557','#436a4f','#617f58'))
                def leaf(t,b):
                    return (p[0]+r*t*cos(a)-b*w*sin(a),y+h*t*(1.81-1.08*t),
                            p[2]+r*t*sin(a)+b*w*cos(a))
                for b in [-1,1]:
                    quad(p,leaf(.43,b),leaf(.76,b*.61),leaf(.44,0),c)
                    tri(leaf(.44,0),leaf(.76,b*.61),leaf(1.,0),tint(c,1.17))
            for f in range(rng.randint(2,4)):
                dx=-s*U(.027,.189)
                h=U(.247,.454)*scale
                dz=U(-.126,.163)
                q=(p[0]+dx,y+h,p[2]+dz)
                stem=bez(p,(p[0]+dx*.09,y+.33*h,p[2]),(q[0]+dx*.08,y+h*.74,q[2]),q,5)
                tube(stem,.0036,'#66824b',4)
                r=U(.022,.038)*scale
                ell(*q,r,r*.71,r,'#916778',7,4)
                col=rng.choice(('#c9b1c6','#c99bac','#ede2da','#c78ca8','#e5d7e0'))
                for i in range(14):
                    a=i*2.39996
                    v=i/14;u=sqrt(1-v*v)
                    X,Y,Z=q[0]+r*u*cos(a),q[1]+r*v*.75,q[2]+r*u*sin(a)
                    extent=r*.38
                    for j,(c,b) in enumerate(circle(5)):
                        t=tint(col,U(.82,1.04))
                        tri((X,Y,Z),(X+extent*c,Y+extent*.81,Z+extent*b),
                            (X+extent*(.4*c-.7*b),Y+extent*.63,Z+extent*(.4*b+.7*c)),t)

def build():
    with group('Cloth_Warp'):
        _haul()
        _sailpack(False,True)
    with group('Cloth_Shore'):
        _sailpack(False,False)
    with group('Wood_Fender'):
        _skids()
    with group('Bronze_Swim'):
        _hardware()
    with group('ShipCloth_Bench'):
        _sailpack(True,False)
    with group('ShipRope_Lashings'):
        _sailpack(True,True)
    with group('Garden_SeaThrift'):
        _flowers()
