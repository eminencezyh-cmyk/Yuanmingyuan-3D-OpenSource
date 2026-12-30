"""养雀笼西面。铜版第六图作正投影形制依据，柱网、折进和檐下净空按穿堂接口推定。"""
from math import *
from mathutils import Vector
import random
import craft as C
from craft import Batch, res, circle, ellipse, curve
from carver import arc, cord, flower, scroll, leaf
WEST='01　西面 · 五楼门廊'
COL='西一　石础与大漆柱'
CANOPY='西二　梁架、雀替与天花'
TILES='西三　筒瓦、滴水与翼角'
RIDGE='西四　脊筒与宝瓶'
GATE='西五　石券与铜丝笼门'
SPRING='西六　翻尾水法'
YS=(-7.48,-6.26,-5.04,-3.82)
AXES=(2.55,7.62,10.04)
EAVES=(9.20,7.24,5.23)
BAYS=((0.,5.10),(5.085,5.07),(8.83,2.42))
def repeats(b,group,title,transforms,bevel=0):
    """Each tuple contains a translation, optional Z rotation, optional scale."""
    proto=None
    for i,t in enumerate(transforms):
        name=title+' '+format(i+1,'02d')
        if proto is None:proto=b.flush(name,group,*t,bevel=bevel,segments=2)
        else:C.copy(proto,group,name,*t)
    return proto

def columns():
    # Base stones have a separate projecting table, two opposed cymas and a recessed paizi.
    b=Batch()
    for key,profile in [
        ('foot',[(0,1.096),(.12,1.096),(.143,1.078),(.151,1.035),(.172,1.034),(.20,.975)]),
        ('edge',[(.2,.981),(.235,.976),(.26,.90),(.297,.872),(.324,.863),(.352,.91),(.381,.908)]),
        ('stone',[(.375,.84),(.949,.84),(.96,.881),(.99,.884),(1.013,.936),(1.065,.975),(1.114,.978)]),
        ('light',[(1.10,1.036),(1.13,1.076),(1.218,1.076),(1.234,1.052),(1.25,.97)]),
        ('stone',[(1.249,.93),(1.284,.94),(1.309,.879),(1.342,.789),(1.388,.789)])]:
        b.square_profile(0,0,[(z,w,w)for z,w in profile],key,.014,2)
    for j in range(4):
        k=len(b.v)
        for scale,y,d,key in [(1.,-.444,.035,'shadow'),(.943,-.452,.029,'light'),(.856,-.457,.016,'edge'),(.795,-.463,.016,'stone')]:
            outline=[(x*scale,.66+v*scale)for x,v in [(-.275,-.144),(-.218,-.144),(-.218,-.218),(.218,-.218),(.218,-.144),(.275,-.144),(.275,.144),(.218,.144),(.218,.218),(-.218,.218),(-.218,.144),(-.275,.144)]]
            b.front(outline,y,d,key)
        b.xy_transform(k,j*pi/2)
    b.turn(0,0,[(1.381,.373),(1.406,.373),(1.431,.338),(1.456,.344),(1.484,.32),(1.508,.279)],'light',48)
    b.ring(0,0,1.45,.329,.016,'edge',48,8)
    for j in range(24):
        a=tau*j/24
        p=len(b.v)
        b.bead(0,-.322,1.465,.038,'stone',ry=.022,rz=.029,n=10,m=5)
        b.xy_transform(p,a)
    loc=[]
    for ix,x in enumerate(AXES):
        q=(1.,.919,.839)[ix]
        pos=[(s*x,y)for s in (-1,1)for y in YS]
        loc.extend([((u,v,0),0,q)for u,v in pos])
        shaft=Batch()
        top=EAVES[ix]-.367;bot=1.49*q;H=top-bot
        shaft.turn(0,0,[(bot+H*z,r*q)for z,r in [(0,.267),(.014,.274),(.129,.271),(.39,.266),(.74,.25),(.967,.243),(1.,.245)]],'red',56)
        for z,w,r,key in [(bot,.061,.283,'bronze'),(bot+.047,.011,.285,'gilt'),(bot+.07,.014,.274,'walnut'),(top-.094,.062,.257,'ink'),(top-.094,.012,.264,'gilt')]:
            shaft.post(0,0,z,r*q,w,key,n=48)
        shaft.square_profile(0,0,[(top+z*q,w*q,w*q)for z,w in [(-.103,.51),(-.055,.536),(-.003,.609),(.044,.612),(.056,.649),(.102,.65)]],'ink',.015)
        repeats(shaft,COL,('明间通柱','次间檐柱','梢间廊柱')[ix],[((u,v,0),)for u,v in pos])
    repeats(b,COL,'须弥柱础 · 叠涩开光',loc,.003)

