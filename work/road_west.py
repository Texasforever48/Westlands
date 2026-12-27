"""Four landscapes along the Great East Road and beyond its old milestones."""
from geo import *
from valley_land import _broadleaf,_crag,_fir
from hinterland import _fb
R=random.Random()
u=R.uniform
pick=R.choice
def mat(m):
    return group(m+'_Road'+str(len(groups)))
def ease(t):
    t=min(1,max(0,t));return t*t*(3-2*t)
def lump(x,z):
    return (.52*sin(.084*x+.119*z)+.48*cos(.063*x-.084*z)+.18*sin(.18*x+.033*z)+.072*cos(.55*z+.25*x)+.027*sin(.74*x-.59*z))
def land(mode):
    def Y(x,z):
        d=hypot(x,z)
        p=lump(x,z)
        a=ease((d-10)/28)
        h=2.+(.071*sin(.88*x+.24*z)*cos(.91*z)+.05*cos(2*x-.54*z))*a
        if mode==15:
            return 38.7+(.16*p+.041*sin(x*1.2+z*.58)+.043*cos(x*.75-z*1.47))*ease((d-5)/6) -ease((d-12+p*1.21)/42)*(35.-5.7*p-.31*sin(1.9*z+x)) + ease((d-82)/153)*(14+15*lump(x*.192,z*.187)+2.81*lump(x*.481,z*.445))
        if mode==16:
            shore=1.9+sin(x*.85)*.32+cos(x*.41)*.56
            return 1.01+.09*p -4.8*ease((z-shore)/4.3) - 2.4*ease(max(0,z-.83)/4.95)*ease((3.63-abs(x))/1.54)+ease((d-36)/132)*(58+25*p+11*cos(x*.45-z*.41))
        h+=a*(3+3.8*p)+ease((d-60)/130)*(14+12*lump(x*.58,z*.54)+4*p)
        if mode==13:
            h+=ease((-z+4)/8)*(2.85+.47*p)*ease((abs(x)-3.89)/4.6)
        return h
    k=np.r_[np.linspace(.36,18,50),np.geomspace(18.63,564,110 if mode==15 else 72)]
    k=np.r_[-k[::-1],0,k]
    x,z=np.meshgrid(k,k)
    rng=np.random.default_rng(180+mode)
    dx=np.minimum(np.r_[1,np.diff(k)],np.r_[np.diff(k),1])
    x+=rng.uniform(-.2,.2,x.shape)*dx;z+=rng.uniform(-.2,.2,x.shape)*dx[:,None]
    y=np.vectorize(Y)(x,z)
    # Keep distant, sparse samples from aliasing into vertical spines.
    mask=(np.hypot(x,z)>84)
    for _ in range(4):
        p=np.pad(y,1,mode='edge')
        smooth=(p[1:-1,1:-1]*4+2*(p[:-2,1:-1]+p[2:,1:-1]+p[1:-1,:-2]+p[1:-1,2:])
               +p[:-2,:-2]+p[2:,:-2]+p[:-2,2:]+p[2:,2:])/16
        y[mask]=smooth[mask]
    g=np.stack([x,y,z],axis=-1).astype('f')
    a,b,c,d=g[:-1,:-1],g[1:,:-1],g[1:,1:],g[:-1,1:]
    A=np.concatenate([np.stack([a,b,c],2).reshape(-1,3,3),np.stack([c,d,a],2).reshape(-1,3,3)])
    x,y,z=A.mean(1).T
    lo=_fb(x,z,18,826)+.55*_fb(x,z,5,923)+.27*_fb(x,z,.94,470)
    c=np.clip(.45+lo*.43,0,1)[:,None]
    ca,cb=[((76,118,61),(161,180,81)),((67,83,45),(142,143,89)),((76,95,61),(161,147,84)),((60,71,71),(115,112,93))][mode-13]
    colors=(np.array(ca)*(1-c)+np.array(cb)*c)*rng.uniform(.926,1.063,c.shape)
    colors=colors.clip(0,255).astype('u1')
    groups[('Rock' if mode==16 else 'Grass')+'_Land']=A,colors
    return Y
def grove(Y,near,distant=310,alpine=False):
    branches=[]
    with mat('Leaf'):
        for x,z,h in near:
            _broadleaf(R,x,Y(x,z)-.24,z,h,pick(['#608440','#618e43','#868847','#4a7342','#697e35']),branches,True)
        for _ in range(distant):
            angle=u(0,tau);r=u(24,150)
            x,z=r*cos(angle),r*sin(angle)
            if alpine:
                _fir(R,x,Y(x,z)-1,z,u(4,12),pick(['#254d3e','#2c473c','#224336']),False)
            else:
                _broadleaf(R,x,Y(x,z)-.45,z,u(3,10),pick(['#3f6437','#355b3a','#637a3e','#527849']),branches,False)
    with mat('Wood'):
        for a,b,r,t,col in branches:beam(a,b,r,col,5,t)
def tufts(x,y,z,h,col,count=6):
    for j in range(count):
        t=u(0,tau);X=x+u(-.092,.092);Z=z+u(-.092,.092)
        r=u(.03,.114)*h
        tri((X-sin(t)*r,y-.025,Z+cos(t)*r),(X+sin(t)*r,y-.025,Z-cos(t)*r),
            (X+.43*h*cos(t),y+u(.54,1.25)*h,Z+.43*h*sin(t)),tint(col,u(.7,1.24)))
