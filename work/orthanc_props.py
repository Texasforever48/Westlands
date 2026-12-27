"""The astronomer's library and the old breach in the valley wall."""
from geo import *

_parts={}
rng=random.Random()
brass='#98784d'
light='#ffdd96'
bronze='#65503b'
dark='#201c1a'
oak='#392c25'
silver='#a9a28d'
iron='#2d2e2c'
leather=['#513b35','#4d332c','#333538','#39282c','#533e36','#414338','#695643','#5d4632','#382e31','#2f3734']
paper=['#9b8d72','#baac91','#bdae87','#9b8563','#a39b85']
U=rng.uniform
@contextlib.contextmanager
def mat(k):
    start=len(faces)
    yield
    f,c=_parts.setdefault(k,([],[]))
    f.extend(faces[start:]);c.extend(colors[start:])
    del faces[start:];del colors[start:]

def dial(x,y,z,r,width,col,aspect=1,angle=0,n=64):
    a,b=cos(angle),sin(angle)
    points=[(x+r*(a*u-b*v*aspect),y+r*(b*u+a*v*aspect),z) for u,v in circle(n)]
    tube(points+[points[0]],width,col,6)

def scroll(x,y,z,r=.067,L=.43):
    with mat('Cloth'):
        beam((x,y,z-L),(x,y,z),r,rng.choice(paper),11)
        beam((x,y,z-.23),(x,y,z-.20),r+.004,'#513a2e',9)
        beam((x,y,z),(x,y,z+.004),r*.71,'#6b563e',10)
        beam((x,y,z+.004),(x,y,z+.007),r*.47,'#30261e',9)

def closed(x,y,z,w,d,t,angle):
    """Vellum edges set slightly inside the boards of a bound folio."""
    c=rng.choice(leather)
    with mat('Cloth'),transform(x,y,z,angle):
        box(0,t*.5,-.008,w-.03,t*.82,d-.033,rng.choice(paper))
        box(0,t*.06,0,w,t*.12,d,c)
        box(0,t*.94,0,w,t*.12,d,c)
        box(0,t*.5,-d*.5+.008,w,t,.023,c)
        if t>.068:
            for j in range(3):
                h=U(.23,.74)*t
                box(.0,h,d/2-.023,w-.036,.0026,.004,'#75634a')
        if rng.random()<.36:
            a=w*U(-.38,.34)
            quad((a,t*.52,d*.5-.04),(a+.023,t*.52,d*.5-.04),
                 (a+.025,t*.45,d*.5+.079),(a+.002,t*.45,d*.5+.079),'#69392d')

def stack(x,y,z,count,width=.49):
    for _ in range(count):
        t=U(.052,.132);w=width*U(.797,1.09)
        closed(x+U(-.042,.042),y,z+U(-.03,.03),w,w*U(.66,.85),t,U(-20,17))
        y+=t
    return y

def codex(x,y,z,w,h,lean,base):
    # Each tipped volume has an arched leather spine surrounded by two
    # projecting boards. Thin raised bands are irregularly worn.
    def skin(t,u,d=0):
        return x+w*u+t*lean,y+h*t,z+sin(pi*u)*.019+d
    with mat('Cloth'):
        for u in (0,.25,.50,.75):
            col=base if u in (.25,.50) else tint(base,.84)
            quad(skin(0,u),skin(0,u+.25),skin(1,u+.25),skin(1,u),col)
        for u in (0,1):
            quad(skin(0,u),skin(1,u),skin(1,u,-.353),skin(0,u,-.353),base)
        quad(skin(1,0),skin(1,1),skin(1,1,-.353),skin(1,0,-.353),rng.choice(paper))
        color=tint(base,1.39)
        for t in (.087,.823):
            for u in (0,.5):
                quad(skin(t,u,.005),skin(t,u+.5,.005),
                     skin(t+.03,u+.5,.005),skin(t+.03,u,.005),color)
        if rng.random()<.57:
            col=rng.choice([brass,bronze,'#907458','#302622'])
            for t in rng.choice([(.647,.739),(.22,.692,.72),(.64,),(.592,.64,.755)]):
                quad(skin(t,.206,.004),skin(t,.83,.004),
                     skin(t+.019,.83,.004),skin(t+.019,.206,.004),col)
        if rng.random()<.132:
            quad(skin(.49,.139,.007),skin(.51,.84,.007),skin(.697,.84,.007),skin(.677,.139,.007),'#968269')