def bracket():
    # The lower silhouette is a chain of three cloud heads, with a lustrous rolled return.
    b=Batch()
    curve2=[(0,.08),(1.54,.08),(1.54,0)]
    curve2+=curve([(1.54,0),(1.45,-.17),(1.32,-.27),(1.17,-.257),
                   (1.11,-.393),(.977,-.445),(.837,-.411),
                   (.774,-.57),(.66,-.625),(.542,-.61),
                   (.44,-.78),(.288,-.754),(.246,-.795),
                   (.11,-.874),(.09,-.893),(0,-.93)],res(9,5))[1:]
    for key,scale,y,d in [('walnut',1.,-.133,.266),('gold',.972,-.151,.302),('blue',.931,-.164,.328),('jade',.874,-.171,.342)]:
        b.front([(scale*x,scale*z)for x,z in curve2],y,d,key)
    for side in (0,1):
        k=len(b.v)
        p=-.178
        for x,z,r,sgn,a,c in [(.376,-.481,.158,1,-.025,'aqua'),(.627,-.33,.155,-1,-.095,'honey'),(.975,-.195,.153,1,-.01,'aqua'),(1.204,-.09,.091,-1,-.169,'honey')]:
            scroll(b,x,p-.008,z,r,sgn,c,a,a+1.152,.177,.932)
        cord(b,[(.108,p,-.758),(.218,p,-.42),(.38,p,-.267),(.62,p,-.238),(.875,p,-.189),(1.141,p,-.024),(1.397,p,-.016)],.023,'gold',10,.013,9)
        for x,z,a in [(.55,-.26,2.96),(.56,-.27,2.39),(.52,-.25,1.86),(.509,-.259,1.28),(.70,-.197,.59),(.241,-.49,1.88)]:
            leaf(b,x,p-.011,z,.197,.044,a,'ivory',bend=.287,roll=.11)
        for x,z,r in [(.147,-.543,.035),(.836,-.336,.022),(.728,-.338,.023),(1.261,-.146,.015)]:
            b.bead(x,p-.036,z,r,'gold',n=14,m=7)
        if side:
            for i in range(k,len(b.v)):
                x,y,z=b.v[i];b.v[i]=(x,-y,z)
            # Mirror the relief without changing the normal of the back panel.
            for i in range(len(b.f)-1,-1,-1):
                if min(b.f[i])<k:break
                b.f[i]=tuple(reversed(b.f[i]))
    return b

def beams():
    tr=[]
    for ix,(x,w)in enumerate(BAYS):
        e=EAVES[ix];sc=(1.,.942,.795)[ix]
        span=w-.191
        q=Batch();height=.455*sc;top=e-.475;low=top-height
        q.box(0,0,(low+top)*.5,span,.354,height,'ink',.019)
        for h,d,a,key in [(0,.39,.054,'red'),(.051,.385,.016,'gold'),(.091,.38,.029,'jade'),(height-.086,.378,.019,'jade'),(height-.055,.385,.016,'gold'),(height-.019,.404,.045,'red')]:
            q.box(0,0,low+h,span,d,a,key,.006)
        q.box(0,0,top+.068,span+.278,.438,.156,'walnut',.009)
        q.box(0,0,top+.122,span+.295,.451,.032,'jade',.007)
        for az in (0,pi):
            k=len(q.v)
            a=span*.5-.185
            q.box(0,-.178,(low+top)*.5,2*a,.021,height-.229,'blue')
            for d in (-1,1):
                pts=[(d*u,-.194,(low+top)*.5+z*sc)for u,z in [(a-.01,-.095),(a*.65,-.095),(a*.62,-.058),(a*.44,-.058),(a*.40,-.092),(.178,-.092),(.12,-.038),(.10,0),(.12,.038),(.178,.092),(a*.40,.092),(a*.44,.058),(a*.62,.058),(a*.65,.095),(a-.01,.095)]]
                q.pipe(pts,.0065,'gilt',7)
                for j in range(2):
                    leaf(q,d*(.15+.29*j),-.194,(top+low)*.5,.301,.028,(pi if d<0 else 0)+(.073 if j else -.074),'aqua',bend=.408)
            flower(q,0,-.192,(top+low)*.5,.097*sc,'honey','gold',8)
            q.xy_transform(k,az)
        loc=[]
        for u in ((-x,x)if x else (0.,)):
            for y in YS:
                loc.append(((u,y,0),))
                for s in (-1,1):
                    v=u+s*(w*.5-.132)
                    tr.append(((v,y,low-.011),pi if s>0 else 0,(sc if ix!=2 else .666,sc,sc)))
        repeats(q,CANOPY,('明间彩梁','次间通额','梢间小额')[ix],loc,.003)
    repeats(bracket(),CANOPY,'三出云头雀替 · 双面雕',tr)
    # Tie every colonnade front to rear, even around the narrow open outer galleries.
    q=Batch()
    for ix,x in enumerate(AXES):
        h=EAVES[ix]
        for s in (-1,1):
            for z,w,a,c in [(-.59,.321,.25,'red'),(-.701,.336,.042,'ink'),(-.663,.341,.015,'honey'),(-.424,.348,.108,'jade'),(-.373,.365,.039,'ink')]:
                q.box(s*x,-5.65,h+z,w,3.75,a,c,.009)
    q.flush('穿插枋 · 六路',CANOPY,bevel=.003,segments=2)
    # A recessed coffered underside remains visible from the path.
    for ix,(x,w)in enumerate(BAYS):
        e=EAVES[ix];n=(6,6,3)[ix];step=w/n
        b=Batch();b.box(0,0,e-.247,w,4.14,.204,'walnut')
        for row in range(3):
            cy=(row-1)*1.22
            for col in range(n):
                cx=-.5*w+(col+.5)*step
                b.box(cx,cy,e-.351,step-.039,1.17,.031,'ink')
                b.box(cx,cy,e-.369,step-.114,1.085,.018,'blue')
                b.box(cx,cy,e-.381,step-.183,1.012,.011,'jade')
                b.box(cx,cy,e-.389,step-.225,.962,.013,'ink')
                for r,th,key in [(.146,.012,'gilt'),(.18,.023,'aqua')]:
                    b.ring(cx,cy,e-.395,r,th,key,24,6)
                for t in range(8):
                    a=t*pi/4;k=len(b.v)
                    b.bead(.076,0,e-.398,.064,'honey'if t%2 else 'aqua',ry=.023,rz=.012,n=10,m=5)
                    b.xy_transform(k,a,x=cx,y=cy)
                b.bead(cx,cy,e-.398,.032,'gold',rz=.027,n=12,m=6)
        repeats(b,CANOPY,('明间仰尘','次间仰尘','梢间仰尘')[ix],[((u,-5.65,0),)for u in ((-x,x)if x else (0.,))])


