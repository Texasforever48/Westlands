from math import *
import numpy as np, random, contextlib, functools
from functools import lru_cache

def tint(col,f):
    return '#%02x%02x%02x'%tuple(max(0,min(255,int(v*f+.5))) for v in rgb(col))
@lru_cache(None)
def rgb(c):
    c=c.lstrip('#')
    if len(c)==3:c=''.join(i*2 for i in c)
    return tuple(bytes.fromhex(c))
T=(0.,0.,0.,1.,0.)
def pt(p):
    x,y,z=p;ox,oy,oz,c,s=T
    return (ox+c*x+s*z,oy+y*hscale,oz-s*x+c*z)
hscale=1.
@contextlib.contextmanager
def transform(x=0,y=0,z=0,angle=0,scale=1):
    global T,hscale
    saved=T,hscale
    C,S=T[-2:]
    c=cos(radians(angle))*scale;s=sin(radians(angle))*scale
    T=(*pt((x,y,z)),C*c-S*s,S*c+C*s)
    hscale*=scale
    try:yield
    finally:T,hscale=saved
groups={}
faces=[]
colors=[]
def flush():
    faces.clear();colors.clear()
@contextlib.contextmanager
def group(name):
    assert not len(faces)
    yield
    if len(faces):
        a=np.array(faces,dtype='f').reshape(-1,3,3)
        b=np.array(colors,dtype=np.uint8).reshape(-1,3)
        if name in groups:raise ValueError(name)
        groups[name]=(a,b)
        flush()
def tri(a,b,c,col):
    faces.append((pt(a),pt(b),pt(c)));colors.append(rgb(col))
def quad(a,b,c,d,col):
    A,B,C,D=pt(a),pt(b),pt(c),pt(d)
    faces.extend(((A,B,C),(A,C,D)));colors.extend((rgb(col),)*2)
def box(x,y,z,w,h,d,col):
    l,r=x-w*.5,x+w*.5; b,t=y-h*.5,y+h*.5;f,k=z+d*.5,z-d*.5
    for Y in (b,t):quad((l,Y,f),(r,Y,f),(r,Y,k),(l,Y,k),col)
    for X in (l,r):quad((X,b,k),(X,b,f),(X,t,f),(X,t,k),col)
    for Z in (f,k):quad((l,b,Z),(r,b,Z),(r,t,Z),(l,t,Z),col)
@lru_cache(None)
def circle(n):
    return [(cos(i*2*pi/n),sin(i*2*pi/n)) for i in range(n)]
def cyl(x,y,z,rb,rt,h,col,n=12):
    low=[(x+rb*c,y,z+rb*s) for c,s in circle(n)]
    high=[(x+rt*c,y+h,z+rt*s) for c,s in circle(n)]
    for i in range(n):
        if rb and rt:quad(low[i],low[i-1],high[i-1],high[i],col)
        elif rt:tri(low[i],high[i-1],high[i],col)
        else:tri(low[i],low[i-1],high[i],col)
        if i>=2:
            if rt:tri(high[0],high[i],high[i-1],col)
            if rb:tri(low[0],low[i-1],low[i],col)
def unit(a):
    x,y,z=a;l=sqrt(x*x+y*y+z*z) or 1.
    return (x/l,y/l,z/l)
def cross(a,b):
    x,y,z=a;u,v,w=b
    return (y*w-z*v,z*u-x*w,x*v-y*u)
def sub(a,b):return (a[0]-b[0],a[1]-b[1],a[2]-b[2])
def tube(points,r,col,n=6):
    if len(points)<2:return
    rs=[r]*len(points) if isinstance(r,(float,int,np.number)) else r
    last=None;u=None
    for j,(p,R) in enumerate(zip(points,rs)):
        direction=unit(sub(points[min(len(points)-1,j+1)],points[max(0,j-1)]))
        if u is None:u=(0,1,0) if abs(direction[1])<.9 else (1,0,0)
        v=unit(cross(direction,u));u=cross(v,direction)
        ring=[(p[0]+R*(c*u[0]+s*v[0]),p[1]+R*(c*u[1]+s*v[1]),p[2]+R*(c*u[2]+s*v[2])) for c,s in circle(n)]
        for i in range(n):
            if last is not None:quad(last[i-1],last[i],ring[i],ring[i-1],col)
            if i>=2 and R>0:
                if j==0:tri(ring[0],ring[i],ring[i-1],col)
                if j==len(points)-1:tri(ring[0],ring[i-1],ring[i],col)
        last=ring
def beam(a,b,r,col,n=6,r2=None):tube((a,b),(r,r if r2 is None else r2),col,n)
def ell(x,y,z,rx,ry,rz,col,n=10,m=6):
    A=None
    for j in range(0,m+1):
        b=pi*(j/m-.5)
        B=[(x+rx*cos(b)*c,y+ry*sin(b),z+rz*cos(b)*s) for c,s in circle(n)]
        if A is not None:
            for i in range(n):
                if j==1:tri(A[i],B[i-1],B[i],col)
                elif j==m:tri(A[i],A[i-1],B[i],col)
                else:quad(A[i],A[i-1],B[i-1],B[i],col)
        A=B
def bez(a,b,c,d,steps=12):
    return [tuple((1-t)**3*x+3*t*(1-t)**2*y+3*t*t*(1-t)*z+t**3*w for x,y,z,w in zip(a,b,c,d)) for t in (i/steps for i in range(steps+1))]