def petals(x,y,z,s=.8):
    hue=pick(['#f5e4ce','#fffbee','#f7db74','#ecb465','#eedccf','#ae8bb0'])
    for k in range(R.randint(3,7)):
        t=u(0,6.28);r=u(.015,.19)*s
        a,b=x+r*cos(t),z+r*sin(t)
        h=u(.19,.52)*s
        tri((a-.01,y,b-.013),(a+.01,y,b+.013),(a,y+h+.027,b),'#51752d')
        for l in range(3):
            T=t+tau*l/3
            w=.037*s
            tri((a,y+h-.013,b),(a+w*cos(T),y+h+.046*s,b+w*sin(T)),(a+w*cos(T+2.04),y+h+.038*s,b+w*sin(T+2.04)),tint(hue,u(.81,1.18)))
def loop(x,y,z,rad,r,col,start=0,end=tau,n=48):
    tube([(x+rad*cos(start+(end-start)*i/n),y+rad*sin(start+(end-start)*i/n),z) for i in range(n+1)],r,col,7)
def brickring(x,y,z,ri,ro,dep,lo,hi,n,tones):
    for i in range(n):
        a=lo+(hi-lo)*(i+.023)/n;b=lo+(hi-lo)*(i+.977)/n
        r=ro*u(.986,1.015);v=z+dep*u(.903,1.087)
        def q(t,d,w):return x+d*cos(t),y+d*sin(t),w
        A=[q(a,ri,v),q(b,ri,v),q(b,r,v),q(a,r,v)]
        B=[(X,Y,z) for X,Y,Z in A]
        c=pick(tones)
        quad(*A,c);quad(*B,c)
        for j in range(4):quad(A[j],B[j],B[j-1],A[j-1],c)
def hearth(x,y,z,h):
    box(x,y+h/2,z,.75,h,.65,'#9e7960')
    for dh,w,t in [(0,.86,.16),(.16,.72,.09),(.25,.88,.08)]:
        box(x,y+h+dh,z,w,t,w-.07,'#825039')
    for X in [x-.173,x+.173]:
        cyl(X,y+h+.24,z,.162,.129,.4,'#995c45',10)
        cyl(X,y+h+.58,z,.168,.168,.096,'#854932',12)
        cyl(X,y+h+.678,z,.12,.12,.004,'#241e21',12)
def oak_fence(points,h):
    for j,(x,y,z) in enumerate(points):
        box(x,y+h*.447,z,.109,h,.108,'#89684a')
        if j:
            X,Y,Z=points[j-1]
            for H in [.325,.767]:beam((x,y+h*H,z),(X,Y+h*H,Z),.055,'#967951',5)
def build(i):
    R.seed(57122+i)
    Y=land(i)
    return {13:shire,14:bree,15:weathertop,16:moria}[i](Y)