def library(rows=7):
    height=1+rows*.545
    with mat('Wood'):
        box(0,height*.5,.12,3.34,height,.17,dark)
        for h,d,w,y in [(.125,.86,3.55,.063),(.078,.803,3.412,.161),(.64,.66,3.28,.53),
                        (.15,.77,3.52,.90),(.146,.76,3.51,height+.014),
                        (.11,.798,3.536,height+.125),(.052,.846,3.59,height+.184)]:
            box(0,y,d/2+.01,w,h,d,oak)
        for side in (-1,1):
            x=side*1.61
            box(x,height*.5+.475,.38,.14,height-.923,.68,oak)
            cyl(x,.93,.705,.098,.074,height-.925,oak,10)
            for y in (1.,1.12,height-.155,height-.084):
                with mat('Gold'):cyl(x,y,.705,.103,.102,.047,bronze,8)
            for j in range(2):
                a=side*(j+.5)*.732
                box(a,.525,.707,.708,.47,.07,dark)
                box(a,.525,.752,.636,.376,.024,oak)
                box(a,.525,.77,.556,.308,.017,tint(oak,.85))
                with mat('Gold'):
                    ell(a,.56,.80,.032,.032,.049,bronze,7,4)
                    dial(a,.513,.849,.052,.008,brass,n=12)
        for i in range(rows):
            y=.995+i*.545
            box(0,y-.03,.47,3.09,.058,.58,oak)
            box(0,y-.039,.773,3.115,.026,.037,tint(oak,1.17))
            x=-1.51
            mode=rng.random()
            h0=U(.312,.435)
            while x<1.41:
                if x<.78 and rng.random()<(.229 if mode<.22 else .057):
                    if rng.random()<.33:
                        for row in range(rng.randrange(2,4)):
                            for j in range(4-row):
                                scroll(x+.09+j*.144+row*.072,y+.07+row*.122,U(.65,.794))
                    else:
                        stack(x+.295,y,.475,rng.randrange(2,4),.44)
                    x+=.612
                    continue
                if mode>.9 and x<1.0 and rng.random()<.1:
                    x+=U(.156,.422)
                w=U(.071,.174)
                if x+w>1.506:break
                h=min(.445,max(.252,h0+U(-.076,.073)))
                lean=U(-.084,-.028) if x>-.866 and rng.random()<.136 else 0
                x-=lean
                if x+w>1.506:break
                codex(x,y,U(.596,.751),w-.006,h,lean,rng.choice(leather))
                x+=w

def candle(x,y,z,h):
    scale=rng.uniform(.635,1.021)
    with transform(x,y,z,U(0,360),scale):
        with mat('Gold'):
            cyl(0,0,0,.069,.107,.044,bronze,11)
            cyl(0,.045,0,.108,.109,.009,brass,11)
        with mat('Cloth'):
            wax=tint('#cab588',U(.815,1.103))
            cyl(0,.048,0,.054,.05,h,wax,12)
            for u,v in circle(7):
                length=U(.093,.85)*h
                beam((u*.049,h+.048,v*.049),(u*.053,h+.048-length,v*.053),.009,wax,5,.004)
            cyl(0,.042+h,0,.007,.006,.044,'#29221c',6)
        with mat('Light'):
            tip=U(.129,.211)
            ell(0,.097+h,0,.023,.037,.024,light,7,4)
            beam((0,.109+h,0),(.017,tip+h,0),.023,light,6,.002)

def standard():
    with mat('Obsidian'):
        for y,r,q,h in [(0,.34,.34,.102),(.10,.27,.17,.175),(.27,.17,.09,.29),(.53,.084,.058,1.65),(2.18,.064,.14,.17)]:
            cyl(0,y,0,r,q,h,iron,8)
        arms=rng.choice([3,4,5])
        for i in range(arms):
            with transform(angle=i*360/arms):
                tube(bez((0,1.4,0),(.32,1.83,0),(.51,1.68,0),(.51,2.05,0),10),.035,iron)
                with mat('Gold'):
                    tube(bez((0,1.74,0),(.31,2.23,0),(.38,1.62,0),(.49,1.88,0),8),.016,brass)
                candle(.51,2.04,0,U(.156,.316))
        for y in (.23,.55,1.41,1.72,2.19):
            with mat('Gold'):cyl(0,y,0,.122,.118,.052,brass)
        candle(0,2.35,0,.32)

