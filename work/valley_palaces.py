"""The mountain houses. The street faces south, along positive Z.

Profiles are in local metres. The western archive, lookout, dining hall,
water pavilion and bell towers have separate plans and share stone mouldings.
"""
from math import pi, cos, sin, tau
import random
import numpy as np

from geo import group, groups, tube, beam, box, quad, tri, cyl, bez, ell, transform, tint, rgb
import valley_houses as library
import valley_land
import trees

WHITE = '#f1efe8'
LIGHT = '#e2e3df'
GREY = '#b6bdc1'
SHADE = '#858d92'
EDGE = '#d4b578'
GOLD = '#b59859'
WATER = '#527284'
SLATE = '#919ba5'
INK = '#314151'
DARK = '#212d35'
rng = random.Random(3728)


def stem(x,y,z,h,r=.187):
    # Bundled shafts split into a spray of stone leaves under the springing.
    with transform(x,y,z):
        rings=[(0,1.89),(.043,1.89),(.051,1.57),(.082,1.4),(.104,1.18),
               (.146,1.04),(.74,.78),(.765,.97),(.782,.89),(.9,1.12),(.96,1.93),(1,2.22)]
        for j,((a,u),(b,v)) in enumerate(zip(rings,rings[1:])):
            cyl(0,a*h,0,r*u,r*v,(b-a)*h,GOLD if j in (1,6) else LIGHT if j%2==0 else WHITE,10)
        for j in range(6):
            a=j*pi/3
            c,s=cos(a),sin(a)
            tube([(r*c,.115*h,r*s),(.78*c*r,.70*h,.78*s*r),(c*r,.86*h,s*r),
                  (1.98*c*r,.956*h,1.98*s*r)],r*.168,WHITE,5)


def fan(x,y,z,w,h,rich=False):
    # The branches intersect, then turn back to support the balcony rail.
    r=w/2
    d=min(2.36,h*.53,w*.68)
    for s in (-1,1):
        foot=(x+s*r,y+h-d,z)
        end=(x,y+h,z)
        spine=bez(foot,(x+s*r*.94,y+h-.31*d,z),(x+s*r*.52,y+h-.09*d,z),end,11)
        tube(spine,[.154-.005*i for i in range(12)],LIGHT,7)
        tube([(a,b,c+.129) for a,b,c in spine],.031,EDGE,5)
        if rich:
            tube(bez(foot,(x+s*r*.78,y+h-.65*d,z),(x+s*r*.41,y+h+.13,z),end),.056,WHITE,6)
            tube(bez((x+s*r,y+h-d*.62,z),(x+s*r*.92,y+h-.18*d,z),
                     (x+s*r*.74,y+h-.12*d,z),(x+s*r*.68,y+h,z)),.047,WHITE,6)
            ell(x+s*r*.67,y+h-.04,z,.078,.167,.078,EDGE)


def colonnade(width,height,bays,front,rail=False,rich=False):
    w=width/bays
    for i in range(bays+1):
        x=i*w-width*.5
        stem(x,0,front,height-min(w*.31,height*.31),.218 if rich else .168)
        if i:fan(x-w*.5,0,front,w,height,rich)
    for y,d,r,c in [(height,.293,.51,GREY),(height+.167,.12,.58,WHITE),(height+.24,.045,.584,GOLD)]:
        box(0,y,front,width+.62,d,r,c)
    if rail:
        for i in range(bays):
            balusters(-width*.5+(i+.5)*w,0,front+.087,w-.31)


def balusters(x,y,z,w):
    box(x,y+.079,z,w,.155,.227,GREY)
    box(x,y+.986,z,w,.099,.202,WHITE)
    box(x,y+1.05,z,w,.047,.165,EDGE)
    n=max(3,round(w/.303))
    for i in range(n):
        px=x+w*((i+.5)/n-.5)
        cyl(px,y+.141,z,.062,.033,.687,LIGHT,6)
        cyl(px,y+.82,z,.038,.088,.148,LIGHT,6)