def shire(Y):
    def path(z):return .57*sin(.712*z)-.081*z
    with mat('Grass'):
        # The grass roof drops gently around the porch at either end of the facade.
        def p(i,j):
            x=i*.2;z=-j*.24
            y=1.67+(3.06+.31*cos(x*.56+z*.28)+.19*sin(z*.72)+.065*cos(x*2+z))*ease((8.5-abs(x))/4.5)*ease((13.57+z)/6.11)
            return x,y,z-.32+ease((abs(x)-3.62)/2.8)*2.15
        for i in range(-43,43):
            for j in range(57):quad(p(i,j),p(i+1,j),p(i+1,j+1),p(i,j+1),tint('#84a844',u(.83,1.11)+.07*sin(i*.19)))
        for _ in range(1840):
            x,y,z=p(R.randrange(-30,30)+u(0,1),u(0,18))
            tufts(x,y,z,u(.1,.245),pick(['#829c3b','#91a54a','#778d39']),5)
        for _ in range(4680):
            x=u(-10,10);z=u(.42,13)
            if abs(x-path(z))>.97:tufts(x,Y(x,z),z,u(.09,.388),pick(['#678e32','#9ca843','#578735','#80a53e']))
        for k in range(410):
            x=u(1.27,5.17)*pick([-1,1]);z=u(.48,5.9)
            if z>1.75 and abs(x)>2.4 and abs(z-5.1)>.52:continue
            if abs(x-path(z))>1.25:petals(x,Y(x,z),z,u(.64,1.74))
    with mat('Cloth'):
        box(0,3.15,-1.836,10.4,2.72,3.33,'#ddc18b')
        for i in range(-27,27):
            x,y,z=p(i,0);X,B,Z=p(i+1,0)
            quad((x,1.7,z),(X,1.7,Z),(X,B,Z),(x,y,z),'#b48a5e')
    with mat('Stone'):
        hearth(-2.49,3.81,-2.02,2.37)
        for k in range(18):
            z=.13+k*.604
            x=path(z)
            with transform(x,2.022,z,u(-6,6)):
                box(0,-.056,0,u(1.46,1.87),.16,u(.53,.61),pick(['#ad9e84','#bbae99','#9a937e']))
        for x,r in [(0,1.10),(-2.62,.68),(2.47,.646)]:
            brickring(x,3.212,.01,r,r+.21,.141,0,tau,34 if x==0 else 22,['#915035','#a76448','#844b35','#b57252'])
        for j in [-1,1]:
            for k in range(7):box(j*(1.336+k*.556),2.27,.016,.551,.55,.24,'#a58b63')
        for j in [-1,1]:
            for k in range(6):box(j*(1.494+k*.487),4.492,.061,.445,.192,.197,'#92603c')
    with mat('Wood'):
        box(0,4.53,.04,10.4,.165,.52,'#6f3e24')
        for x in [-4.36,-1.63,1.59,4.03]:
            box(x,3.15,.02,.16,2.74,.225,'#704127')
            for sign in [-1,1]:beam((x,4.1,.04),(x+.48*sign,4.53,.04),.081,'#643823',6)
        for i in range(32):
            l=-1.09+i*2.18/32;X=l+.065
            a=sqrt(1.21-l*l);b=sqrt(1.21-X*X)
            quad((l,3.212-a,.148),(X,3.212-b,.148),(X,3.212+b,.148),(l,3.212+a,.148),tint('#288754',u(.84,1.14)))
        beam((0,3.212,.01),(0,3.212,.14),1.11,'#143f2d',60)
        loop(0,3.212,.147,1.08,.084,'#165131')
        loop(0,3.212,.166,.956,.025,'#246842')
        for x,r in [(-2.62,.68),(2.47,.646)]:
            for k in range(-2,3):
                a=sqrt((r-.024)**2-(k*.24)**2)
                box(x+.24*k,3.212,.186,.025,2*a,.052,'#70412b')
                box(x,3.212+.24*k,.186,2*a,.028,.052,'#70412b')
            loop(x,3.212,.153,r-.042,.054,'#774330')
            box(x,2.54,.13,1.6,.082,.418,'#724228')
        for s in (-1,1):
            oak_fence([(s*(1.29+j*.77)+.12,Y(s*(1.29+j*.77),5),5.04+sin(j*.2+s)*.46) for j in range(12)],1.)
        with transform(-1.19,2.04,4.73,-14):
            for k in range(8):
                h=.89+.16*cos(k*.89)
                box(.189*k,h*.5,0,.118,h,.065,'#987854')
            for h in (.2,.75):box(.67,h,-.04,1.49,.077,.067,'#735732')
            beam((0,.16,-.054),(1.31,.77,-.054),.052,'#825537',4)
    with mat('Glass'):
        for x,r in [(-2.62,.68),(2.47,.646)]:
            beam((x,3.212,.054),(x,3.212,.148),r-.013,'#eaad61',42)
    with mat('Bronze'):
        beam((0,3.172,.149),(0,3.172,.217),.124,'#d8ab55',28)
        ell(0,3.172,.267,.091,.098,.093,'#ffc055',12)
        box(0,2.572,.182,.332,.108,.038,'#ba934d')
        for s in (-1,1):
            for x in (-.876,.876):beam((x,3.21+.43*s,.16),(.57*x,3.21+.43*s,.16),.023,'#78603b')
    grove(Y,[(-2.01,-5.11,10.91),(-8.54,1.7,8.4),(9.44,3.7,9.8),(11,8,6),(-13,4,6.8),(-6.43,12.5,6.2),(7.93,18,11.2)])
    rose_banks()
    return (3.98,4.07,10.91),(-.5,3.57,.35),48,0,(-1.3,.21,-.86),False

def lantern(x,y,z,s=1):
    with transform(x,y,z,0,s):
        with mat("Bronze"):
            beam((0,.5,-.45),(0,.5,0),.023,'#4c3825')
            tube([(0,.143,-.49),(0,.393,-.27),(0,.494,-.153)],.024,'#63513c')
            cyl(0,.21,0,.215,.036,.167,'#795439',6)
            cyl(0,.372,0,.044,.044,.128,'#665135')
            cyl(0,-.237,0,.172,.191,.057,'#735638',6)
            for a,b in circle(6):beam((a*.144,-.19,b*.144),(a*.183,.21,b*.183),.013,'#554332',4)
        with mat('Light'):cyl(0,-.191,0,.134,.169,.413,'#fff3b4',6)

def barrel(x,y,z,s):
    with transform(x,y,z,0,s):
        with mat('Wood'):
            cyl(0,.0,0,.332,.401,.46,'#9a6d46',14);cyl(0,.46,0,.401,.332,.46,'#84603f',14)
        with mat('Metal'):
            for h in [.05,.29,.675,.84]:
                r=.35+min(h,.92-h)*.138
                cyl(0,h,0,r,r,.044,'#666255',14)
def inn_sign():
    with mat('Metal'):
        # Projecting ironwork, gilded horseshoe above an arch of acorns.
        beam((2.14,5.01,.13),(2.14,5.01,2.03),.055,'#362f22')
        tube(bez((2.14,4.67,.1),(2.14,4.694,.781),(2.14,5.54,1.32),(2.14,5.01,1.93)),.036,'#58462e')
        for X in (1.63,2.65):beam((2.14,5.01,1.769),(X,4.58,1.769),.025,'#735435')
    with transform(2.14,4.032,1.77,-8):
        with mat('Wood'):
            box(0,0,0,1.537,1.141,.15,'#203d36')
            beam((0,0,-.1),(0,0,.094),.729,'#23453b',18)
        with mat('Gold'):
            loop(0,.011,.11,.681,.033,'#dba458')
            for r in (.259,.361):
                loop(0,.081,.142,r,.048,'#f5be60',.799*pi,2.205*pi,26)
            for s in (-1,1):
                beam((s*.251,.276,.141),(s*.393,.31,.141),.054,'#eec75f')
                for h in (.388,.13,-.12,-.38):
                    ell(s*.675,h,.091,.024,.024,.024,'#c6a552',7,4)
            for k in range(7):
                ell((k-3)*.099,-.491+.021*(k-3)**2,.139,.061,.041,.02,'#c99049',7,4)