def hanging(width,length,base,phase=0,drawback=0):
    """A heavy wool hanging gathered into deeper folds along one selvedge."""
    count=int(width*13)
    def at(u,t):
        R=2*pi*u*round(width*1.97)
        gather=exp(-((t-.683)/.23)**2)*drawback
        wave=R+.49*cos(R*.459+t)+.19*t*t*sin(R*.384)+phase+.69*gather*u
        scallop=(.053*sin(R+.417)+.026*cos(R*2.174+phase)+.091*sin(R*.138-1.57))
        height=length+.163*sin(3.7*u+phase)+.184*scallop
        sag=.043*sin(u*3*pi)*(1-t)+.186*sin(u*pi)*sin(t*pi)+.21*t*cos(3*u+.64)
        return ((u-.5)*width+.086*t*t*sin(5*u+phase)-gather*u,
                -t*height+.053*t*t*cos(4*u+phase)-sag,
                .288+.124*cos(wave)+.025*cos(wave*2.1)+.085*t*t+.121*sin(pi*u)*t)
    with mat('Cloth'):
        for i in range(count):
            a,b=i/count,(i+1)/count
            c=tint(base,1.002-.099*cos(a*tau*round(width*1.97)+phase)+U(-.025,.015))
            ys=[0,.016,.024,.037,.074,.128,.206,.271,.368,.474,.557,.655,.724,.819,.891,.929,.938,.955,.959,.985,1]
            for j,(u,v) in enumerate(zip(ys,ys[1:])):
                k=c
                if i in (1,count-2) or j in (1,15,17):k='#645745'
                if j==19:k=tint(c,.775)
                quad(at(a,u),at(b,u),at(b,v),at(a,v),k)
        for i in range(int(width*21)):
            x,y,z=at(i/int(width*21),1)
            beam((x,y,z),(x+U(-.012,.012),y-U(.053,.118),z+.005),.009,'#675b45',4,.005)
    with mat('Gold'):
        beam((-width*.52,0,.293),(width*.52,0,.293),.038,bronze,9)
        for i in (-1,1):
            x=i*width*.513
            ell(x,0,.293,.074,.071,.074,brass,9,5)
            beam((x,0,.293),(x,.08,-.95),.031,bronze)
        for i in range(1,count,4):
            x,y,z=at(i/count,0)
            with transform(x,y,z,90):dial(0,0,0,.082,.012,bronze,n=12)
        if drawback:
            for a in (.682,.691,.694):
                tube([(x,y,z+.025) for x,y,z in (at(i/count,a) for i in range(count+1))],
                     .014,bronze,6)
            x,y,z=at(.71,.694)
            for u in (-1,1):
                q=bez((x,y,z),(x+.23*u,y-.165,z+.118),(x+u*.061,y-.381,z+.112),
                      (x+u*.062,y-.707-.092*u,z+.106),12)
                tube(q,.014,bronze,6)
                x1,y1,z1=q[-1]
                cyl(x1,y1-.18,z1,.051,.019,.193,bronze)
                ell(x1,y1,z1,.037,.052,.037,brass)


def vellum(w,d,cartography=False):
    # An unfolded survey with rolled edges, coastline, ridge hachures and
    # waterways. Other pages carry broken lines of two-column handwriting.
    base=rng.choice(paper)
    curl=U(.059,.104) if cartography else U(.009,.03)
    def point(u,v,extra=0):
        y=.008+curl*(u**11+.372*(1-u)**10)+.005*cos(13*u+v)+.004*sin(v*8)
        return (u-.5)*w,y+extra,(v-.5)*d
    def mark(u,v,U,V,color,weight):
        quad(point(u,v,.0022),point(U,V,.0022),point(U,V+weight,.0022),point(u,v+weight,.0022),color)
    with mat('Cloth'):
        for i in range(22):
            for j in range(7):
                a,b=i/22,(i+1)/22
                quad(point(a,j/7),point(b,j/7),point(b,(j+1)/7),point(a,(j+1)/7),base)
        if cartography:
            for j in (.052,.067,.93,.946):
                for i in range(18):mark(i*.05+.05,j,i*.05+.10,j,'#746149',.005)
            for i in range(5):
                v=U(.163,.757)
                prev=(.115,v)
                for j in range(40):
                    a=.114+.019*(j+1)
                    b=v+.052*sin(7*a+i*5)+.053*sin(18*a+i*1.4)+U(-.018,.018)
                    mark(*prev,a,b,'#4e5752' if i<2 else '#785335',.006)
                    if i>1 and j%3:
                        mark(a,b,a+.015,b-.038,'#5d5041',.003)
                        mark(a+.015,b-.038,a+.025,b,'#5d5041',.003)
                    prev=a,b
            for i in range(54):
                a,b=U(.085,.854),U(.131,.892)
                for j in range(rng.randrange(2,6)):
                    x=a+j*.008
                    mark(x,b,x+.006,b-U(.001,.011),'#594539',.006)
        else:
            for i in range(2):
                for j in range(17):
                    x=.089+i*.424;y=.118+j*.046
                    for k in range(rng.randrange(3,6)):
                        a=x+k*.07
                        mark(a,y,a+U(.036,.068),y+U(-.005,.005),'#604936',.008)
            for i in range(4):
                mark(.09+i*.127,.058,.198+i*.127,.059,'#743b2e',.011)