def portal():
    b=Batch('stone')
    r=1.45; spring=4.55
    crown=[(r*cos(i*pi/72),spring+r*sin(i*pi/72))for i in range(73)]
    b.front([(r,0)]+crown+[(-r,0),(-2.569,0),(-2.569,8.92),(2.569,8.92),(2.569,0)],-3.831,.331,'plaster')
    for sign in (-1,1):
        for j in range(10):
            b.box(sign*1.713,-3.86,.228+.455*j,.495,.13,.449,'stone' if j%2 else 'light')
        for z,w,h,d,key in [(0,.771,.19,.53,'foot'),(.19,.727,.089,.495,'edge'),(.279,.609,.292,.424,'stone'),(.57,.689,.066,.476,'light'),(.637,.63,.079,.411,'stone'),(4.396,.573,.092,.418,'edge'),(4.489,.631,.122,.491,'light')]:
            b.box(sign*(r+w*.5),-3.738,z+h*.5,w,d,h,key,.014,3)
    for j in range(21):
        a=(j+.013)*pi/21;c=(j+.987)*pi/21
        pts=lambda rad:[(rad*cos(a+(c-a)*u/6),spring+rad*sin(a+(c-a)*u/6))for u in range(7)]
        b.front(pts(r+.004)+pts(1.973)[::-1],-3.933,.145,'stone'if j%2==1 else 'light')
    b.flush('明间 · 二十一块券石与鼓墩',GATE,bevel=.004,segments=2)
    a=Batch()
    def strip(R,y,width,key):
        a.pipe([(-R,y,.62)]+arc(0,y,spring,R,R,pi,0,res(100,36))+[(R,y,.62)],width,key,16)
    for R,y,w,k in [(1.482,-3.94,.029,'edge'),(1.536,-3.944,.039,'light'),(1.6,-3.967,.025,'gilt'),(1.698,-3.94,.083,'stone'),(1.821,-3.961,.051,'light'),(1.892,-3.952,.022,'gilt'),(1.968,-3.924,.061,'edge')]:
        strip(R,y,w,k)
    for s in (-1,1):
        for j in range(4):
            z=.87+1.0275*j
            for dx in (-2,-1,0,1,2):
                x=s*(1.747+.101*dx)
                leaf(a,x,-4.014,z-.175,.359,.075,pi*.5,'ivory',.23,roll=.14,lobes=2,ridge=True)
            a.box(s*1.747,-3.988,z,.509,.098,.116,'stone',.024)
            a.box(s*1.747,-4.031,z,.521,.043,.047,'light',.019)
        for z in (.81,1.13,1.39,1.68,1.94,2.21,2.47,2.72,3.03,3.29,3.54,3.87,4.11,4.39):
            a.bead(s*1.895,-3.966,z,.033,'gold',n=10,m=5)
    for i in range(1,6):
        angle=i*pi/6
        for sign in (-1,1):
            for j in range(5):
                r=1.553+j*.092
                u=angle+sign*.091
                leaf(a,r*cos(u),-4.005,spring+r*sin(u),.315,.056,angle-sign*pi*.5,'ivory',bend=.25,lobes=2,ridge=True)
        a.pipe([(r*cos(angle),-4.042,spring+r*sin(angle))for r in (1.516,1.825,1.976)],.056,'light',12)
    for s in (-1,1):
        cord(a,[(s*.037,-4.,6.57),(s*.159,-4.,6.916),(s*.365,-4.,6.807),(s*.576,-4.,6.65),
            (s*.824,-4.,6.493),(s*1.264,-4.,6.463),(s*1.52,-4.,5.977)],.058,'light',14,.031)
        for x,z,r in [(.382,6.67,.21),(.855,6.517,.186),(1.265,6.236,.166),(1.643,5.78,.111)]:
            scroll(a,s*x,-4.025,z,r,s,'ivory',-.24,1.16,.162)
            leaf(a,s*x,-4.001,z+.051,.278,.08,pi*.5-s*.77,'stone',s*.863,lobes=3,ridge=True)
    flower(a,0,-4.091,6.793,.289,'light','gold',9)
    a.flush('明间 · 花箍筒券和缠枝券顶',GATE)
    # The arch is a hollow opening. There is no western duplicate of the east gate.
    q=Batch()
    for z,w,h,k in [(6.945,5.085,.095,'stone'),(7.026,5.094,.086,'edge'),(7.841,5.12,.119,'light'),(7.923,5.132,.052,'gilt'),(8.012,5.188,.156,'red')]:
        q.box(0,-3.846,z,w,.225,h,k)
    q.flush('券上收边 · 素额',GATE,bevel=.007)