def town_house(w,d,levels,main=False):
    # Gable faces the street. Each storey slightly overhangs the one below.
    t=levels*2.64
    W=w/2
    pitch=R.uniform(.74,1.136)
    apex=t+pitch*W
    wood=pick(['#62422e','#573b29','#694537','#584332'])
    plaster=pick(['#e1d4bb','#debf99','#e5caa4','#decab3','#cbbea7'])
    shingles=pick(['#4a4e52','#365658','#784639','#693e37','#655456'])
    windows=[]
    with mat('Stone'):
        box(0,.21,-d/2,w,.733,d,'#786958')
        hearth(-w*.272,t-.37,-d*.46,apex-t+.67)
    for l in range(levels):
        h=2.64*l
        a=W+.121*l;b=.17*l
        n=3 if w>5.1 else 2
        with mat('Cloth'):
            box(0,h+1.32,-d/2+b/2,2*a,2.64,d+b,plaster if l>0 else tint(plaster,.71))
            if l==levels-1:
                for z in (-d,b):tri((-a,t,z),(a,t,z),(0,apex,z),plaster)
        with mat('Wood'):
            for X in (-a,a):
                for z in [b,-d*.47,-d]:box(X,h+1.32,z,.234,2.723,.258,wood)
                for H in (h+.249,h+2.594):box(X,H,-d/2+b/2,.213,.206,d+b+.195,wood)
                for x in (-1,1):
                    z=b if x>0 else -d
                    beam((X,h+2.541,z),(X*.612,h+1.025,z),.098,wood,5)
            for j in range(1,n):box(-a+2*a*j/n,h+1.32,b,.143,2.64,.181,wood)
            for dh in (.12,.479,2.567):box(0,h+dh,b,2*a+.153,.173,.202,wood)
            for k in range(n+1):
                beam((-a+2*a*k/n,h+1.91,b+.04),(-a+2*a*k/n,h+2.73,b+.319),.114,wood,5)
        for j in range(n):
            x=-a+2*a*(j+.5)/n
            if l==0 and j==n//2:
                with mat('Wood'):
                    box(x,1.091,.057,1.26,2.182,.134,'#35271f')
                    for j1 in range(8):box(x-.469+j1*.134,1.042,.143,.126,2.094,.069,tint('#6e4730',u(.87,1.12)))
                    for H in (.324,1.637,2.15):box(x,H,.221,1.253,.107,.051,'#4f3424')
                with mat('Bronze'):ell(x-.396,1.079,.257,.063,.063,.063,'#ba995a')
                with mat('Stone'):
                    for q in range(2):box(x,.042+.083*q,.318,1.672-q*.16,.106,.734-.22*q,'#8d8070')
                if not main:lantern(x-.82,2.,.524)
            else:windows.append((x,h+1.473,b,min(.948,w/n*.51)))
    front=.17*(levels-1)
    windows.append((0,t+.877,front,.795))
    with mat('Roof'):
        for s in [-1,1]:
            quad((0,apex+.128,-d-.446),(s*(a+.43),t-.139,-d-.446),
                 (s*(a+.43),t-.139,front+.61),(0,apex+.128,front+.61),shingles)
    with mat('Wood'):
        for s in (-1,1):
            for z in (front+.608,-d-.446):
                beam((0,apex+.132,z),(s*(a+.456),t-.109,z),.129,wood,6)
                beam((0,apex+.123,z),(s*(a+.354),t-.313,z),.068,'#b08152',5)
            beam((s*(a+.427),t-.139,front+.62),(s*(a+.427),t-.139,-d-.455),.139,wood,6)
            for k in range(3):
                x=s*(k+1)*a*.235
                h=(apex-t)*(1-abs(x/a))
                box(x,t+h/2,front,.131,h,.134,wood)
            box(0,t+.18,front,2*a,.173,.201,wood)
            beam((0,t+1.53,front),(s*a*.457,t,front),.081,wood,5)
        beam((0,apex+.166,-d-.455),(0,apex+.166,front+.632),.146,'#633f32',6)
        for x,y,z,b in windows:
            box(x,y,z+.064,b+.19,1.36,.152,'#492f22')
            for k in [-.5,0,.5]:box(x+k*b,y,z+.189,.041,1.27,.064,wood)
            for k in [-.556,-.182,.182,.556]:box(x,y+k,z+.189,b,.047,.055,wood)
            box(x,y-.641,z+.121,b+.238,.119,.401,wood)
            if R.random()<.54:
                for side in (-1,1):
                    X=x+side*(b*.76+.08)
                    box(X,y,z+.079,b*.424,1.16,.091,pick(['#704731','#394637','#1c4845']))
                    for h in [-.368,.367]:box(X,y+h,z+.14,b*.424,.071,.044,wood)
    panes=[pick(['#efc273','#ba8e55','#db9141','#644530','#fdbc69']) for _ in windows]
    for lit in (False,True):
        with mat('Inn' if lit else 'Glass'):
            for i,((x,y,z,b),tone) in enumerate(zip(windows,panes)):
                warm=(i in (0,1,2,3,5)) if main else (i==1 or (i>2 and tone=='#fdbc69'))
                if lit==warm:box(x,y,z+.149,b,1.16,.053,tone)
    if main:
        inn_sign()
        pub()
        for x in (-1.66,1.586):lantern(x,2.136,.588,1.19)
        for a,z,s in [(-3.789,1.45,.926),(-3.244,1.39,.745),(3.157,1.384,.823),(3.488,2.13,.672)]:
            barrel(a,0,z,s)