def wing(w,d,h,rise,flared=True):
    # A very broad pitched roof with a slight lift to the ridge ends, carved
    # eaves, a darker soffit, staggered fish-scale fields and ridge cresting.
    half=w*.5
    depth=d*.5
    def pt(s,u,v,off=0):
        x=s*half*u
        e=(abs(v)**5)*(.25+.57*(1-u))
        return (x,h+rise*(1-u)-.47*sin(u*pi)+e+off,depth*v)
    for s in (-1,1):
        for j in range(12):
            u=j/12
            for k in range(18):
                v=k/9-1
                for off,c in [(0,SLATE),(-.235,SHADE)]:
                    quad(pt(s,u,v,off),pt(s,u+1/12,v,off),
                         pt(s,u+1/12,v+1/9,off),pt(s,u,v+1/9,off),c)
        for v in [-1,1]:
            edge=[pt(s,j/20,v) for j in range(21)]
            tube(edge,.228,WHITE,9)
            tube([(x,y-.035,z+v*.21) for x,y,z in edge],.044,EDGE,6)
            tube([(x,y-.354,z) for x,y,z in edge],.096,LIGHT,7)
            if flared:
                x,y,z=edge[-1]
                tube(bez((x-s*1.26,y+.88,z),(x,y-.08,z),(x+s*.53,y-.091,z),
                         (x+s*1.69,y+.19,z+s*.019)),[.24-.019*j for j in range(13)],WHITE,8)
        for u in [.31,.64,1.]:
            tube([pt(s,u,j/12,-.234) for j in range(-12,13)],.13,GREY,7)
        tube([pt(s,1,j/12,-.054) for j in range(-12,13)],.164,WHITE,8)
        for j in range(-8,9):
            tube([pt(s,k/9,j/9,-.305) for k in range(10)],.081,LIGHT,6)
    line=[pt(1,0,k/18,.095) for k in range(-18,19)]
    tube(line,.183,WHITE,9)
    for x,y,z in line[2:-2:2]:
        beam((x,y,z-.38),(x,y+.42,z),.051,EDGE,5)
        beam((x,y,z+.38),(x,y+.42,z),.051,EDGE,5)
    for s in (-1,1):
        x,y,z=pt(1,0,s)
        tube(bez((x,y,z-s*1.22),(x,y,z+s*.46),(x,y+.44,z+s*.86),
                 (x,y+1.42,z+s*.96)),[.22-.017*i for i in range(13)],EDGE,8)


def gable(w,d,h,rise,count,rich=True,arched=False):
    # A recessed balcony in the triangular end, divided by lancet mullions.
    front=d*.5-.64
    width=w*.794
    unit=width/count
    def top(x):
        return h+rise*(1-abs(x)/(w*.5))-.394*sin(abs(x)/(w*.5)*pi)-.16
    for i in range(count):
        l=-width/2+unit*i
        r=l+unit
        mid=(r+l)*.5
        for a,b in ((l,mid),(mid,r)):
            quad((a,h,front-.72),(b,h,front-.72),(b,top(b),front-.72),
                 (a,top(a),front-.72),INK if i%3 else DARK)
        if i<count-1:
            stem(r,h,front,top(r)-h,.118)
        for s in (-1,1):
            x=mid+s*unit*.5
            apex=top(mid)-.087
            low=max(h+.1,min(top(l),top(r))-unit*.64)
            tube(bez((x,low,front),(x,low+.7,front),(mid+s*.47,apex-.53,front),
                     (mid,apex,front)),.085,WHITE,6)
        if rich:
            balusters(mid,h,front+.203,unit-.126)
        # Deeply set sidelights over the balcony, with a gilded leaf in each bay.
        H=top(abs(mid)+unit*.39)-h
        if arched and H>1.32:
            window(mid,h+.07,front-.49,unit*.74,H-.16,False)
        elif H>1.32:
            for k in (-1,1):
                low=h+min(H*.32,1.688)
                x=mid+k*unit*.339
                tube(bez((mid,low,front+.082),(x,low+.34,front+.082),
                         (x,h+H*.72,front+.082),(mid,h+H,front+.082)),.043,EDGE,5)
                beam((x,h+.172,front-.615),(x,h+H*.69,front-.615),.041,GREY)
            beam((mid,h+.24,front+.08),(mid,h+H*.86,front+.08),.047,WHITE)
            if abs(mid)<.1:
                for s in (-1,1):
                    tube(bez((0,h+H*.39,front+.19),(s*1.732,h+H*.62,front+.19),
                             (s*.485,h+H*.87,front+.19),(0,h+H*1.125,front+.19)),.083,WHITE)
    if arched:
        for side in (-1,1):
            start=(side*width*.393,h,front+.11)
            tube(bez(start,(side*width*.36,h+rise*.21,front+.11),
                     (side*width*.089,h+rise*.42,front+.11),(0,h+rise*.72,front+.11)),
                 .139,WHITE,7)
    elif rich:
        for side in (-1,1):
            a=(side*width*.336,h+.165,front+.45)
            b=(0,h+rise-.29,front+.45)
            tube(bez(a,(side*width*.29,h+rise*.45,front+.45),
                     (side*width*.042,h+rise*.68,front+.45),b),.119,LIGHT,7)
    box(0,h-.125,0,w*.86,.232,d-.76,GREY)