def aviary():
    b=Batch()
    for z,w,d,h,key in [(.048,5.06,.34,.109,'foot'),(.151,5.014,.265,.114,'stone'),(.228,5.076,.31,.061,'light'),(.281,5.05,.14,.057,'bronze'),(6.551,5.1,.19,.612,'ink'),(6.238,5.08,.237,.11,'red')]:
        b.box(0,0,z,w,d,h,key,.008)
    for s in (-1,1):
        b.box(s*2.413,0,3.292,.172,.19,6.06,'ink',.01)
        b.box(s*2.337,-.071,3.292,.039,.07,6.,'bronze',.009)
    for j,h in enumerate([1.15,2.074,2.97,3.856,4.769,5.819]):
        b.box(0,-.037,h,4.71,.054,.036,'bronze',.006)
    # A pair of inward-opening leaves, surmounted by a fanlight of lotus petals.
    R=1.382; H=4.185
    for s in (-1,1):
        b.box(s*R,-.103,(H+.26)/2,.071,.093,H-.26,'ink',.008)
        b.box(s*(R+.033),-.15,(H+.26)/2,.016,.028,H-.26,'gilt',.005)
        b.box(s*.028,-.10,(H+.26)/2,.047,.076,H-.26,'bronze',.008)
        for j in range(4):
            z=.82+.963*j
            b.post(s*(R-.014),-.165,z,.04,.202,'gilt',n=16)
            b.box(s*(R-.088),-.147,z+.102,.22,.038,.074,'bronze',.011)
            for i in range(2):
                b.bead(s*(R-.101-.058*i),-.167,z+.102,.018,'gold',ry=.012,n=10,m=6)
        b.bead(s*.13,-.182,2.202,.061,'gilt',ry=.041,n=14)
        b.pipe(ellipse(s*.13,-.211,2.138,.061,.083,23),.013,'bronze',7,True)
        for j in range(4):
            z=H-(1+j)*.935
            b.box(s*R/2,-.094,z,R-.018,.065,.035,'ink',.003)
    b.box(0,-.109,H,R*2+.089,.119,.084,'bronze',.012)
    for radius,t,key in [(.234,.043,'gilt'),(.867,.029,'gold'),(.93,.036,'bronze'),(1.327,.016,'gilt'),(R,.047,'ink')]:
        b.pipe(arc(0,-.107,H,radius,radius,0,pi,res(64,24)),t,key,10)
    for j in range(13):
        a=j*pi/12.;u=cos(a);v=sin(a)
        b.pipe([(.24*u,-.108,H+.24*v),(.879*u,-.108,H+.879*v)],.021,'bronze',8)
        if j==12:continue
        t=a+pi/24;u=cos(t);v=sin(t)
        tracery=[]
        for k in range(36):
            w=k*tau/36
            r=.552+.29*cos(w)
            half=.071*(1+.38*cos(w))*sin(w)
            tracery.append((r*u-half*v,-.122,H+r*v+half*u))
        b.pipe(tracery,.014,'gilt',6,True)
        b.bead(1.117*u,-.112,H+1.117*v,.062,'gold',ry=.034,n=12,m=6)
        for s in (-1,1):
            pts=[]
            for k in range(27):
                p=k/26;phi=p*1.15*tau+.82*pi
                off=s*(.092+.086*cos(phi)*(1-p)**1.09)
                r=1.109+.135*sin(phi)*(1-p)**1.1
                pts.append((r*u-v*off,-.095,H+r*v+u*off))
            pts=curve([(.949*u,-.091,H+.949*v),(1.221*u-s*v*.202,-.09,H+1.221*v+s*u*.202),(1.231*u,-.091,H+1.231*v),pts[0]],8)[:-1]+pts
            b.pipe(pts,.016,'bronze',7)
    loc=[((s*5.085,-3.804,0),)for s in (-1,1)]
    repeats(b,GATE,'雀室 · 铜包边双扇扇光门',loc,.002)
    m=Batch()
    # Three edges per cell. Clip the outer rows to their frame and retain the holes as actual air.
    def wire(x,z,u,v):
        a,b=0.,1.
        for p,q,L,U in [(x,u,-2.352,2.352),(z,v,.251,6.216)]:
            if abs(q-p)<1.e-7:
                if not L<=p<=U:return
            else:
                i=(L-p)/(q-p);j=(U-p)/(q-p);a=max(a,min(i,j));b=min(b,max(i,j))
        if b-a<.013:return
        m.pipe([(x+(u-x)*t,.012,z+(v-z)*t)for t in (a,b)],.0053,'bronze',6)
    r=.084;pitch=sqrt(3)*r
    for j in range(-1,50):
        for i in range(-17,18):
            x=pitch*(i+.5*(j%2));z=.293+1.5*r*j
            wire(x-pitch*.5,z+r*.5,x,z+r)
            wire(x,z+r,x+pitch*.5,z+r*.5)
            wire(x+pitch*.5,z+r*.5,x+pitch*.5,z-r*.5)
    repeats(m,GATE,'六角细铜网 · 眼宽一四五毫米',loc)


def lower_eave(b,hx,hy,lift):
    # Make each course a continuous skirt, with mitred, lifted corners.
    def perimeter(inner,h):
        q=[]
        for k in range(4):
            a,b=(hx-inner,hy-inner)if k%2==0 else (hy-inner,hx-inner)
            n=res(46,18)
            for j in range(n):
                t=(2*j/n-1)
                x,y=a*t,-b
                q.append(((x,-y,-x,y)[k],(y,x,-y,-x)[k],h+lift*t**6))
        return q
    for key,profile in [
        ('walnut',[(.454,-.357),(.37,-.324),(.172,-.109),(.146,-.053)]),
        ('red',[(.52,-.388),(.471,-.385),(.445,-.358),(.442,-.284),(.412,-.27)]),
        ('jade',[(.427,-.301),(.398,-.299),(.386,-.283),(.384,-.266),(.401,-.251)]),
        ('gilt',[(.393,-.271),(.38,-.266),(.378,-.248),(.383,-.246)]),
        ('ink',[(.159,-.135),(.101,-.128),(.066,-.11),(.063,-.053),(.039,-.037),(.036,.006)]),
        ('aqua',[(.105,-.103),(.064,-.099),(.058,-.089),(.059,-.078),(.071,-.074)])]:
        b.skin([perimeter(c,h)for c,h in profile],key,False)

def eave_tile(b,x,y,z,r,i):
    # Flower-faced end tile with a smaller, pointed drip on the flat pan.
    k=len(b.v)
    b.turn(0,0,[(r*u,r*v)for u,v in [(-.83,.933),(-.172,.94),(-.085,1.015),(.033,1.018),(.083,.932),(.067,.84),(.006,.792)]],'jade'if i%5 else 'blue',26)
    b.ring(0,0,r*.075,r*.862,.051*r,'aqua',21,7)
    for j in range(6):
        p=len(b.v)
        b.bead(.391*r,0,r*.081,.288*r,'aqua',ry=.123*r,rz=.121*r,n=10,m=5)
        b.xy_transform(p,j*pi/3+.165)
    b.bead(0,0,.14*r,.198*r,'honey',rz=.147*r,n=11,m=6)
    for j in range(k,len(b.v)):
        u,v,h=b.v[j];b.v[j]=(x+u,y-h,z+v)