def carpet(width,length,ground,border):
    # A faded weave. Abraded stripes and skewed rows avoid a stamped tile.
    def p(u,v,y=0):
        a=.016*sin(v*46)+.015*sin(u*57)
        return ((u-.5)*width+.028*sin(8*v),.029+.003*cos(v*23+u*13)+y,
                (v-.5)*length+a)
    with mat('Cloth'):
        rows=[0,.012,.016,.019,.038,.045,.071,.08,.113,.204,.39,.527,.603,.784,.861,.92,.93,.951,.961,.98,.983,.988,1]
        for i,(a,b) in enumerate(zip(rows,rows[1:])):
            for j,(u,v) in enumerate(zip(rows,rows[1:])):
                index=min(i,j,len(rows)-2-i,len(rows)-2-j)
                c=(ground,border,ground,'#544435',border,tint(ground,1.254),border)[index] if index<7 else ground
                quad(p(a,u),p(b,u),p(b,v),p(a,v),tint(c,U(.959,1.038)))
        for side in (0,1):
            for i in range(92):
                x,y,z=p(i/92,side)
                Z=z+(2*side-1)*U(.034,.117)
                quad((x,y,z),(x+.012,y,z),(x+.026,.012,Z),(x+.018,.012,Z),tint(border,U(.65,1.06)))
        for side in (.059,.94):
            for i in range(35):
                t=.067+i*.025
                if rng.random()<.214:continue
                quad(p(side,t,.006),p(side+.007,t+.009,.006),p(side,t+.017,.006),p(side-.007,t+.009,.006),border)
        for i in range(4):
            for j in range(7):
                x=.19+i*.203;z=.158+j*.114
                for d in (-1,1):
                    for k in (-1,1):
                        quad(p(x,z,.009),p(x+.061*d,z,.009),p(x+.022*d,z+k*.011,.009),
                             p(x,z+k*.041,.009),tint(ground,U(1.084,1.24)))

def ladder(height):
    with mat('Wood'):
        for s in (-.316,.316):
            beam((s,0,2.15),(s,height,.829),.062,tint(oak,1.19),8)
            with mat('Gold'):
                beam((s,0,2.15),(s,.176,2.15-.176/height*1.32),.068,bronze,7)
        count=int(height/.314)
        for k in range(1,count):
            t=k/count
            box(0,t*height,2.15-1.32*t,.674,.048,.119,tint(oak,U(1.0,1.37)))
            if k%3==1:
                for s in (-.316,.316):
                    with mat('Gold'):ell(s,t*height,2.21-1.32*t,.016,.016,.008,brass,7,4)

def coffer(w,h,d):
    with mat('Wood'):
        box(0,h*.39,0,w,h*.78,d,oak)
        box(0,h*.876,0,w+.028,h*.18,d+.035,tint(oak,1.114))
        with mat('Cloth'):
            box(0,h*.982,0,w,.036,d,'#533732')
    with mat('Gold'):
        for s in (-1,1):
            x=s*w*.382
            box(x,h*.495,0,.074,h,d+.046,'#453e34')
            box(x,h+.007,0,.074,.019,d+.047,bronze)
            for y in [.16,.637,.89]:
                ell(x,h*y,d*.51+.021,.014,.015,.012,brass,7,3)
        box(0,h*.72,d*.51+.027,.119,.181,.039,bronze)
        dial(0,h*.66,d*.51+.054,.049,.009,brass,n=13)

def armillary():
    with mat('Gold'):
        for y,r,q,h in [(0,.34,.31,.07),(.07,.28,.14,.12),(.19,.13,.07,.39),(.58,.09,.21,.087)]:
            cyl(0,y,0,r,q,h,brass)
        for a in range(0,180,45):
            with transform(angle=a):
                dial(0,1.245,0,.614,.016,brass)
        for angle,r in [(.3,.82),(-.5,.70),(.76,.61)]:
            c,s=cos(angle),sin(angle)
            p=[(r*u*c,1.245+r*u*s,r*v) for u,v in circle(56)]
            tube(p+[p[0]],.026,brass)
            for index in range(1,56,7):
                beam(p[index],(p[index][0]*1.11,1.245+(p[index][1]-1.245)*1.11,p[index][2]*1.11),.016,brass)
        beam((-.33,.59,0),(.384,2.03,0),.029,bronze)
        ell(.37,2.006,0,.052,.052,.052,brass)
        for i in range(4):
            a,b=.24+i*.092,i*2.04
            x,z=a*cos(b),a*sin(b)
            beam((0,1.245,0),(x,1.245,z),.013,bronze)
            ell(x,1.245,z,.063,.063,.063,['#a44a34','#59706c',silver,brass][i])
        ell(0,1.245,0,.145,.145,.145,'#76503c',16,10)