def window(x,y,z,w,h,rich=True):
    c=INK if (int(x*13)%5!=1) else '#68523e'
    r=w*.5
    for s in (-1,1):
        curve=bez((x+s*r,y+h*.58,z),(x+s*r,y+h*.842,z),(x+s*r*.34,y+h*.867,z),(x,y+h,z),8)
        path=[(x+s*r,y,z)]+curve
        for a,b in zip(path,path[1:]):
            tri((x,y,z),a,b,c)
        tube(path,.086,LIGHT,6)
        if rich:
            tube(bez((x,y+.27,z+.028),(x+s*r,y+h*.39,z+.028),
                     (x+s*r*.812,y+h*.52,z+.028),(x,y+h*.81,z+.028),7),.032,EDGE,5)
    box(x,y,z,w+.25,.138,.32,WHITE)
    beam((x,y,z),(x,y+h,z),.043,WHITE)
    beam((x-r,y+h*.55,z),(x+r,y+h*.55,z),.033,EDGE)


def hall():
    # The book and the fireplace stay on the central axis of the raised hall.
    with transform(-6,15.82,-16):
        wing(26.8,19.52,6.8,9.38)
        gable(26.8,19.52,6.8,9.38,7)
        colonnade(21.32,6.53,5,7.82,rich=True)
        for sign in (-1,1):
            with transform(sign*10.52,0,.01,90*sign):
                colonnade(15.51,6.53,4,0,True)
                for j in range(4):
                    window(-5.82+3.881*j,.55,-.664,2.93,5.1)
            for z in [-4.38,0,4.38]:
                stem(sign*5.23,0,z,4.88,.232)
            with transform(sign*5.23,0,0,90):
                for j in range(4):fan(-6.57+4.38*j,0,0,4.38,6.42,True)
                box(0,6.506,0,16.8,.288,.53,GREY)
            # The great paired brace spans the whole portico.
            tube(bez((sign*10.73,0,8.02),(sign*10.82,7.267,8.5),
                     (sign*5.72,9.72,8.89),(0,16.59,9.59)),.268,WHITE,9)
            box(sign*7.84,3.025,-7.98,5.65,6.07,.23,LIGHT)
        for z in [-4.38,0,4.38]:
            fan(0,0,z,10.46,6.52,True)
        for x in (-8.56,-4.27,4.27,8.56):
            balusters(x,.032,7.85,3.911)
        # Openings to the rear and the side windows are set back in deep jambs.
        for x in (-8.69,8.69):
            box(x,3.1,2.47,2.73,6.122,.224,GREY)
            window(x,1.19,2.627,2.14,4.53)
        for z in (-5.96,-2.03,1.88,5.89):
            box(0,6.54,z,21.12,.269,.29,SHADE)
        for s in (-1,1):
            for x in (2.13,6.39,10.66):
                tube(bez((s*x,6.75,7.76),(s*x,8.71,7.79),
                         (s*x*.421,9.754,7.79),(0,15.31,7.79)),.116,WHITE)
    # The new building encloses the original hand-bound books, ladder and fire.
def interior():
    with transform(-6,15.82,0):
        library._archive_wall()
        library._archive_details()
        for s in (-1,1):
            for z in (-18.62,-14.91,-11.21):
                library._shelf(9.62*s,z,-90*s)
        library._tables(8.48,-14.81,90)
        library._bench(-7.39,.023,-11.57,3.49)
        library._pendants(0,4.61,-16,1.397,10)