def sector(edge,run,far,rise,lift,hip,abut=False):
    """A sector in local coordinates faces -Y. The adjacent course terminates at the hip."""
    b=Batch()
    def width(t):return edge-(edge-far)*t
    def top(x,t):
        u=abs(x)/max(.000001,width(t))
        return rise*(.61*t+.39*t*t)+lift*min(1,u)**6*(1-t)**6
    n=res(27,13);m=res(48,15)
    # The backed pan is continuous under the rolled joints.
    rows=[]
    for j in range(n+1):
        t=j/n*.999875
        w=width(t);yy=run*(t-1)
        topface=[(-w+2*w*u/m,yy,top(-w+2*w*u/m,t))for u in range(m+1)]
        rows.append(topface+[(x,y,z-.07)for x,y,z in reversed(topface)])
    b.skin(rows,'blue',True)
    count=round((2*edge-.099)/.219)
    pitch=(2*edge-.099)/count
    r=pitch*.381
    bands=max(3,round(run/.302))
    for i in range(count):
        x=(i+.5-count/2)*pitch
        high=min(1.,(edge-abs(x))/(edge-far))
        if high<.008:continue
        def cross(t,rad):
            h=top(x,t)-.006
            y=t*run-run
            w=r*rad
            d=res(11,6)
            return [(x-w*cos(pi*j/d),y,h+w*.917*sin(j*pi/d))for j in range(d+1)]+[(x+w*.83,y,h-w*.262),(x-w*.83,y,h-w*.262)]
        for j in range(bands):
            a=(j-.016)/bands;c=min(high,(j+1.007)/bands)
            if c-a<.009:continue
            b.skin([cross(a+(c-a)*t,rad)for t,rad in [(0,1.027),(.018,1.071),(.042,1.086),(.069,1.054),(.103,1.012),(.42,1.),(.78,.982),(1.,.936)]],
                ('jade'if (i+j*2)%9==0 else 'blue'if (i+2*j)%6==0 else 'tile'),True)
            if j>0 and i<count-1 and abs(x+pitch*.5)<width(a)-pitch*.12:
                pts=[(x+dx*pitch,run*(a-1),top(x+dx*pitch,a)+.001)for dx in (.16,.34,.49,.63,.83)]
                b.pipe(pts,.006,'blue',6)
        z=top(x,0)+.008
        eave_tile(b,x,-run-.037,z,r*1.125,i)
        if i<count-1:
            cx=x+pitch*.5;zz=top(cx,0)-.021
            outline=[(cx+u*pitch,zz+h*pitch)for u,h in ((-.445,.148),(-.415,-.177),(-.153,-.296),(0,-.477),(.159,-.308),(.406,-.178),(.447,.153))]
            b.front(outline,-run-.024,.112,'jade')
            b.pipe([(cx+u*pitch,-run-.026,zz+h*pitch)for u,h in ((-.33,-.126),(-.137,-.234),(0,-.361),(.125,-.229),(.32,-.121))],.006,'aqua',6)
            b.bead(cx,-run-.027,zz-.018,.019,'honey',ry=.009,n=9,m=5)
        if abs(x)<edge-.365:
            # Round rafters overlap the fascia, so there is no detached strip below the soffit.
            zz=top(x,0)
            b.pipe([(x,-run+.116,zz-.159),(x,-run+min(run*.95,.72),zz-.039)],.056,'red',10)
            b.pipe([(x,-run+.114,zz-.158),(x,-run+.127,zz-.156)],.049,'aqua',11)
            b.bead(x,-run+.109,zz-.156,.028,'honey',ry=.012,n=9,m=6)
    if not hip:return b
    # The Chinese ridge rises slightly at its projecting nose and rolls around an S-curve.
    for d in (-1,1):
        nx=res(44,21)
        pts=[(d*width(t/nx),(t/nx-1)*run,top(width(t/nx),t/nx))for t in range(nx+1)]
        for off,r,k in [(.02,.135,'blue'),(.102,.099,'jade'),(.162,.055,'honey')]:
            b.pipe([(x,y,z+off)for x,y,z in pts],r,k,15)
        for s in (-1,1):
            b.pipe([(x+s*.092,y,z+.066)for x,y,z in pts],.026,'aqua',9)
        for j in range(1,8):
            x,y,z=pts[round(j*nx/8)]
            b.bead(x,y,z+.152,.063,'honey',ry=.061,rz=.076,n=12,m=6)
        if abut and d<0:continue
        x,y,z=pts[0]
        curl=curve([(x-.111*d,y+.083,z+.031),(x+.197*d,y-.156,z-.02),(x+.341*d,y-.198,z+.34),(x+.236*d,y-.119,z+.402),
                    (x+.17*d,y-.11,z+.43),(x+.101*d,y-.15,z+.305),(x+.181*d,y-.156,z+.286)],res(13,7))
        b.pipe(curl,[.11-.075*i/(len(curl)-1)for i in range(len(curl))],'jade',12)
        b.pipe([(u,v-.058,w+.05)for u,v,w in curl],.022,'honey',8)
        b.bead(*curl[-1],.043,'honey',n=16)
    return b