def desk(lab):
    with mat('Wood'):
        box(0,1,0,3.86,.142,1.50,oak)
        box(0,.847,0,3.66,.18,1.24,dark)
        with mat('Gold'):box(0,.967,0,3.881,.009,1.52,bronze)
        for s in (-1,1):
            for k in (-1,1):
                x,z=s*1.658,k*.522
                cyl(x,0,z,.134,.077,.86,oak,8)
                for y in (.07,.59,.77):
                    with mat('Gold'):cyl(x,y,z,.146,.144,.07,bronze,8)
        for i in range(-2,3):
            x=i*.703
            box(x,.844,.649,.681,.134,.044,oak)
            with mat('Gold'):
                for side in (-1,1):ell(x+side*.205,.849,.686,.028,.024,.025,brass,7,4)
                tube(bez((x-.205,.848,.691),(x-.147,.793,.739),(x+.147,.793,.739),(x+.205,.848,.691),7),.011,brass,5)
        for x in (-1.646,1.646):
            box(x,.176,0,.112,.126,1.098,tint(oak,.89))
        box(0,.167,0,3.24,.137,.093,dark)
        box(0,1.067,0,3.921,.036,1.554,tint(oak,1.14))
    # A softened leather writing mat. The ribbon falls over the front edge.
    with mat('Cloth'):
        box(0,1.09,0,3.636,.012,1.35,'#4a332b' if lab else '#35332b')
        for z in (-.64,-.618,.62,.64):
            box(0,1.098,z,3.51,.003,.006,'#7c6549')
        for i in range(7):
            t=i/7
            x=.653+.053*cos(t*5);y=1.104-.47*t
            u=.653+.053*cos((t+1/7)*5)
            quad((x,y,.795),(x+.036,y,.795),(u+.036,y-.47/7,.795),(u,y-.47/7,.795),'#6c3533')
    if lab:
        stack(1.503,1.098,.225,6,.626)
        candle(1.299,1.099,-.41,.36)
        with transform(-1.213,1.112,.354,9):vellum(.613,.54)
        for i in range(3):scroll(-1.02+i*.142,1.156,-.124,.059,.45)
    else:
        with transform(.189,1.116,.038,-6):vellum(1.426,1.048,True)
        with transform(-.48,1.111,-.126,13):vellum(.639,.874)
        with transform(-1.286,1.108,.311,-14):vellum(.66,.488)
        stack(1.441,1.096,.129,3,.658)
        with transform(-1.111,1.099,-.297,scale=.499):armillary()
        with transform(1.397,1.098,-.282,-54):
            scroll(0,.044,.328,.046,.74)
            scroll(.13,.052,.345,.053,.61)
        candle(.845,1.099,-.499,.407)
        candle(1.753,1.099,-.45,.229)
        with mat('Gold'):
            for a in (-.129,.129):
                beam((.527,1.171,.29),(.514+a,1.149,.573),.011,brass,7,.005)
            ell(.527,1.171,.29,.026,.016,.026,bronze)
            cyl(-.21,1.123,.31,.048,.052,.017,'#71382e',16)
    with mat('Glass'):
        cyl(-1.681,1.071,-.238,.098,.084,.097,'#304245',8)
        cyl(-1.681,1.169,-.238,.055,.048,.051,brass,8)
    with mat('Cloth'):
        a=(-1.681,1.19,-.238)
        b=(-1.886,1.862,-.412)
        beam(a,b,.009,silver,5,.003)
        for i in range(21):
            t=.28+i*.033
            x,y,z=tuple(v+t*(w-v) for v,w in zip(a,b))
            for s in (-1,1):
                d=sin((t-.22)*pi/.762)*s*.053
                quad((x,y,z),(x+d-.036,y+.098,z-.02),(x+d-.04,y+.111,z-.02),(x-.004,y+.014,z-.002),tint(silver,rng.uniform(.79,1)))
    if lab:
        with mat('Gold'):
            for x in (-.85,.73):
                cyl(x,1.07,-.18,.139,.152,.107,bronze)
                cyl(x,1.17,-.18,.029,.025,1.34,bronze)
            beam((-.85,2.36,-.18),(.73,2.36,-.18),.022,brass)
            tube(bez((-.68,2.05,-.18),(-.38,2.48,-.18),(.56,1.88,.14),(.56,1.42,.24),23),.028,brass)
        with mat('Gold'):
            for i in range(10):
                x,z=(i%4)*.441-.623+U(-.064,.043),(i//4)*.398-.373+U(-.036,.034)
                r=rng.uniform(.073,.16)
                h=rng.uniform(.08,.34)
                col=rng.choice(['#31423d','#63482e','#3a4245','#543531'])
                cyl(x,1.07,z,r*.64,r*.73,r*.39,col)
                ell(x,1.07+r,z,r,r,r,col)
                cyl(x,1.07+1.55*r,z,r*.40,r*.31,h,col)
                cyl(x,1.07+1.55*r+h,z,r*.43,r*.41,.035,bronze)

def heavens():
    # A working brass rete, hung over the right reading bay rather than
    # superposed on the coloured glass of the central window.
    with mat('Wood'):
        # A freestanding long-case instrument. The top of the casing
        # follows the dial; wheel weights run behind the lower shutters.
        beam((0,0,-.281),(0,0,.123),3.506,dark,72)
        for i in range(11):
            box((i-5)*.591,-2.968,-.05,.583,6.019,.293,tint(oak,U(.69,.82)))
        for side in (-1,1):
            x=3.135*side
            box(x,-3.17,.002,.28,6.33,.533,oak)
            box(x,-5.851,.004,.402,.27,.681,dark)
            cyl(x,-5.65,.27,.092,.083,5.655,tint(oak,1.25),9)
            box(x,-.04,.082,.44,.192,.652,dark)
        for h,w,d,col in [(-3.49,6.596,.572,oak),(-3.618,6.414,.436,dark),
                          (-5.842,6.781,.545,dark),(-5.936,6.89,.622,oak)]:
            box(0,h,.012,w,.129,d,col)
        for x in (-2.401,-1.817,1.817,2.401):
            box(x,-4.711,.119,.542,1.99,.128,oak)
            box(x,-4.711,.189,.398,1.817,.046,dark)
        with mat('Gold'):
            for x,h in [(-1.21,-4.347),(-.673,-4.86),(.773,-4.16),(1.21,-4.71)]:
                beam((x,-3.59,.119),(x,h,.119),.013,bronze,5)
                cyl(x,h-.659,.131,.11,.11,.66,bronze)
                cyl(x,h-.693,.131,.124,.121,.082,brass)
            dial(0,0,.18,3.404,.039,bronze,n=80)
    with mat('Obsidian'):
        beam((0,0,.071),(0,0,.32),3.242,'#282924',80)
    with mat('Gold'):
        for r,w,c in [(3.212,.071,bronze),(3.101,.031,brass),(2.834,.027,brass),(2.545,.046,bronze)]:
            dial(0,0,.371,r,w,c,n=84)
        for i,(u,v) in enumerate(circle(120)):
            d=2.85 if i%5==0 else 2.99
            beam((d*u,d*v,.409),(3.082*u,3.082*v,.409),.021 if i%5==0 else .012,brass,5)
        for i in range(4):
            dial(-.231*i,-.15*i,.41,2.46-.362*i,.021,brass,1-.083*i,.389)
        dial(.334,.583,.422,1.737,.042,bronze,.68,-.24)
        for angle in (1.18,2.023):
            x,y=cos(angle)*2.794,sin(angle)*2.794
            beam((x,y,.471),(-x,-y,.471),.034,brass,7)
            ell(-x,-y,.48,.093,.093,.051,brass)
        ell(0,0,.472,.188,.188,.154,bronze,13,7)
        for _ in range(51):
            t,r=U(0,tau),U(.18,2.5)
            x,y=r*cos(t),r*sin(t);s=U(.012,.036)
            quad((x-s,y,.334),(x,y+s*1.44,.334),(x+s,y,.334),(x,y-s*1.44,.334),silver)

def chambers():
    with transform(-8.82,12,0,90):
        with transform(-6.598,0,.08,1.31,.987):library(8)
        with transform(-.883,.031,1.447,3.3):desk(False)
        with transform(-.47,0,2.191,-3):
            carpet(6.56,3.986,'#523233','#796143')
        with transform(4.374,0,.06,-1.17,1.107):library(8)
        with transform(7.623,0,.176,1.81,.639):library(6)
        with transform(4.763,0,.016,-4.1):ladder(4.987)
        with transform(-4.197,0,1.879,17.9,.878):standard()
        with transform(2.056,.026,1.587,-5.7,.728):standard()
        with transform(7.389,0,1.552,8):coffer(1.628,.732,.841)
        stack(7.725,.749,1.614,4,.61)
        # A low leather footstool, pushed under the edge of the desk.
        with transform(-1.583,.032,2.291,-13):
            with mat('Wood'):
                for u,v in circle(4):
                    beam((u*.278,0,v*.278),(u*.211,.481,v*.211),.035,oak,7,.054)
                cyl(0,.443,0,.282,.311,.063,oak,14)
            with mat('Cloth'):
                ell(0,.511,0,.318,.072,.318,'#3d3027',18,6)
                for u,v in circle(22):
                    ell(u*.311,.514,v*.311,.009,.009,.009,bronze,5,3)
        stack(6.145,0,1.398,6,.647)
        stack(5.874,0,1.972,3,.57)
        with transform(-.226,8.522,.039):hanging(3.221,6.274,'#514539',1.7,1.056)
        with transform(-3.52,0,1.229,-7.94):coffer(1.257,.869,1.073)
        stack(-3.417,.878,1.23,8,.692)
        for i in range(3):
            with transform(-5.547+i*.242,.127,1.21,rng.uniform(-12,14)):
                scroll(0,0,.732,.119,1.03)
        with mat('Wood'):
            for x in (-6.3,2.623):
                cyl(x,0,1.547,.383,.412,.602,'#433129',12)
                for y in (.058,.467,.588):
                    cyl(x,y,1.547,.421,.421,.023,bronze)
                for i in range(11):
                    a=2.4*i
                    h=.643+U(.156,.721)
                    u,v=cos(a)*.089*sqrt(i),sin(a)*.089*sqrt(i)
                    beam((x+u,.562,1.547+v),(x+u*1.52,h,1.547+v*1.52),.067,rng.choice(paper),10)
                    cyl(x+u*1.52,h,1.547+v*1.52,.049,.046,.003,dark,9)
    with transform(8.82,12,0,-90):
        with transform(-6.583,0,.096,0,1.08):library(10)
        with transform(-3.111,0,.081,-.87,.83):library(5)
        with transform(1.437,.029,1.495,-1.35):desk(True)
        with transform(6.582,0,0,1.53,.915):library(6)
        with transform(2.269,0,2.219,2.7):carpet(5.721,3.868,'#313c37','#6b6349')
        with transform(4.039,.02,1.493,14.4,1.024):standard()
        with transform(-5.14,0,1.655,-13.6,.734):standard()
        with transform(-1.086,0,1.232,6.62):coffer(1.21,.849,.744)
        stack(-1.01,.859,1.146,4,.658)
        candle(-1.303,.867,1.391,.431)
        stack(5.831,0,1.589,7,.678)
        stack(6.583,0,1.605,4,.547)
        stack(5.238,0,1.413,3,.594)
        for j in range(2):
            with transform(4.165+j*.512,.052,2.336,U(-18,21),.821):
                vellum(.476,.533)
    # Leave the only large rosette to the stonework above the window.
    # A dark backdrop separates the silhouette of the seeing stone.
    with transform(-.437,19.951,-10.173):hanging(6.993,7.52,'#28262b',1.894)
    with transform(-5.057,20.332,-10.18):hanging(2.17,7.895,'#43322f',.863,.949)
    with transform(5.414,16.65,-9.97,scale=.571):heavens()
    with transform(5.48,12,-9.838):coffer(3.549,1.205,.739)
    stack(6.707,13.256,-9.57,2,.451)
    with transform(-6.891,12,-9.599,scale=.817):standard()
    with transform(-4.387,12,-9.511,scale=.608):coffer(3.191,.817,.956)
    stack(-4.112,12.51,-9.518,3,.411)
    stack(-5.031,12.51,-9.519,2,.413)
    with transform(3.051,12,-9.622,scale=.631):standard()

# Cut stone modules are individually chamfered. The same front and rear
# bevels follow the changing angle of the voussoirs in the archivolt.
ashlar=['#625f5b','#696966','#68655e','#605f5b','#515458','#575755','#5c5c5a']

def masonry(points,z,depth,col,lip=.045):
    a,b,c,d=points
    dx=min(.24,lip/dist(a,b))
    dy=min(.24,lip/dist(b,c))
    inner=[]
    for i,(a,b) in enumerate(points):
        s,t=(dy,dx) if i%2==0 else (dx,dy)
        u,v=points[i-1];w,q=points[(i+1)%4]
        inner.append((a+s*(u-a)+t*(w-a),b+s*(v-b)+t*(q-b)))
    near=[(a,b,z-depth/2+lip) for a,b in points]
    far=[(a,b,z+depth/2-lip) for a,b in points]
    for i in range(4):quad(near[i],near[i-1],far[i-1],far[i],col)
    for ring,Z in ((near,z-depth/2),(far,z+depth/2)):
        top=[(a,b,Z) for a,b in inner]
        quad(*top,col)
        for i in range(4):quad(top[i],top[i-1],ring[i-1],ring[i],tint(col,1.04))

def block(x,y,w,h,d,col=None,lip=.047,z=0):
    masonry([(x-w*.5,y),(x+w*.5,y),(x+w*.5,y+h),(x-w*.5,y+h)],z,d,col or rng.choice(ashlar),lip)

spring=7.95
radius=5.91

def arc(r,t):
    return r*cos(t),spring+1.095*r*sin(t)

def gateway():
    # Keep the existing breach identical when more books or candles are added.
    # The original gate started 13,081 MT19937 words into this stream.
    rng.seed(1893)
    rng.getrandbits(13081*32)
    bronze,brass='#80603d','#bd975e'
    with mat('Stone'):
        for s in (-1,1):
            # The southern end crumbled away, leaving intact the base courses.
            for j in range(17 if s>0 else 12):
                left=8.334
                edge=20.982-j*.097 if s>0 else 20.93-max(0,j-2)*1.14
                edge=min(20.99,edge+rng.uniform(-.46,.46))
                if edge-left<.45:break
                n=max(1,round((edge-left)/1.57))
                for i in range(n):
                    nextx=edge if i==n-1 else left+(edge-left)/(n-i)+rng.uniform(-.33,.33)
                    d=rng.uniform(1.8,1.954)
                    block(s*(left+nextx)/2,j*.554,nextx-left-.014,.542,d)
                    left=nextx
            for j in range(15):
                y=j*spring/15
                if j%2==0:block(s*7.116,y,2.400,spring/15-.012,2.255)
                else:
                    for a in (6.51,7.711):block(s*a,y,1.185,spring/15-.012,2.27)
            # Inset trims connect to all three concentric arch rings.
            for j in range(10):
                a=j*spring/10
                block(s*5.961,a,.345,spring/10-.011,2.55,'#595852',.032)
                block(s*6.317,a,.25,spring/10-.011,2.47,'#484a4d',.029)
            for y,w,h,d in [(0,2.628,.49,2.946),(.49,2.512,.265,2.78),(.752,2.506,.135,2.64),(7.186,2.621,.393,2.89),(7.58,2.663,.168,2.953),(7.761,2.51,.187,2.72)]:
                block(s*7.102,y,w,h,d,'#484847')
            # Sturdy buttresses and broken parapets on the outer flanks.
            for i,x in enumerate([7.72,11.244,15.49,19.557]):
                height=([13.917,10.19,10.04,9.673] if s>0 else [12.73,5.691,3.58,1.55])[i]
                pieces=round(height/.744)
                for k in range(pieces):
                    w=1.31-.353*k/pieces
                    block(s*x,k*height/pieces,w,height/pieces-.013,2.852-.19*k/pieces)
                for y in ([.47,height-.483,height] if height>2 else [.33,height]):
                    block(s*x,y,1.444,.211,2.984,'#515250')
                if i==0:
                    for side in (-1,1):
                        for a in (-1,1):
                            beam((s*x+.255*a,1.02,side*1.392),(s*x+.255*a,height-.507,side*1.342),.071,'#393c3d',7)
                        with mat('Gold'):
                            for y in (1.46,6.83,8.33,height-1.07):
                                box(s*x,y,side*1.402,.713,.126,.099,bronze)
                    block(s*x,height+.22,1.17,.323,2.64)
                    block(s*x,height+.55,.922,.305,2.24)
                elif s>0:
                    block(s*x,height+.22,.97,.587,2.314)
            if s>0:
                block(s*14.039,9.428,10.933,.237,2.115)
                for i in range(5):
                    block(s*(9.59+2.21*i),9.685,1.38,rng.uniform(.44,.94),1.935)
            # Weathered stepped triangular haunches, varied across the opening.
            for j in range(9 if s>0 else 6):
                y=spring+.551*j
                x=7.39*sqrt(max(.01,1-((y-spring)/(1.095*7.39))**2))
                block(s*(8.344+x)*.5,y,8.33-x,.544,2.06)
        for r,R,d,n in [(5.799,6.13,2.55,35),(6.143,6.23,2.404,35),(6.235,6.462,2.472,35),(6.478,7.106,2.267,27),(7.117,7.415,2.433,27)]:
            for j in range(n):
                a=j*pi/n+.00089
                b=(j+1)*pi/n-.00089
                col='#545456' if r<6.46 or r>7.11 else rng.choice(ashlar)
                masonry([arc(r,a),arc(r,b),arc(R,b),arc(R,a)],0,d,col,min(.033,(R-r)/5))
        for s in (-1,1):
            with mat('Gold'):
                tube([(*arc(6.18,t*pi/88),1.222*s) for t in range(89)],.035,bronze,6)
                for k in (-1,1):beam((6.18*k,.71,1.222*s),(6.18*k,spring,1.222*s),.035,bronze,6)
                for j in range(27):
                    x,y=arc(6.788,(j+.5)*pi/27)
                    ell(x,y,1.14*s,.062,.062,.057,bronze,6,4)
            with mat('Obsidian'):
                pts=[(x,y,1.323*s) for x,y in [(0,14.11),(-.644,15.525),(0,16.822),(.644,15.525)]]
                quad(*pts,'#2e3238')
                for p,q in zip(pts,pts[1:]+pts[:1]):
                    beam(p,q,.073,bronze,5)
                    beam(p,(0,15.5,1.423*s),.036,brass)
                ell(0,15.512,1.41*s,.152,.321,.073,bronze)
        # Scattered rubble stays clear of both sides of the threshold.
        for i in range(46):
            x=rng.uniform(-20.487,-11.082)
            z=rng.choice([-1,1])*rng.uniform(1.078,1.226)
            with transform(x,0,z,rng.uniform(-24,24)):
                block(0,0,rng.uniform(.135,.559),rng.uniform(.109,.424),rng.uniform(.134,.329),lip=.026)

def build():
    rng.seed(1893)
    _parts.clear()
    chambers()
    with transform(0,1.94,100.5):gateway()
    for kind,(f,c) in _parts.items():
        with group(kind+'_OrthancProps'):
            faces.extend(f);colors.extend(c)
    _parts.clear()