def foothold(x,y,z,w,d):
    # Slabs project over a splayed ledge, the piers carry the outer corners.
    with transform(x,y,z):
        box(0,-3.54,0,w-.679,6.97,d-.64,SHADE)
        for dy,r,t,c in [(-.966,-.126,.328,GREY),(-.661,.01,.256,WHITE),
                         (-.404,.17,.234,GREY),(-.141,.38,.278,LIGHT)]:
            box(0,dy,0,w+r,t,d+r,c)
        for i in (-1,1):
            for j in (-1,1):
                cyl(i*(w/2-.23),-y-.76,j*(d/2-.22),.94,.55,y-.136,GREY,10)


def tower(x,y,z,r,h,flower=False):
    # A petalled open belfry above an octagonal stair shaft.
    with transform(x,y,z):
        waist=h*.615
        cyl(0,-5,0,1.24*r,.691*r,waist+5,LIGHT,8)
        for v,a,b,t,c in [(0,1.28,1.18,.49,GREY),(waist-.68,.76,.97,.5,GREY),
                          (waist-.18,1,1.18,.27,WHITE),(waist+.091,1.211,1.2,.117,GOLD),
                          (h-.48,1.12,1.17,.31,LIGHT),(h-.17,1.26,1.39,.19,WHITE)]:
            cyl(0,v,0,a*r,b*r,t,c,8)
        for j in range(8):
            with transform(angle=45*j):
                beam((0,-.1,1.219*r),(0,waist,.695*r),.167,WHITE,7,.118)
                stem(0,waist+.15,r,h-waist-.46,.134)
                with transform(.353*r,0,.851*r,22.5):
                    fan(0,waist,0,r*.77,h-waist-.39)
                if flower:
                    path=bez((0,h-.36,r),(0,h+1.61*r,1.51*r),(0,h+3.48*r,.36*r),
                             (0,h+5.12*r,0),17)
                    tube(path,[.208-.011*j for j in range(18)],WHITE,8)
                    tube(bez((0,h+.1,.86*r),(0,h+2.67*r,.73*r),(0,h+3.67*r,1.36*r),
                             (0,h+3.59*r,2.02*r)),[.149-.011*k for k in range(13)],EDGE,7)
            if not flower:
                a,b=j*pi/4,(j+1)*pi/4
                def q(t,f):
                    radius=r*(1.44*(1-f)**2+.13*(1-f))
                    return (radius*cos(t),h+f*r*3.16,radius*sin(t))
                for i in range(8):
                    quad(q(a,i/8),q(b,i/8),q(b,(i+1)/8),q(a,(i+1)/8),SLATE)
                tube([q(a,i/8) for i in range(9)],.069,WHITE)
        if flower:
            cyl(0,h,0,.36*r,.082*r,3.96*r,GOLD,10)
            ell(0,h+2.86*r,0,.453*r,.79*r,.453*r,'#fff3b4',12)
        else:
            cyl(0,h+2.53*r,0,.16,0,2.46,EDGE,8)


def lodge():
    # A low, wide inhabited porch on the western lip and a projecting bay.
    with transform(-26.44,11.28,-1.917,14):
        foothold(0,0,0,14.948,11.284)
        wing(18.581,13.47,5.386,7.781)
        gable(18.581,13.47,5.386,7.781,5,arched=True)
        colonnade(14.267,5.116,5,5.44,True,True)
        box(0,2.44,-1.64,13.61,4.88,7.256,LIGHT)
        for i in range(-3,4):
            window(i*1.89,.392,2.026,1.601,4.11)
        for s in (-1,1):
            with transform(s*7.08,0,0,90*s):
                colonnade(10.79,5.119,3,0,True)
                for j in range(-1,2):window(j*3,.53,-.19,2.49,4.11)
    # The ridge behind the lodge runs across the valley.
    with transform(-21.64,23.33,-31.23,86):
        foothold(0,0,0,10.03,25.355)
        wing(12.612,27.67,5.208,7.992)
        gable(12.612,27.67,5.208,7.992,5,False)
        for s in (-1,1):
            with transform(s*4.837,0,0,90*s):
                colonnade(24.801,4.928,8,0,True)
                for j in range(8):window((j-3.5)*3.101,.455,-.833,1.91,3.82,False)
    tower(-29.56,17.62,-22.34,1.86,20.31,True)
    tower(-15.84,23.37,-30.51,1.431,12.24)
    with transform(-19.82,11.2,-5.87,33):
        # A small open belvedere at the bend of the stair.
        cyl(0,-2,0,3.17,3.061,2.0,GREY,16)
        for j in range(10):
            with transform(angle=j*36):
                stem(0,0,2.722,3.11,.149)
                for side in (-1,1):
                    tube(bez((0,2.93,2.722),(side*.094,4.6,2.851),
                             (side*1.77,5.62,.87),(0,6.616,0)),.075,WHITE,6)
        ell(0,6.643,0,.192,.35,.192,GOLD)