def bottle():
    b=Batch()
    b.square_profile(0,0,[(-.183,.562,.524),(-.081,.58,.535),(.026,.521,.479),(.107,.524,.475),(.144,.46,.447)],'blue',.014,3)
    b.square_profile(0,0,[(.06,.54,.519),(.087,.541,.52),(.098,.51,.498)],'honey',.009)
    # Lotus foot, separate belly with applied roundels and a pinched plume.
    profile=[(.116,.211),(.16,.229),(.202,.186),(.225,.173),(.251,.164),(.293,.169),(.343,.214),(.39,.265),(.436,.288),(.505,.307),(.559,.305),(.612,.281),(.67,.223),(.691,.187),(.711,.174),(.769,.16),(.823,.192),(.856,.194),(.899,.159),(.927,.122),(.978,.101),(1.134,.079),(1.211,.089),(1.298,.114),(1.334,.152),(1.356,.158),(1.392,.144),(1.421,.122),(1.44,.083)]
    profile=[(z*1.19,r*1.107)for z,r in profile]
    b.turn(0,0,profile,'jade',48)
    for z,r,w,key in [(.177,.211,.018,'gilt'),(.234,.171,.017,'honey'),(.344,.217,.015,'honey'),(.421,.291,.017,'blue'),(.649,.247,.015,'blue'),(.732,.172,.022,'gold'),(.841,.191,.025,'honey'),(.909,.144,.017,'gilt'),(1.305,.127,.018,'blue'),(1.351,.155,.023,'honey')]:
        b.ring(0,0,1.19*z,1.106*r,w,key,42,9)
    for j in range(14):
        k=len(b.v)
        b.bead(0,-.336,.629,.049,'blue',ry=.021,rz=.064,n=15,m=7)
        b.pipe(ellipse(0,-.345,.629,.047,.062,22),.009,'gold',7,True)
        b.bead(0,-.355,.629,.021,'honey',ry=.011,n=11,m=6)
        b.pipe([(0,-r,z)for z,r in profile[18:25]],.0085,'aqua',6)
        b.bead(0,-.284,.45,.033,'honey',ry=.017,rz=.048,n=10,m=5)
        b.xy_transform(k,j*tau/14)
    b.turn(0,0,[(1.682,.118),(1.72,.091),(1.762,.071),(1.81,.04)],'honey',29)
    b.bead(0,0,1.827,.062,'gold',rz=.067,n=24,m=12)
    return b

def crest(side=False):
    b=Batch()
    if not side:
        for s in (-1,1):
            cv=[(.012,.05),(.257,-.118),(.765,-.031),(.816,.207),(.855,.502),(.464,.325),(.622,.206)]
            dv=[(.105,.097),(.352,.269),(.004,.682),(.288,.774),(.564,.834),(.532,.484),(.356,.577)]
            for line in (cv,dv):
                q=curve([(s*x,0,z)for x,z in line],res(21,9))
                b.pipe(q,[.076+.018*sin(i*pi/(len(q)-1))for i in range(len(q))],'jade',15)
                for sign in (-1,1):
                    b.pipe([(x,sign*.082,z)for x,y,z in q],.016,'honey',9)
                b.bead(*q[-1],.071,'gold',n=19,m=10)
        b.turn(0,0,[(-.056,.163),(.085,.183),(.214,.132),(.345,.099),(.5,.137),(.635,.081),(.721,.138),(.804,.071)],'blue',26)
        for sign in (-1,1):
            k=len(b.v)
            flower(b,0,-.112,.334,.128,'honey','gold',7)
            for s in (-1,1):
                leaf(b,0,-.121,.516,.312,.056,pi*.5+s*.329,'honey',bend=s*.712,ridge=True)
            b.xy_transform(k,pi if sign>0 else 0)
    else:
        for s in (-1,1):
            for outline in [[(.07,.05),(.34,.112),(.153,.689),(.285,.717),(.41,.758),(.449,.606),(.335,.577)],
                            [(.12,.113),(.347,.013),(.714,.182),(.765,.298),(.832,.442),(.593,.467),(.623,.313)]]:
                q=curve([(s*x,0,z)for x,z in outline],res(14,8))
                b.pipe(q,.064,'jade',12)
                for t in (-1,1):
                    b.pipe([(x,t*.058,z)for x,y,z in q],.014,'honey',8)
                b.bead(*q[-1],.063,'gold',n=18,m=8)
        b.front([(-.304,-.042),(-.184,.56),(-.106,.699),(0,.568),(.106,.699),(.184,.56),(.304,-.042)],-.056,.112,'blue')
        for a in (0,pi):
            k=len(b.v)
            flower(b,0,-.078,.352,.115,'honey','gold',6)
            for s in (-1,1):
                leaf(b,s*.039,-.067,.419,.314,.064,pi*.5-s*.41,'aqua',bend=s*.267)
            b.xy_transform(k,a)
    return b

def roofs():
    fin=[];small=[]
    for ix,(x,hx,hy,far,rise,lift)in enumerate([(0,3.218,2.632,2.493,.793,.093),(5.37,2.658,2.494,2.205,.696,.076),(9.105,1.324,2.346,.955,.695,.063)]):
        offsets=(-x,x)if x else (0.,)
        cy=-5.65;e=EAVES[ix]
        title=('明间','次间','梢间')[ix]
        loc=[((u,cy,e),)for u in offsets]
        b=Batch();lower_eave(b,hx,hy,lift)
        repeats(b,TILES,title+' · 连檐与望板',loc)
        fore=sector(hx,hy,far,rise,lift,True,ix!=0)
        repeats(fore,TILES,title+' · 前后坡琉璃筒板瓦',[((u,cy,e),0,(-1 if u<0 else 1,s,1))for u in offsets for s in (-1,1)])
        flank=sector(hy,hx-far,0.,rise,lift,False)
        repeats(flank,TILES,title+' · 两山撒头',[((u*1.+s*far,cy,e),s*pi/2)for u in offsets for s in (-1,1)])
        b=Batch()
        for z,d,h,k in [(-.032,.362,.069,'ink'),(.01,.353,.081,'jade'),(.058,.335,.026,'honey'),(.11,.314,.101,'blue'),(.162,.347,.034,'aqua')]:
            b.box(0,0,rise+z,2*far+.132,d,h,k,.011)
        for z,c,t in [(.174,'jade',.053),(.204,'honey',.029)]:
            b.pipe([(-far-.081,0,rise+z),(far+.081,0,rise+z)],t,c,14)
        repeats(b,RIDGE,title+' · 正脊压筒',loc,.004)
        for u in offsets:
            for s in (-1,1):
                if u*s<0:continue
                fin.append(((u+s*far,cy,e+rise+.128),0,(1.,.852,.724)[ix]))
            if ix:
                small.append(((u,cy,e+rise+.216),0,(.926 if ix==1 else .766)))
            else:
                crest().flush('明间正脊 · 双卷云',RIDGE,(u,cy,e+rise+.204))
    repeats(crest(True),RIDGE,'梢次间 · 萱草花脊',small)
    repeats(bottle(),RIDGE,'檐脊宝瓶 · 六尊',fin)