def booth():
    with mat('Wood'):
        for x in (-1.46,1.46):
            box(x,1.11,.71,.084,2.52,.091,'#714e31')
            box(x,.47,.53,.119,.947,1.091,'#5c3b23')
        box(0,.86,.571,3.2,.119,1.111,'#6e4f34')
        for i in range(3):
            x=(i-1)*.944
            for z in (.21,1.02):box(x,1.025,z,.9,.213,.051,'#a3794a')
            for v in (-1,1):box(x+.423*v,1.025,.6,.049,.214,.837,'#885b38')
        beam((-1.7,2.395,.713),(1.7,2.395,.713),.059,'#55391f')
    with mat('Cloth'):
        for j in range(13):
            x=-1.69+.26*j
            c='#b5794e' if j%2 else '#cbbc91'
            quad((x,2.78,-.58),(x+.26,2.78,-.58),(x+.26,2.356,1.03),(x,2.356,1.03),c)
            quad((x,2.356,1.03),(x+.26,2.356,1.03),(x+.26,2.13,1.03),(x,2.13,1.03),c)
        for j in range(3):
            for k in range(54):
                x=u(-.332,.332);z=u(-.3,.3)
                ell((j-1)*.944+x,1.21-.35*(x*x+z*z)+u(-.043,.043),.612+z,.077,.067,.072,
                    tint(['#b64326','#bcaa4f','#799340'][j],u(.617,1.24)),6,4)
def bree(Y):
    with mat('Stone'):
        box(0,1.908,0,27,.271,49,'#685d4f')
        for j in range(-66,50):
            x=-5-u(0,.27)
            while x<6.9:
                d=u(.293,.521)
                box(x+d/2,2.037+u(-.009,.009),j*.264,d-.017,.091,.249,pick(['#897b6c','#84786b','#a18c72','#726760','#797970','#97826e']))
                x+=d
    with transform(-3.35,2.071,-3.796,19):town_house(7.72,6.24,2,True)
    for x,z,w,a,l in [(-9.45,-.41,5.81,49,3),(-9.84,5.94,6.8,93,2),(-7.85,12.619,6.5,104,2),
                       (4.88,-9.59,7.13,-49,2),(6.82,-2.76,5.47,-73,2),(6.83,3.12,5.997,-93,3),
                       (6.795,9.58,6.679,-90,2),(6.171,16,5.72,-105,2),(2.49,-20.84,5.52,-19,2),
                       (-5.61,20,7,174,2),(1.32,19.866,6.35,181,2),(-5.53,-19,7,7,3)]:
        with transform(x,2.072,z,a):town_house(w,6,l)
    with transform(4.46,2.083,1.58,-56):booth()
    with transform(-4.16,2.09,2.79,16):cart()
    for x,z in [(-6.4,5.42),(-6.89,5.92),(4.41,-3.21),(5.18,-3.891),(4.945,-2.71)]:
        barrel(x,2.079,z,u(.917,1.254))
    grove(Y,[(-16.04,-5,10.5),(13,-12,12),(15,4,12),(-2.321,-14.432,9.201)],108)
    return (2.439,3.74,8.21),(-1.39,5.32,-3.76),55,1,(-.97,.095,-.81),False