def refectory():
    # High dining gallery. A hipped transverse wing meets a deep projecting porch.
    with transform(17.26,19.56,-13.67,-53):
        foothold(0,0,0,13.37,19.65)
        wing(16.41,21.976,5.643,7.575)
        gable(16.41,21.976,5.643,7.575,5,False,True)
        colonnade(12.76,5.364,3,9.573,True,True)
        for s in (-1,1):
            with transform(s*6.381,0,.11,90*s):
                colonnade(18.936,5.368,6,0,True)
                for j in range(6):window((j-2.5)*3.156,.292,-1.29,2.39,4.513,False)
        box(0,2.61,-2.37,9.84,5.22,13.511,GREY)
        for x in (-3,0,3):window(x,.226,4.492,2.58,4.844)
        tower(0,5.49,-5.19,1.54,9.814)
        with transform(5.034,0,2.137,90):
            wing(6.899,5.816,4.71,4.819,False)
            gable(6.899,5.816,4.71,4.819,3,False)
    # A single flight meets the archive terrace under the west windows.
    with transform(5.332,15.82,-10.14,-15):
        for j in range(22):
            box((j+.5)*.295, .085*(j+1),0,.296,.17*(j+1),2.46,LIGHT)
        for side in (-1,1):
            z=side*1.16
            for j in range(12):
                cyl(.59*j,.34*j,z,.084,.061,.87,WHITE)
            beam((0,.864,z),(6.49,4.604,z),.081,WHITE)
        box(0,-1.721,0,2.21,3.42,3.1,GREY)
        cyl(3.63,-8.,0,1.14,.94,8.14,GREY)
        box(3.51,-.29,0,6.44,.559,2.67,LIGHT)
    # A slender hall turns along the eastern bank and looks across the water.
    with transform(38.44,14.18,-4.62,-84):
        foothold(0,0,0,10.76,17.49)
        wing(13.94,20.095,4.85,6.711)
        gable(13.94,20.095,4.85,6.711,5)
        colonnade(10.27,4.584,3,8.4,True,True)
        for s in (-1,1):
            with transform(s*5.081,0,0,90*s):
                colonnade(16.788,4.584,6,0,True)
                for j in range(6):window((j-2.5)*2.815,.42,-.51,2.33,3.715)
        tower(1.154,4.375,-5.37,1.357,7.8)
    # A separate courtyard building, set far back behind the stream.
    with transform(41.3,18.71,-23.74,-39):
        foothold(0,0,0,9.279,11.279)
        wing(11.907,13.821,4.554,4.948,False)
        colonnade(9.016,4.267,3,5.27,True)
        gable(11.907,13.821,4.554,4.948,3,False)
        box(0,2.039,-1.187,8.772,4.078,7.224,LIGHT)
        for x in (-2.8,0,2.8):window(x,.47,2.489,2.021,3.51,False)
    tower(33.86,14.04,-21.65,1.267,11.1)
    tower(3.94,14.96,-13.42,1.696,14.931,True)
    tower(-17.82,12.93,-10.11,1.372,10.491)
    # The river garden has a round plan and an open tracery canopy.
    with transform(24.9,14.03,.48):
        cyl(0,-.57,0,4.16,4.16,.78,GREY,20)
        cyl(0,.21,0,4.11,3.96,.191,LIGHT,20)
        for k in range(10):
            with transform(angle=36*k):
                stem(0,.405,3.62,3.56,.165)
                for side in (-1,1):
                    tube(bez((0,3.54,3.62),(side*.31,5.610,3.94),
                             (side*2.11,6.88,1.5),(0,7.672,0)),.092,WHITE,7)
                with transform(1.058,0,3.248,18):
                    fan(0,.402,0,2.24,4.167)
        cyl(0,7.61,0,.27,0,1.463,EDGE)