def build():
    for name in (COL,CANOPY,TILES,RIDGE,GATE,SPRING):C.layer(name,WEST)
    columns();beams();roofs();portal();aviary();cascade()
    C.step('西面五楼 · 廊柱、彩梁、铜网与水法',posts=24,roof_bays=5)


def roll_wave(b,cx,cy,z,r,h,index):
    """Undercut, cupped shell with a thick scalloped rim. Each tier has a different lead."""
    phase=index*1.847; lobes=(7,5,6)[index];n=res(125,63)
    def point(u,rr,zz):
        a=u+.44*zz+.15*index
        w=sqrt(max(0.,zz))
        amp=.099*sin(lobes*u+phase)+.033*sin(3*u-.91)+.033*sin(2*lobes*u+phase*2+.8)
        r0=r*rr*(1+.113*w*sin(lobes*u+phase)+.056*w*cos(3*u+2.71))
        return (cx*zz+r0*cos(a),cy*zz+r0*sin(a),z+h*(zz+amp*zz**2+.092*cos(a-1.74*index)*zz**2))
    profile=[(.44,-.023),(.479,.097),(.492,.236),(.542,.31),(.545,.341),(.507,.383),(.581,.469),(.601,.535),(.627,.551),(.634,.615),(.737,.716),(.759,.771),(.787,.78),(.849,.89),(.945,.983),(1.003,1.),(1.018,.976),(.987,.957),(.925,.939),(.784,.857),(.685,.76),(.568,.634),(.389,.503),(.26,.431)]
    rows=[[point(i*tau/n,rr,a)for i in range(n)]for rr,a in profile]
    b.skin(rows,'stone',True)
    for j,k,t in [(3,'light',.018),(7,'edge',.018),(12,'light',.016),(15,'light',.042),(18,'edge',.015)]:
        b.pipe(rows[j],t,k,9,True)
    for j in range(lobes):
        a=(tau*j+pi/2-phase)/lobes
        pts=[]
        for q in range(36):
            t=q/35;theta=1.34*tau*t
            dx=.171*sin(theta)*(1.-t)**.8;dz=.166*(1.-cos(theta)*(1.-t)**.87)
            x,y,ht=point(a+dx/r,1.-.067*t,1.)
            pts.append((x,y,ht+dz*.812))
        b.pipe(pts,[.044*(1-.58*q/35)for q in range(36)],'light',10)
        b.bead(*pts[-1],.031,'ivory',n=13,m=7)
        for v in (-1,0,1):
            q=curve([point(a+.06*v-.234,.441,.023),point(a+.081*v-.091,.607,.473),
                     point(a+.07*v,.636,.604),point(a+.102*v,.96,.964)],res(25,12))
            b.pipe(q,[.022-.009*j/(len(q)-1)for j in range(len(q))],'light',8)

def tail(b):
    # The upturned tail curls around the spout, as in the small central detail of plate VI.
    axis=curve([(.061,0,1.96),(.248,0,2.29),(-.269,0,2.464),(-.127,0,2.728),
        (-.081,0,2.817),(.038,-.035,2.881),(.176,-.022,2.802)],res(23,11))
    radii=[.196-.112*(j/(len(axis)-1))**1.15+.029*sin(3.5*pi*j/(len(axis)-1))for j in range(len(axis))]
    b.pipe(axis,radii,'bronze',26)
    for j in range(8):
        x,y,z=axis[round((.145+j*.061)*(len(axis)-1))]
        for k in range(11):
            p=len(b.v)
            t=tau*(k+.5*(j%2))/11
            b.bead(0,-radii[round((.145+j*.061)*(len(axis)-1))]*.966,0,.053,'gilt' if (j+2*k)%5 else 'jade',ry=.019,rz=.072,n=14,m=7)
            b.xy_transform(p,t,x=x,y=y,z=z)
    # Multiple separate curved vanes, each with an inset central rib and a scalloped end.
    for d in (-1,1):
        for j in range(10):
            t=j/9;ang=.173+t*1.839
            p0=(-.057,d*.092,2.642);L=.434+.078*sin(pi*t)+.061*cos(6*t)
            p1=(p0[0]-.21+.392*t,d*.139,2.725)
            p2=(-.512+.836*t,d*(.062+.08*sin(pi*t)),2.989+.16*sin(pi*t))
            p3=(p0[0]-.42+.716*t,d*.032,p0[2]+.223+L*sin(ang)*.633)
            q=curve([p0,p1,p2,p3],res(20,9))
            width=[.014+.056*max(0.,sin(i*pi/(len(q)-1)))**.789 for i in range(len(q))]
            b.pipe(q,width,'jade'if j%3 else 'blue',13)
            b.pipe([(x,y+d*r,z)for (x,y,z),r in zip(q,width)],.009,'gilt'if j%2 else 'aqua',8)
    q=curve([(-.302,-.108,2.413),(-.038,-.155,2.397),(.002,-.151,2.681),(.246,-.168,2.68),
         (.392,-.161,2.674),(.347,-.19,2.863),(.216,-.155,2.799)],res(22,11))
    b.pipe(q,.057,'light',14)
    b.pipe([(x,y-.057,z)for x,y,z in q],.016,'gold',8)
    b.pipe([(.127,-.064,2.747),(.259,-.161,2.733)],.047,'gilt',21)
    b.bead(.263,-.163,2.735,.039,'iron',ry=.035,n=15,m=8)