def weathertop(Y):
    # The surviving inner arcade stands at the north-west edge of the hill.
    # More than half of the outer wall has slipped away down the scarp.
    palette=['#817d71','#77786d','#72716c','#939185','#646866','#7b7466','#888680']
    with mat('Stone'):
        for j in range(298):
            r=u(1,10.98);a=u(0,tau);x=r*cos(a);z=r*sin(a)
            with transform(x,Y(x,z)-.052,z,u(-11,11)):
                box(0,0,0,u(.35,.97),u(.083,.201),u(.255,.687),pick(palette))
        for j in range(6):
            for i in range(55):
                a=tau*i/55
                if j>0 and sin(3*a)+.84*cos(5*a)+u(-.27,.39)<j*.53-1.83:continue
                if abs(a-4.55)<.24 or abs(a-1.44)<.17:continue
                r=10.56+.11*sin(a*13)+u(-.048,.055)
                x=r*cos(a);z=r*sin(a)
                with transform(x,Y(x,z)+.025+j*.363,z,-degrees(a)+u(-3,3)):
                    box(0,0,0,u(.79,.991),u(.349,.431),u(1.14,1.25),pick(palette))
        for j in range(8):
            a=j*tau/8
            if j in [1,2]:continue
            with transform(0,38.66,0,-degrees(a)):
                with transform(8.261,0,0):
                    ht=[6,3,5,9,12,16,16,11][j]
                    for y,r,h in [(0,1.12,.29),(.27,.912,.203),(.457,.821,.122)]:
                        cyl(0,y,0,r,r-.025,h,pick(palette),8)
                    for k in range(ht):
                        r=.649-.113*k/ht
                        cyl(u(-.025,.025),.56+.315*k,u(-.022,.022),r,r-.014,.316,pick(palette),10)
                    for l in range(4):
                        with transform(0,0,0,l*90):
                            for m in range(ht-1):
                                if l==1 and m>ht-4:break
                                cyl(.54,.56+m*.315,0,.184,.176,.316,pick(palette),7)
                    h=.56+ht*.315
                    if j in [3,5,6,7]:
                        for b,r,w in [(h,.683,.106),(h+.106,.719,.135),(h+.238,.866,.196)]:
                            cyl(0,b,0,r,r+.043,w,pick(palette),8)
                        box(0,h+.487,0,1.63,.221,1.61,pick(palette))
        span=8.261*sin(pi/8)
        # The centre arch is intact, with a broken springer on each side.
        for k,l,h in [(4,0,.77),(5,0,pi),(6,2.07,pi)]:
            a=(k+.5)*tau/8
            with transform(8.261*cos(a)*cos(pi/8),38.66,8.261*sin(a)*cos(pi/8),-degrees(a)-90):
                brickring(0,6.16,-.48,span-.574,span+.17,.966,l,h,int(8*(h-l)),palette)
                brickring(0,6.16,.431,span-.645,span-.503,.167,l,h,int(9*(h-l)),palette)
                brickring(0,6.16,-.519,span-.649,span-.489,.153,l,h,int(9*(h-l)),palette)
    with mat('Rock'):
        for _ in range(128):
            t=u(0,tau);r=u(7,14)
            x=r*cos(t);z=r*sin(t)
            s=u(.106,1.43)
            _crag(R,x,Y(x,z)-.076,z,s,.694*s,s*u(.43,1.218),s>.65)
        for _ in range(229):
            t=u(0,tau);r=u(14,23)
            x=r*cos(t);z=r*sin(t);s=u(.39,3.517)
            _crag(R,x,Y(x,z)-.49,z,s,.791*s,s*u(.541,1.15),s>2.51)
    with mat('Grass'):
        for j in range(8630):
            t=u(0,tau);r=u(3.2,18.4)
            x=r*cos(t);z=r*sin(t)
            if .7*sin(x*2)+cos(z*.77)+u(-.85,1.)<-.55:continue
            tufts(x,Y(x,z),z,u(.11,.42),pick(['#90894c','#7c8538','#998c46','#5c7737','#899c53']),7)
        for _ in range(226):
            t=u(0,tau);r=u(8.32,11.39)
            x=r*cos(t);z=r*sin(t)
            tufts(x,Y(x,z),z,u(.341,.81),pick(['#655e3b','#544b36','#6b6b34']),14)
    with mat('Leaf'):
        for column in (3,4,5,7):
            theta=column*tau/8
            for vine in range(4):
                angle=u(0,tau)
                L=u(1.041,2.941)
                for j in range(28):
                    a=angle+.05*j+.21*sin(j*.321)
                    x=8.261*cos(theta)+.715*cos(a)
                    z=8.261*sin(theta)+.715*sin(a)
                    y=38.77+L*j/28
                    for _ in range(4):
                        t=u(0,tau)
                        tri((x,y,z),(x+.128*cos(t),y+.029,z+.148*sin(t)),(x+.111*sin(t),y-.107,z-.145*cos(t)),pick(['#47612e','#3c5f29','#66863e']))
    branches=[]
    with mat('Leaf'):
        for _ in range(520):
            a=u(0,tau);r=u(44,185)
            x=r*cos(a);z=r*sin(a)
            _broadleaf(R,x,Y(x,z)-.64,z,u(3,7),pick(['#405737','#5c7841','#687640']),branches,False)
    return (4.03,42.71,10.82),(-.211,42.311,-3.81),45,1,(-1.23,.213,-1.24),False

def winter_root(x,y,z,h,sign):
    col=pick(['#493d33','#564c40','#514638'])
    def shoot(p,heading,depth,L,r,angle):
        turn=u(-.38,.38)
        a,b,c=p
        v=[p]
        for i in range(4):
            q=heading+turn*i*.62+u(-.23,.23)
            b+=sin(q)*L/4;a+=cos(q)*cos(angle)*L/4;c+=cos(q)*sin(angle)*L/4
            v.append((a,b,c))
        tube(v,[r,r*.861,r*.74,r*.67,r*.52],col,7 if depth>2 else 5)
        if depth>0:
            shoot(v[-1],q+u(-.34,.34),depth-1,L*u(.58,.77),.566*r,angle+u(-.82,.74))
            shoot(v[2],heading+u(.46,.96)*sign,depth-1,L*.679,.47*r,angle-u(.52,1.27))
            if depth>1:shoot(v[3],heading-u(.49,1.14)*sign,depth-1,L*.582,.359*r,angle+u(.5,1.43))
    for i in range(12):
        a=tau*i/12
        tube([(x,y+h*.165,z),(x+.54*cos(a),y+.367,z+.51*sin(a)),
              (x+1.65*cos(a),y+.081-.126*max(0,sin(a)),z+1.47*sin(a)),(x+2.8*cos(a),y-.267-1.3*max(0,sin(a)),z+2.581*sin(a))],
             [.272,.218,.103,.036],col,7)
    k=(x+sign*.352,y+h*.336,z-.256)
    tube([(x,y-.477,z),(x,y+.39,z),(x-.125*sign,y+h*.18,z-.111),k],[.727,.606,.473,.354],col,11)
    shoot(k,pi/2+sign*.146,5,.31*h,.324,-.18)
    shoot(k,pi/2-sign*.775,4,.246*h,.183,.344)
    shoot((x,y+h*.19,z),pi/2+sign*.806,4,.204*h,.265,-.413)
    for i in range(11):
        a=i*tau/11
        tube([(x+.602*cos(a),y+.21,z+.586*sin(a)),(x-.125*sign+.438*cos(a),y+h*.18,z-.111+.43*sin(a)),
             (k[0]+.319*cos(a),k[1],k[2]+.321*sin(a))],[.131,.072,.044],tint(col,u(.62,1.16)),6)