def crags():
    # Each bench has its own rock shoulders. Carve a cleft behind the stream.
    roots=[]
    with group('Rock_Shelves'):
        for side in (-1,1):
            for j in range(13):
                x=-13+side*(4.62+rng.uniform(0,9))
                valley_land._crag(rng,x,15,-55+rng.uniform(-5,3),3.3,4.96,rng.uniform(38,55),True)
        for j in range(8):
            valley_land._crag(rng,-22+2.46*j,16,-62,5.14,6.14,rng.uniform(48,59),True)
        for x,y,z,w,d in [(-23.6,23.4,-31.7,10,6.1),(-22.8,16.67,-13.47,4.1,6),
                          (14.16,19.35,-11.15,7.91,9.44),(41.1,18.67,-23.82,6.67,7.546),
                          (26.91,22.3,-33,6.61,7.17),(-26,11.323,-2.53,7.89,5.41),
                          (-13.2,14.67,-9.71,3.92,5.13),(4.977,14.31,-12.42,4.51,6.03)]:
            for j in range(21):
                angle=j*tau/21
                px=x+w*cos(angle)
                pz=z+d*sin(angle)
                r=rng.uniform(1.55,3.081)
                h=y-rng.uniform(.4,3.6)
                if -19<px<6.3 and -27<pz<-6.3:h=min(14.22,h)
                q=valley_land._crag(rng,px,4,pz,r,r*.887,h-4,True)
                if j%3==0 and not (-17<px<6 and pz>-23):
                    roots.append(q)
    with group('Leaf_HighGlades'):
        trees._rng.seed(438)
        for x,y,z,h in [(20.08,13.86,3.09,7.63),(29.18,13.91,2.95,6.03),(11.82,13.88,-3.62,6.5),
                        (-17.4,10.68,.32,7.01),(-33.46,10.8,2.54,9.35),(-28.2,12.1,-11,10.248),
                        (22.4,14,-17.86,12.1),(25.1,14,-13.48,8.14),(42.61,13.8,3.278,7.114)]:
            trees.tree(x,y,z,h,x in (-28.2,29.18),True)
        for x,y,z in roots:
            if z>5 or (-6<x<6 and z>-10):continue
            for j in range(3):
                h=rng.uniform(2.21,6.65)
                valley_land._fir(rng,x+j*.713,y-.88,z+j*.37,h,rng.choice(valley_land.PINE),True)
    # Thread narrow tributaries down the exposed east wall, between the halls.
    with group('Falls_SilverThreads'):
        for x,y,z,run,w in [(27.53,21.13,-29.16,7.22,2.28),(30.1,20.03,-28,6.09,.71)]:
            for j in range(7):
                def at(t,u):
                    return (x+(u-.5)*w*(1+.26*t)+.09*sin(3*t+u*9),
                            y-run*t*t, z+2.141*t+.18*cos(u*6+t))
                for k in range(17):
                    a,b=k/17,(k+1)/17
                    quad(at(a,j/7),at(b,j/7),at(b,(j+1)/7),at(a,(j+1)/7),WATER)


def build():
    library.rgen.seed(985)
    rng.seed(3728)
    with group('Marble_Palaces'):
        hall()
        lodge()
        refectory()
    def separate(name,choices):
        a,c=groups[name]
        assigned=np.zeros(len(c),bool)
        for part,colours in choices:
            mask=np.isin(c.view('V3').ravel(),np.asarray([rgb(k) for k in colours],dtype='u1').view('V3').ravel())
            if mask.any():groups[part]=(a[mask],c[mask])
            assigned|=mask
        groups[name]=a[~assigned],c[~assigned]
    separate('Marble_Palaces',[('Silver_Slate',[SLATE]),('Gold_Gables',[GOLD,EDGE]),
                                ('Glass_Palaces',[INK,DARK,'#68523e']),('Light_Bells',['#fff3b4'])])
    with group('Wood_Furnishings'):
        interior()
    separate('Wood_Furnishings',[('Gold_Bindings',[library.gold,library.brass,library.sun]),
                                  ('Light_Reading',[library.lit,library.flame]),
                                  ('Glass_Cases',library.glass+library.leaded),
                                  ('Stone_Hearth',[library.cream,library.sand,library.dove,library.milk]),
                                  ('Garden_Herbs',library.vine+library.blooms)])
    crags()