def cascade():
    rng=random.Random(73921);b=Batch()
    b.turn(0,0,[(.003,1.076),(.03,1.091),(.079,1.091),(.091,1.076),(.107,1.035),(.11,.904)],'edge',72)
    b.turn(0,0,[(.106,.884),(.137,.885),(.191,.901),(.278,.927),(.306,.959),(.335,.975),(.391,.979),(.424,.953),(.46,.936),(.459,.909),(.424,.897),(.382,.88),(.27,.858),(.193,.751),(.164,.536)],'stone',84)
    for z,r,t,k in [(.121,.883,.022,'light'),(.154,.892,.012,'edge'),(.309,.944,.023,'edge'),(.359,.968,.021,'light'),(.423,.955,.019,'gilt'),(.446,.928,.021,'light')]:
        b.ring(0,0,z,r,t,k,72,10)
    for j in range(46):
        k=len(b.v)
        b.bead(0,-.911,.236,.05,'edge',ry=.023,rz=.072,n=13,m=7)
        b.pipe(ellipse(0,-.925,.236,.046,.059,18),.009,'light',7,True)
        b.xy_transform(k,j*tau/46)
    b.post(0,0,.374,.883,.027,'water',n=88)
    b.turn(0,0,[(.223,.51),(.457,.619),(.543,.61),(.627,.521),(.766,.472),(.856,.407)],'edge',62)
    for tier,(n,r,z,w,h)in enumerate([(26,.631,.382,.077,.233),(19,.508,.53,.086,.302)]):
        for j in range(n):
            k=len(b.v)
            leaf(b,0,-r,z,h*rng.uniform(.95,1.16),w,pi*.5+rng.uniform(-.07,.07),'light',bend=.12,roll=.198,lobes=2)
            b.xy_transform(k,tau*(j+.22*tier)/n)
    roll_wave(b,-.036,0,.58,.594,.454,0)
    roll_wave(b,.021,-.008,.824,.53,.839,1)
    roll_wave(b,-.078,0,1.354,.451,.776,2)
    tail(b)
    loc=[((-4.9,-5.90,0),0),((4.9,-5.90,0),0,(-1.,1.,1.))]
    repeats(b,SPRING,'翻尾水法 · 莲瓣石盘与三重浪花',loc)
    water=Batch('jet')
    jet_rings=[]
    def parabolic(start,target,launch,s):
        x,y,z=start;dx,dy=target
        return (x+(dx-x)*s,y+(dy-y)*s,z+launch*s-(z+launch-.397)*s*s)
    for j in range(7):
        nozzle=j==0
        az=tau*(j-1)/6-.549
        start=(.267,-.16,2.736)if nozzle else (.591*cos(az),.591*sin(az),.868)
        target=(.448,-.657)if nozzle else (.781*cos(az),.781*sin(az))
        h=1.137 if nozzle else .256
        n=res(65 if nozzle else 24,17)
        pts=[parabolic(start,target,h,i/n)for i in range(n+1)]
        jet_rings.append((len(water.v),n+1))
        water.pipe(pts,[(.021 if nozzle else .012)*(.98+.139*sin(i*.829)-.395*i/n)for i in range(n+1)],'jet',10)
        for i in range(39 if nozzle else 9):
            t=rng.uniform(.37,.995);dev=t*.037
            x,y,z=parabolic(start,target,h,t)
            r=rng.uniform(.0027,.009)
            water.bead(x+rng.uniform(-dev,dev),y+rng.uniform(-dev,dev),z,r,'jet',rz=r*rng.uniform(1.3,2.4),n=7,m=5)
        for radius in (.047,.091):
            water.ring(*target,.404,radius,.0036,'jet',26,6)
        for i in range(13):
            a=2.4*i;dist=rng.uniform(.018,.075)
            water.bead(target[0]+dist*cos(a),target[1]+dist*sin(a),.408+rng.uniform(.002,.057),rng.uniform(.003,.009),'jet',rz=rng.uniform(.004,.019),n=7,m=5)
    obj=repeats(water,SPRING,'翻尾水法 · 涌珠与落水',loc)
    # Phase-shifted relative keys animate a travelling disturbance without moving the outlets.
    import numpy as np
    obj.shape_key_add(name='流线原位',from_mix=False)
    v=np.array(water.v,dtype='f');z=v[:,2]
    envelope=np.clip((z-.4)*8.,0,1)*np.clip((2.72-z)*8.,0,1)
    # Distance along the jet, not height, keeps the six low outlets steady.
    for start,count in jet_rings:
        a=np.arange(count)
        u=np.minimum(1.,np.minimum(a,count-1-a)/4.)
        envelope[start:start+count*10]*=np.repeat(u*u*(3.-2.*u),10)
    for i,phase in enumerate([0.,pi*.5]):
        key=obj.shape_key_add(name=('水脉甲','水脉乙')[i],from_mix=False)
        arr=v.copy()
        arr[:,0]+=.0054*envelope*np.cos(phase+14*z)
        arr[:,1]+=.0051*envelope*np.sin(phase+14*z)
        arr[:,2]+=.0034*envelope*np.sin(phase+8*z)
        key.data.foreach_set('co',arr.reshape(-1))
        key.slider_min=-1;key.slider_max=1
        for f in range(0,37,3):
            key.value=cos(f*tau/36.+phase)
            key.keyframe_insert('value',frame=f+1)
    action=obj.data.shape_keys.animation_data.action
    for layer in action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for f in bag.fcurves:f.modifiers.new('CYCLES')