def moria(Y):
    with mat('Rock'):
        for i in range(-27,28):
            x=i*3.46
            z=-7.91+u(-1.1,.56)+4*cos(i*.31)+2.81*abs(sin(.35*i))
            if abs(x)<6:z=-8
            h=u(37,71)
            _crag(R,x,-.43,z-6.85,u(5.81,9.2),8.06,h,True)
        for sign in (-1,1):
            for j in range(37):
                x=sign*u(5.6,39.6);z=u(-7.45,1.67)
                h=u(5.34,16.9)
                _crag(R,x,-.4,z,u(1.59,4.32),u(1.423,3.143),h,True)
            for j in range(88):
                x=sign*u(5.11,32);z=u(1.94,10.08)
                h=u(.358,2.44)
                _crag(R,x,-.45,z,h*u(.65,1.4),h*.856,h,True)
        for j in range(117):
            x=u(-10,10);z=u(2.6,3.74)
            if abs(x)<3.66:continue
            _crag(R,x,.41,z,u(.24,.86),.75,u(.14,.718),False)
        # One continuous uprush of stone, with the two doors flush to its face.
        for i in range(-5,5):
            x=i*1.324
            for j in range(13):
                y=-.451+j*2.082
                def place(a,b):
                    t=ease((abs(a)-2.8)*.438)+ease((b-8)*.194)
                    return a-.201*t,b,.158*t+.461*t*sin(2.27*a+.223*b)+.271*t*cos(.382*a+.592*b)
                quad(place(x,y),place(x+1.324,y),place(x+1.324,y+2.082),place(x,y+2.082),'#515961')
    with mat('Stone'):
        for j in range(9):
            box(0,1.178-j*.173,.69+j*.597,5.221+j*.188,.229,.63,tint('#747d82',u(.753,1.134)))
        for s in [-1,1]:
            box(s*1.284,3.473,.12,2.56,4.417,.147,'#525d60')
            box(s*2.813,3.392,.08,.419,5.023,.593,'#505656')
            for h,w,b in [(1.051,.768,.295),(1.34,.604,.204),(5.692,.612,.178),(5.878,.763,.192)]:
                box(s*2.813,h,.095,w,b,w,'#697177')
        beam((0,5.487,.024),(0,5.487,.187),2.548,'#555d59',72)
        box(0,3.852,.224,.048,5.352,.044,'#1d232b')
        brickring(0,5.69,.025,2.467,2.971,.261,0,pi,25,['#63686b','#606568','#52565d'])
    # A separate silver inlay winds around the leaves of the double door.
    with mat('Wisp'):
        c='#d0effc'
        def stroke(points,r=.023):
            tube([(x,y,.378) for x,y in points],r,c,5)
        for r in (2.294,2.407):loop(0,5.623,.383,r,.023,c,0,pi)
        for s in [-1,1]:
            for x in (2.294,2.407):
                stroke([(s*x,1.487),(s*x,5.625)],.026)
            for p in range(2):
                stroke([(s*1.762,1.523),(s*(1.329+p*.128),1.996),(s*(1.75+p*.099),3.063),
                        (s*(1.422+p*.068),4.172),(s*(1.75+.132*p),5.61),(s*1.706,5.957)])
            for i in range(8):
                y=2.047+i*.408;x=1.657-.161*cos(i*1.24)
                dx=-.711 if i%2 else .443
                a=(x,y)
                f=bez((s*x,y,.387),(s*(x+.25*dx),y-.071,.391),(s*(x+dx),y+.123,.401),(s*(x+dx),y+.432,.387),10)
                tube(f,.018,c,5)
                tube(bez(f[5],(s*(x+dx*.74),y+.382,.39),(s*(x+dx*.535),y+.326,.39),(s*(x+dx*.644),y+.484,.39),8),.011,c,5)
                u0,v0,w0=f[-1];ell(u0,v0,w0,.059,.111,.029,c,7,4)
            for j in range(4):
                stroke([(s*1.779,5.591),(s*(1.534-.191*j),5.875+.223*j),(s*(1.361-.133*j),6.274+.196*j)],.019)
        for i in range(7):
            a=.692+.294*i
            x=2.016*cos(a);y=5.352+2.01*sin(a)
            for q,r in [(.105,.017),(.014,.114)]:
                quad((x-q,y,.385),(x,y+r,.385),(x+q,y,.385),(x,y-r,.385),c)
        for j in range(4):
            t=pi*j/4;d=.875 if j%2==0 else .429
            a=d*cos(t);b=d*sin(t)
            stroke([(-a,5.232-b),(a,5.232+b)],.022)
        loop(0,5.232,.397,.342,.027,c)
        loop(0,5.232,.397,.516,.012,c)
    with mat('Bark'):
        winter_root(-4.306,1.046,2.194,10.967,-1)
        winter_root(4.602,1.022,2.444,11.757,1)
    with mat('Grass'):
        for _ in range(601):
            x=pick([-1,1])*u(3.12,9.78);z=u(1.98,3.7)
            tufts(x,Y(x,z),z,u(.18,.564),'#65673f')
    grove(Y,[],460,True)
    return (-2.41,3.58,18.62),(.08,3.84,.41),43,4,(1.021,-.274,-1.077),True

def rose_banks():
    # A thorny rose scrambling up both ends of the porch, staked by the gardener.
    with mat('Leaf'):
        for sign in (-1,1):
            for k in range(341):
                t=u(-.52,.71);a=u(0,tau)
                x=sign*(5.531+u(-.892,1.076))
                z=u(.31,2.211)
                h=2.69*min(1,max(.329,1.-.381*abs(x-sign*5.17)-.186*abs(z-1.24)))
                y=2.+u(.14,h)
                ell(x,y,z,u(.111,.442),u(.132,.475),u(.111,.469),pick(['#344f2e','#447331','#587f3e','#497e41','#718335']),6,4)
            for i in range(259):
                x=sign*u(1.126,5.1);z=u(.11,.49)
                y=4.58+u(-.112,.122)-.46*sin(x*2+.4)**12*u(0,1.81)
                ell(x,y,z,.162,.091,.149,pick(['#548135','#648e3a','#6e9e41','#5e8b35']),5,3)
        for x,y,z in [(-8.6,5.64,2.51),(-1.447,8.123,-4.72),(-8.96,6.17,1.71),(9.25,7.6,4.1)]:
            for j in range(92):
                t=u(0,tau);r=u(.56,2.82)
                ell(x+r*sin(t),y+u(-.19,.901),z+r*cos(t),u(.285,.612),u(.278,.662),u(.342,.649),pick(['#466936','#4d7431','#608044']),6,4)
    with mat('Grass'):
        for s in (-1,1):
            for j in range(51):
                x=s*u(4.16,6.61);z=u(1.91,2.46)
                y=u(2.38,3.992)-.341*abs(x-s*5.17)
                shade=pick(['#c36e64','#bc4133','#e2aaa1','#bf523d','#ce775d'])
                for l in range(11):
                    a=u(0,tau)
                    A=(x,y,z-.111)
                    X=x+.214*cos(a);Y=y+.193*sin(a)
                    Z=z+u(-.067,.103)
                    leaf=pick(['#254321','#35542b','#396131','#304a25'])
                    tip=(X,Y,Z)
                    p=(x+.115*cos(a)-.05*sin(a),y+.095*sin(a)+.047*cos(a),Z-.037)
                    q=(x+.115*cos(a)+.05*sin(a),y+.095*sin(a)-.047*cos(a),Z-.02)
                    tri(A,p,tip,leaf);tri(A,q,tip,tint(leaf,1.19))
                for m in range(R.randint(2,6)):
                    a=u(0,tau)
                    X=x+.134*cos(a);Y=y+.114*sin(a);Z=z+u(.006,.115)
                    w=u(.019,.054)
                    for k in range(5):
                        T=tau*k/5+a
                        tip=(X+w*cos(T),Y+w*sin(T),Z+.017)
                        a1=(X+.711*w*cos(T+.81),Y+.711*w*sin(T+.81),Z+.011)
                        a2=(X+.812*w*cos(T-.81),Y+.812*w*sin(T-.81),Z+.019)
                        tri((X,Y,Z),a1,tip,tint(shade,u(.817,1.17)))
                        tri((X,Y,Z),a2,tip,tint(shade,u(.624,1.24)))
                    tri((X-.012,Y,Z+.011),(X+.012,Y,Z+.012),(X,Y+.015,Z+.014),'#ddb469')
def cart():
    with mat('Wood'):
        for x in [-1.15,1.15]:
            for z in (-.561,.561):
                box(x,.988,z,.118,.83,.117,'#715033')
        for h in [.743,.966,1.19]:
            for z in (-.63,.63):box(0,h,z,2.411,.181,.071,'#947052')
            for x in (-1.23,1.23):box(x,h,0,.062,.183,1.263,'#906143')
        box(0,.632,0,2.57,.106,1.25,'#6b4b35')
        beam((0,.62,-.865),(0,.62,.865),.084,'#5a412c',8)
        for s in [-1,1]:
            beam((.67,.6,s*.456),(3.24,.059,s*.46),.061,'#6a4526')
            z=s*.793
            for a,b in circle(10):beam((0,.626,z),(.552*a,.626+.552*b,z),.031,'#976846',5)
            loop(0,.626,z,.565,.052,'#8b6742')
            beam((0,.62,z-.129),(0,.62,z+.129),.111,'#61442e',9)
    with mat('Bronze'):
        for z in (-.795,.795):loop(0,.626,z,.606,.026,'#584e43')
    with mat('Cloth'):
        for i in range(6):
            ell((i%3-1)*.721,1.195,(i//3-.5)*.513,.406,.433,.312,pick(['#c7b18a','#af956a','#876945']),9)
def pub():
    with mat('Wood'):
        for s in (-1,1):
            box(s*.911,1.15,1.112,.186,2.366,.16,'#4e321f')
            beam((s*.923,1.91,1.112),(s*.49,2.38,1.112),.086,'#523926')
            beam((s*.923,1.834,1.112),(s*.924,2.36,.53),.087,'#523926')
            beam((0,2.98,1.31),(s*1.32,2.233,1.31),.088,'#62452f')
            box(0,2.349,1.139,2.49,.138,.135,'#654021')
            for x in [1.438,3.505]:
                box(s*x,.244,.69,.131,.503,.388,'#543822')
            box(s*2.467,.462,.684,2.33,.099,.479,'#79543a')
            box(s*2.467,.766,.481,2.33,.402,.072,'#704f38')
    with mat('Roof'):
        for s in (-1,1):quad((0,2.983,.124),(s*1.369,2.23,.124),(s*1.369,2.23,1.29),(0,2.983,1.29),'#495b5b')
