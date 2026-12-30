"""The east garden front, read against plate VII.

The model is laid out in front elevation as seen from the east. Coordinates in
the drafting routines are X to the viewer's right, -Y towards the observer.
Only the finished components are rotated into the site coordinates. Distances
are in metres. The plate fixes proportions. The depth of the bays and returns,
the leaf swing and the concealed plumbing are reconstructions.
"""
from math import sin,cos,sqrt,pi,tau,radians
import random
import craft as C
from craft import Batch,curve,ellipse,res
import carver as A

PARENT='02 东面 · 西洋门墙'
BODY='东面 01 · 弧墙与门券'
ORDER='东面 02 · 列柱及雕花柱头'
DOOR='东面 03 · 双扇透雕花门'
SKY='东面 04 · 波形栏杆与花冠'
WELL='东面 05 · 蚌壳龛与叠水塔'
R=1.45
H=4.55
NX=5.13
NR=.811
NS=5.96
D=4.84
YB=3.5
FZ=9.30

def wall(x):
    return D+2.045*min(1.,max(0.,(abs(x)-3.13)/4.25))**2
def rise(x):
    t=min(1.,max(0.,(abs(x)-3.13)/4.25))
    return .52*t*t*(3.-2.*t)
def wave(x):
    return .5*(1.+cos(pi*min(1.,abs(x)/2.58)))*1.025

def done(b,name,group,bevel=0.,pair=False):
    ob=b.flush(name,group,rot=pi,bevel=bevel,segments=2)
    if pair:C.copy(ob,group,name+' · 对景',rot=pi,sz=(-1.,1.,1.))
    return ob

def faceband(b,cx,z,a0,a1,section,key='stone',n=64):
    """Closed archivolt, with a section specified from intrados to extrados."""
    rows=[]
    for j in range(n+1):
        a=a0+(a1-a0)*j/n
        rows.append([(cx+r*cos(a),y,z+r*sin(a))for r,y in section])
    b.skin(rows,key,False,flip=C.xzarea(section)<0)

def sweep(b,x1,x2,section,key='stone',grade=rise,n=30,base=wall):
    """Cornice, voussoir or course given a list of projection / height pairs."""
    rows=[]
    for j in range(n+1):
        x=x1+(x2-x1)*j/n
        rows.append([(x,-base(x)-d,z+grade(x))for d,z in section])
    b.skin(rows,key,False,flip=C.xzarea(section)>0)

def course(b,x1,x2,d0,d1,z0,z1,key='stone',grade=rise,n=30):
    sweep(b,x1,x2,[(d0,z0),(d1,z0),(d1,z1),(d0,z1)],key,grade,n)
def zero(x):return 0.
def mould(b,p,y,r=.025,key='light',loop=False,n=9):
    b.pipe([(x,y,z)for x,z in p],r,key,n,loop)
def roll(b,p,y,r,key='light',m=11,n=10):
    b.pipe([(x,y,z)for x,z in curve(p,res(m,5))],r,key,n)
def clip(b,x,y,z,w,h,c,base='shadow',line='light',t=.025):
    c=min(.45*w,.45*h,c);a=w/2;d=h/2
    q=[(x+u,z+v)for u,v in [(-a,-d+c),(-a+c,-d),(a-c,-d),(a,-d+c),(a,d-c),(a-c,d),(-a+c,d),(-a,d-c)]]
    b.front(q,y,.038,base)
    mould(b,q,y-.009,t,line,True)
def bend(b,start=0,dy=D):
    for i in range(start,len(b.v)):
        x,y,z=b.v[i];b.v[i]=(x,y+dy-wall(x),z)
def pathcurl(b,x,y,z,r,sign=1,key='light',lo=.0,turn=1.30,tube=.126,aspect=1.,n=46):
    pts=[];rs=[]
    for j in range(res(n,20)+1):
        t=j/res(n,20);a=tau*(lo+t*turn);rr=r*(.083+.92*(1.-t)**1.26)
        pts.append((x+sign*rr*cos(a),y-r*.065*sin(pi*t),z+rr*aspect*sin(a)))
        rs.append(r*tube*(1.-.58*t))
    b.pipe(pts,rs,key,9)
    b.bead(*pts[-1],rs[-1]*1.39,key,n=11,m=6)

def bay_strips(b,x0,x1,floor,ceiling,n=16,key='plaster'):
    """Extrude from the flat rear wall to the canted face, cutting real openings."""
    rows=[]
    for j in range(n+1):
        x=x0+(x1-x0)*j/n
        lo=floor(x);hi=ceiling(x)
        rows.append([(x,-wall(x),lo),(x,-YB,lo),(x,-YB,hi),(x,-wall(x),hi)])
    b.skin(rows,key,False)

def masonry():
    b=Batch()
    for x0,x1 in [(R,NX-NR),(NX+NR,7.38),(7.38,10.205)]:
        bay_strips(b,x0,x1,zero,lambda x:8.92+rise(x),32 if x0<7.38 else 1)
    # Outer shoulders and jambs, with a through opening at the centre.
    for x,r,h,material in [(0.,R,H,'stone'),(NX,NR,NS,'plaster')]:
        rows=[]
        for i in range(49):
            a=(1.-i/48)*pi*(.5 if x==0 else 1.)
            u=x+r*cos(a);z=h+r*sin(a)
            rows.append([(u,-wall(u),z),(u,-YB,z),(u,-YB,8.92+rise(u)),(u,-wall(u),8.92+rise(u))])
        b.skin(rows,material,False)
    # The niche is a recessed hemi-cylinder, capped by a half dome. Its lining
    # closes against a separate backing wythe on the corridor side.
    b.block(NX,-(YB+.277),0,2*NR,.554,NS+NR,'plaster')
    rows=[]
    for z,s in [(0.,1.),(NS,1.)]+[(NS+NR*sin(j*pi/36.),cos(j*pi/36.))for j in range(1,18)]+[(NS+NR,.001)]:
        row=[]
        for i in range(41):
            a=pi*i/40;u=NX+NR*s*cos(a)
            row.append((u,-wall(u)+.817*s*sin(a),z))
        rows.append(row)
    b.skin(rows,'shadow',True,False,False,False,True)
    # Darker granite foot courses stop at jamb returns.
    for x0,x1 in [(R,4.319),(5.941,10.238)]:
        sweep(b,x0,x1,[(-.05,.0),(.142,.0),(.142,.137),(.115,.158),(.094,.176),(.094,.98),(.125,1.01),(.161,1.08),(.164,1.12),(-.05,1.12)],'foot',zero)
        course(b,x0,x1,.014,.138,1.12,1.18,'edge',zero)
        course(b,x0,x1,.033,.101,1.18,1.21,'light',zero)
    # Stonework inside the arch and its rear archivolt. Alternating joints are
    # individual wedges, continuing all the way through the tunnel.
    for j in range(25):
        a=j*pi/50+.00063;d=(j+1)*pi/50-.00063
        faceband(b,0,H,a,d,[(R-.004,-D-.076),(R+.285,-D-.076),(R+.285,-YB+.039),(R-.004,-YB+.039)],'stone'if j%4 else'edge',3)
    for j in range(10):
        z=j*H/10
        b.block(R+.138,-(D+YB)/2,z+.002,.284,D-YB+.096,H/10-.004,'stone'if j%3 else'edge')
    # Seal the side walls at the outside returns. Continuous coping under the
    # roof terrace is deliberately broad enough to overlap the western roof.
    b.block(10.201,-(YB+wall(10))/2,0,.095,wall(10)-YB,9.43,'stone')
    for z,w,h,key in [(0,.21,.171,'foot'),(.171,.13,.80,'foot'),(.971,.21,.10,'edge'),(1.071,.23,.10,'stone'),(8.22,.135,.13,'light'),(9.32,.2,.18,'stone'),(9.50,.305,.187,'light'),(9.687,.34,.133,'edge')]:
        b.block(10.18,-(YB+wall(10))/2,z,w,wall(10)-YB+.095,h,key)
    done(b,'曲壁 · 穿堂石券及复穹宝龛',BODY,.006,True)
    b=Batch()
    # Projecting compound cornices, ogee and drip. The masonry core is capped
    # separately so the top remains solid when seen from above.
    rows=[]
    for i in range(99):
        x=10.261*i/98;z=FZ+rise(x)+wave(x)*.92
        rows.append([(x,-wall(x)-.099,8.75+rise(x)),(x,-3.455,8.75+rise(x)),(x,-3.455,z-.065),(x,-wall(x)-.099,z-.065)])
    b.skin(rows,'stone',False)
    crown=lambda x:rise(x)+wave(x)*.92
    for sec,key in [
      ([(-.048,7.64),(.102,7.64),(.115,7.69),(.21,7.728),(.211,7.79),(-.048,7.79)],'stone'),
      ([(-.04,7.79),(.204,7.79),(.218,7.83),(.271,7.866),(.271,7.932),(-.04,7.932)],'light'),
      ([(-.014,7.932),(.142,7.932),(.142,8.546),(-.014,8.546)],'stone'),
      ([(-.01,8.546),(.197,8.546),(.205,8.595),(.267,8.65),(.272,8.699),(-.01,8.699)],'edge')]:
        sweep(b,2.67,10.25,sec,key,rise,64)
    for sec,key in [
      ([(-.035,8.68),(.192,8.68),(.21,8.727),(.24,8.74),(.25,8.792),(-.035,8.792)],'light'),
      ([(-.04,8.792),(.28,8.792),(.31,8.837),(.31,8.87),(.25,8.88),(.25,8.935),(-.04,8.935)],'edge'),
      ([(-.044,8.935),(.28,8.935),(.341,9.01),(.351,9.073),(.409,9.118),(.417,9.17),(-.044,9.17)],'stone'),
      ([(-.226,9.17),(.476,9.17),(.476,9.234),(.43,9.256),(.43,9.30),(-.226,9.30)],'light')]:
        sweep(b,0,10.318,sec,key,crown,110)
    for i in range(52):
        u=.096+i*.199
        b.box(u,-wall(u)-.287,8.83+crown(u),.112,.145,.14,'stone',.007,1)
    # Side-return frieze and coffers.
    for j in range(3):
        k=len(b.v)
        clip(b,0,-.02,4.46,.82,5.91,.166,'plaster','edge',.032)
        clip(b,0,-.04,8.74,.82,.49,.092,'shadow','stone',.029)
        b.xy_transform(k,pi/2,x=10.244,y=-4.1-j*1.087)
    done(b,'挑檐 · 双层返线、叠涩和檐齿',BODY,.005,True)

def build():
    C.layer(PARENT)
    for g in (BODY,ORDER,DOOR,SKY,WELL):C.layer(g,PARENT)
    masonry()
    orders()
    portal()
    ironwork()
    parapet()
    niches()
    fountain()
    C.step('East plate VII',objects=sum(len(C.layer(g).objects)for g in (BODY,ORDER,DOOR,SKY,WELL)))

def pedestal(b,x,y,w,d,z=0.):
    b.square_profile(x,y,[(z+t,w*a,d*a)for t,a in [(0.,1.09),(.096,1.09),(.114,1.059),(.142,1.001),(.188,1.),(1.102,1.),(1.142,1.036),(1.196,1.091),(1.264,1.091)]],'stone',.021,2)
    b.box(x,y,z+.098,w*1.12,d*1.12,.072,'edge',.015)
    b.box(x,y,z+1.21,w*1.123,d*1.123,.061,'light',.016)
    b.box(x,y,z+1.273,w*1.01,d*1.01,.076,'edge',.01)

def blockcap(b,x,y,z,w,d):
    prof=[(-.65,.88),(-.58,.95),(-.55,1.036),(-.47,1.036),(-.434,.99),(-.34,1.01),(-.22,1.16),(-.15,1.18),(-.13,1.22),(-.093,1.22),(-.073,1.325),(.022,1.325)]
    b.square_profile(x,y,[(z+t,w*a,d*a)for t,a in prof],'stone',.026,2)
    b.box(x,y,z-.083,w*1.33,d*1.33,.057,'light',.02)
    b.box(x,y,z-.407,w*1.06,d*1.06,.041,'light',.018)

def volute_order(b,x,y,z,w=.96,d=.8):
    # A raised pendant and turned volutes below a chamfered abacus.
    y-=d*.5
    for s in [-1,1]:
        pathcurl(b,x+s*w*.409,y-.018,z-.27,w*.172,s,'light',.43,-1.39,.186,.91)
        roll(b,[(x,z-.29),(x+s*w*.14,z-.345),(x+s*.28*w,z-.18),(x+s*.39*w,z-.156)],y-.07,.032,'ivory')
        A.leaf(b,x+s*.027,y-.014,z-.425,w*.29,w*.052,pi/2-s*.902,'light',bend=.31*s,lobes=3,ridge=True)
    for i in range(5):
        b.bead(x+(i-2)*w*.153,y-.046,z-.311,.041*w,'gilt'if i==2 else'edge',n=11,m=6)
    A.flower(b,x,y-.096,z-.22,.123*w,'light','gilt',7)
    A.leaf(b,x,y-.022,z-.074,.278*w,w*.071,pi/2,'ivory',lobes=3,ridge=True)

def upright(b,r):
    """A single bell capital on a smooth, slightly swelling lower shaft."""
    b.turn(0,0,[(h,r*f)for h,f in [
     (1.29,1.44),(1.341,1.44),(1.38,1.17),(1.42,1.247),(1.48,1.22),(1.56,1.072),
     (1.63,1.068),(1.656,1.017),(1.98,1.012),(2.77,1.019),(4.08,.997),(5.70,.949),
     (6.77,.915),(6.837,.92),(6.862,1.023),(6.933,1.023),(7.016,1.062),
     (7.072,1.08),(7.263,1.144),(7.36,1.256),(7.49,1.38),(7.51,1.4),(7.59,1.49)]],'stone',56)
    for z,q,t,key in [(1.34,1.274,.129,'edge'),(1.44,1.185,.087,'light'),(1.563,1.036,.054,'edge'),(1.612,1.04,.049,'light'),
                       (6.86,.992,.055,'light'),(6.898,1.028,.047,'edge'),(7.027,1.054,.042,'light'),(7.062,1.073,.05,'light'),(7.459,1.339,.058,'light'),(7.556,1.386,.082,'light')]:
        b.ring(0.,0.,z,q*r,t*r,key,44,8)
    for i in range(16):
        start=len(b.v)
        b.bead(0,-r*1.038,6.977,r*.128,'light'if i%2 else'edge',ry=.040,rz=.048,n=13,m=7)
        A.leaf(b,0,-r*1.046,7.052,.362,.055,pi/2,'ivory',bend=.19,roll=1.63,lobes=3,ridge=True)
        b.xy_transform(start,i*tau/16)
    for i in range(4):
        start=len(b.v)
        # Twin C-scrolls interlock above the folded petals.
        for s in (-1,1):
            pathcurl(b,s*.24,-.333,7.461,.129,s,'ivory',.32,-1.44,.18,.78,38)
            roll(b,[(0.,7.405),(.09*s,7.374),(.134*s,7.553),(.202*s,7.549)],-.364,.029,'light')
            A.leaf(b,.013*s,-.307,7.173,.281,.047,pi/2-s*.48,'stone',bend=.37*s,lobes=4,ridge=True)
        A.flower(b,0.,-.413,7.481,.096,'ivory','gilt',7)
        b.xy_transform(start,i*pi/2)
    b.square_profile(0.,0.,[(7.59,.82,.82),(7.642,.89,.89),(7.68,.96,.96),(7.751,.96,.96)],'light',.078,3)

def truss(b,x,y,z,w):
    for s in (-1,1):
        pathcurl(b,x+.083*s*w,y-.007,z+.234,w*.114,s,'light',.06,-1.19,.17,1.15,32)
        roll(b,[(x+s*w*.069,z+.27),(x+s*w*.196,z+.13),(x-s*w*.064,z-.08),(x+s*w*.092,z-.175)],y-.039,.029,'light')
        pathcurl(b,x+s*w*.089,y-.032,z-.162,w*.08,s,'ivory',.28,-1.31,.21,1.03,28)
        A.leaf(b,x+.024*s,y,z+.151,.273,w*.043,-pi/2+.39*s,'ivory',bend=.52*s,roll=.52,lobes=3)
    A.leaf(b,x,y-.024,z-.152,.46,.069,pi/2,'light',lobes=4,ridge=True)

def orders():
    # Three orders on each wing, one set on the tangent at the inner return.
    col=Batch();upright(col,.304)
    ob=None
    for s in [-1,1]:
        for i,(x,adv,ang)in enumerate([(6.91,.211,-.624),(7.837,.353,0.),(9.541,.353,0.)]):
            y=wall(x)+adv
            n='翼柱 %s%d · 莲瓣涡卷柱头'%('左'if s<0 else'右',i+1)
            if ob is None:ob=col.flush(n,ORDER,(-x*s,y,0.),pi+ang*s)
            else:C.copy(ob,ORDER,n,(-x*s,y,0.),pi+ang*s)
    b=Batch()
    for i,(x,adv,ang,w,d)in enumerate([(6.91,.211,-.624,.86,.853),(7.837,.353,0.,1.05,.978),(9.541,.353,0.,1.05,.978)]):
        k=len(b.v);top=FZ+rise(x);shift=rise(x)
        pedestal(b,0,0,w,d)
        b.box(0,.277,4.491,.731,.44,6.356,'stone',.018)
        b.square_profile(0,0,[(7.734,.924,.953),(7.815,.93,.955),(7.836,1.021,1.009),(7.91,1.021,1.009),(7.969,1.125,1.124),(8.054,1.125,1.124)],'stone',.024)
        b.box(0,0,8.039,1.163,1.161,.074,'light',.025)
        b.block(0,0,8.065,.866,.883,top-8.55,'stone')
        b.box(0.,0.,8.232,.93,.954,.105,'edge',.019)
        b.box(0.,0.,8.302,.993,1.017,.048,'light',.019)
        clip(b,0.,-.459,(top-8.86)*.5+8.312,.662,top-8.975,.084,'plaster','light',.024)
        truss(b,0.,-.501,(top-8.86)*.5+8.32,.91)
        blockcap(b,0,0,top,.932,.926)
        b.xy_transform(k,ang,x=x,y=-wall(x)-adv)
    # Canted central pilaster with an inset panel and a broad scrolling capital.
    x=3.153;y=-D-.201
    pedestal(b,x,y,.976,.673)
    b.square_profile(x,y,[(1.28,.904,.539),(1.352,.885,.552),(1.418,.782,.478),(1.522,.745,.458),(6.542,.711,.447),(6.603,.825,.502),(6.701,.825,.502)],'stone',.023)
    b.box(x,y,6.695,.929,.56,.078,'light',.024)
    b.box(x,y,6.791,.88,.557,.131,'edge',.017)
    b.box(x,y,6.88,.954,.567,.071,'light',.016)
    b.square_profile(x,y,[(6.888,.79,.549),(7.054,.825,.565),(7.221,.965,.661),(7.39,1.008,.678),(7.478,1.008,.71)],'stone',.018)
    volute_order(b,x,y,7.506,1.026,.726)
    for j in range(7):
        b.bead(x+(j-3)*.119,y-.281,6.795,.045,'light',ry=.026,rz=.049,n=13,m=7)
    for s in (-1,1):
        A.leaf(b,x+.013*s,y-.316,6.94,.287,.067,pi/2-s*.817,'ivory',bend=.52*s,lobes=3)
    b.square_profile(x,y,[(7.432,1.015,.751),(7.525,1.024,.751),(7.584,1.163,.811),(7.635,1.187,.848),(7.698,1.231,.884),(7.79,1.234,.891)],'light',.023)
    b.block(x,y,7.79,.843,.62,.918,'stone')
    clip(b,x,y-.323,8.186,.716,.596,.066,'plaster','light',.023)
    truss(b,x,y-.362,8.209,.92)
    blockcap(b,x,y,FZ,.953,.662)
    # Wheel-cut recesses in the intercolumniation imitate the narrow, concave
    # diamonds visible between the two free-standing shafts on each wing.
    x=8.686;y=-wall(x)
    for z,h,c in [(2.768,2.331,.156),(5.368,2.598,.157),(7.129,.617,.083),(8.708,.534,.086)]:
        clip(b,x,y-.058 if z<7.6 else y-.16,z,.48 if z<7.6 else .74,h,c,'plaster','light',.028)
    b.box(x,y-.108,4.01,.284,.152,.205,'stone',.018)
    done(b,'壁柱 · 翼台、斗形雕饰和檐托',ORDER,.005,True)
def fret_spandrel(b):
    """The two pierced triangular fields lie between the archivolt and scrolls."""
    low=lambda u:7.554-.222*u-.625*u*u
    high=lambda u:7.97+.299*sin(pi*u)-.138*u
    def xyz(u,v,depth=.27):
        return (.681+1.666*u+.132*(1-v)*(1-u),-D-depth,low(u)*(1-v)+high(u)*v)
    rows=[]
    for i in range(35):
        u=i/34.
        rows.append([xyz(u,0,.189),xyz(u,0,.003),xyz(u,1,.003),xyz(u,1,.189)])
    b.skin(rows,'shadow',False)
    for edge,delta,t,col in [(0.,.201,.079,'stone'),(.044,.254,.032,'light'),(.091,.212,.015,'gilt')]:
        pts=[]
        for i in range(32):pts.append(xyz(edge+(1.-2*edge)*i/32,edge,delta))
        for i in range(9):pts.append(xyz(1.-edge,edge+(1.-2*edge)*i/9,delta))
        for i in range(32):pts.append(xyz(1.-edge-(1.-2*edge)*i/32,1.-edge,delta))
        for i in range(9):pts.append(xyz(edge,1.-edge-(1.-2*edge)*i/9,delta))
        b.pipe(pts,t,col,8,True)
    for i in range(8):
        u=.116+.768*(i+.5)/8
        for j in range(3):
            v=.130+.74*(j+.5)/3
            b.pipe([xyz(u+du,v+dv,.212)for du,dv in [(-.048,0.),(0,-.125),(.048,0.),(0,.125)]],.017,'ivory',7,True)
            x,y,z=xyz(u,v,.212)
            b.bead(x,y,z,.036,'gilt'if (i+j)%3==0 else'edge',ry=.022,rz=.043,n=10,m=6)

def portal():
    b=Batch()
    # Independent chamfered steps run down each side from the springing.
    for i,(r0,r1,offset,col)in enumerate([(1.45,1.53,.17,'light'),(1.531,1.634,.223,'stone'),(1.635,1.952,.159,'shadow'),
                                         (1.953,2.026,.265,'light'),(2.027,2.099,.304,'stone'),(2.10,2.343,.243,'edge'),(2.344,2.417,.303,'light')]):
        sec=[(r0,-D-.009),(r0,-D-offset+.029),(r0+.019,-D-offset),(r1-.014,-D-offset),(r1,-D-offset+.019),(r1,-D-.009)]
        faceband(b,0,H,-.005,pi/2,sec,col,55)
    for q,w,key,pr in [(1.552,.021,'ivory',.219),(1.627,.016,'gilt',.222),(1.961,.031,'ivory',.249),(2.094,.029,'light',.288),(2.36,.039,'ivory',.303)]:
        b.pipe(A.arc(0,-D-pr,H,q,q,0,pi/2,60),w,key,10)
    for x0,x1,dep,h,col in [(1.45,1.533,.166,H,'light'),(1.533,1.621,.242,H,'stone'),(1.621,1.76,.223,H,'edge'),(1.76,1.854,.299,H+.18,'light'),
                             (1.854,2.234,.346,H+.229,'stone'),(2.234,2.337,.295,H+.19,'light'),(2.337,2.443,.218,H+.18,'edge')]:
        b.block((x0+x1)*.5,-D-dep/2,0,x1-x0,dep,h,col)
        b.block((x0+x1)*.5,-D-dep/2-.036,0,x1-x0,dep+.035,.874,'edge')
    for x,w,base,deep in [(1.604,.338,4.475,.311),(2.1,.795,4.723,.442)]:
        for z,h,delta,col in [(0.,.092,0.,'stone'),(.093,.045,.04,'light'),(.14,.109,-.023,'edge'),(.252,.065,.062,'light'),(.32,.064,.116,'stone')]:
            # Offset the trim along its inner edge to keep the opening clear.
            b.box(x+max(0,delta)*.5,-D-deep*.5,base+z,w+delta,deep+.047,h,col,.011)
    for i in range(11):
        # Acanthus flower chain in the inner grey-green gutter.
        a=.024+(i+.5)*(pi/2-.026)/11;r=1.795;x=r*cos(a);z=H+r*sin(a);y=-D-.204
        for s in (-1,1):
            A.leaf(b,x-.086*cos(a),y,z-.086*sin(a),.169,.052,a+s*.64,'light',bend=.32*s,lobes=3)
        b.bead(x+.058*cos(a),y-.033,z+.058*sin(a),.038,'gilt',ry=.043,rz=.044,n=11,m=6)
        pathcurl(b,x,y+.023,z,.124,1 if i%2 else-1,'light',a/tau,1.001,.117,.91,28)
    for j in range(29):
        a=(j+.5)*pi/58;x=2.216*cos(a);z=H+2.216*sin(a)
        b.bead(x,-D-.266,z,.058,'ivory',ry=.092,rz=.126,n=14,m=9,tilt=a-pi/2)
        if j%2==0:b.bead(2.086*cos(a),-D-.331,H+2.086*sin(a),.022,'edge',n=9,m=6)
    # The ribbon curls back at impost and at crown. A pair of tapered fillets
    # gives it a distinct shadow on the larger stone bands.
    path=[(2.243,5.132),(2.403,4.981),(2.596,5.262),(2.506,5.617),(2.389,6.082),(1.938,6.566),(1.382,6.853),(.856,7.126),(.417,7.287),(.364,7.037)]
    for z,dep,w,col in [(0.,.329,.104,'stone'),(.043,.406,.034,'light'),(-.04,.402,.019,'edge')]:
        roll(b,[(x,h+z)for x,h in path],-D-dep,w,col,15,12)
    pathcurl(b,2.324,-D-.402,5.245,.158,1,'light',-.278,-1.37,.217,1.09)
    pathcurl(b,.458,-D-.404,7.037,.148,1,'light',.51,1.36,.203,.88)
    fret_spandrel(b)
    # Paired broken pediment or 'ram's horn' terminals flanking the cartouche.
    for y,w,shift,col in [(.362,.153,0.,'stone'),(.492,.044,.077,'light'),(.498,.039,-.049,'edge')]:
        path=[(3.112,8.764),(2.415,8.726),(1.921,8.798),(1.502,9.145),(1.22,9.379),(1.026,9.614),(.752,9.49)]
        roll(b,[(x,z+shift)for x,z in path],-D-y,w,col,14,12)
    pathcurl(b,.853,-D-.433,9.159,.375,1,'stone',.291,1.438,.341,.976)
    pathcurl(b,.853,-D-.541,9.159,.377,1,'ivory',.291,1.438,.099,.976)
    pathcurl(b,.853,-D-.528,9.159,.295,1,'edge',.291,1.465,.068,.973)
    done(b,'门券 · 连珠、忍冬与两翼卷山',BODY,.004,True)
    b=Batch()
    # A shaped tablet backing the shell, descending into the keystone.
    prof=[(0.,7.05),(.267,7.367),(.488,7.477),(.331,7.72),(.671,8.096),(.432,8.365),(.231,8.557),(.276,9.083),(.488,9.386),(.659,9.788),(.326,10.164),(0.,10.677)]
    outline=prof+[(-x,z)for x,z in prof[-2:0:-1]]
    b.front(outline,-D-.427,.493,'stone')
    mould(b,outline,-D-.437,.055,'light',True,12)
    for s in (-1,1):
        roll(b,[(.038*s,7.076),(.188*s,7.551),(.791*s,7.499),(.486*s,7.799),(.154*s,8.124),(.878*s,8.151),(.49*s,8.388),(.209*s,8.562),(.095*s,8.976),(.316*s,9.241)],-D-.512,.061,'ivory')
        pathcurl(b,s*.392,-D-.518,7.699,.167,s,'light',.06,1.38,.19)
        pathcurl(b,s*.461,-D-.539,8.325,.171,s,'light',-.19,1.328,.201)
        A.leaf(b,.021*s,-D-.468,7.859,.398,.078,-pi/2+s*.743,'ivory',bend=.44*s,lobes=4,ridge=True)
        A.leaf(b,.013*s,-D-.504,8.784,.388,.105,-pi/2+s*.605,'ivory',bend=.5*s,lobes=4,ridge=True)
        for j in range(5):
            x=.524-j*.078;z=9.69+.128*j
            b.bead(s*x,-D-.501,z,.03,'gilt',n=10,m=6)
    A.flower(b,0.,-D-.543,8.219,.226,'light','gilt',8)
    A.shell(b,0.,-D-.544,9.441,.493,'light','stone','gilt',9,'shadow')
    A.flower(b,0.,-D-.574,8.918,.148,'light','gilt',6)
    A.leaf(b,0.,-D-.516,7.789,.607,.114,-pi/2,'light',lobes=3,ridge=True)
    done(b,'中券 · 折枝花、蚌纹盾徽与垂叶',BODY)
def grille_vase(b,x,y,z,s,high):
    # Stems and urn are forged ribbons, leaving clear air between the leaves.
    def wire(q,t=.021,c='iron',depth=0.):
        roll(b,[(x+a*s,z+h*s)for a,h in q],y+depth,t*s,c,10,8)
    for d in (-1,1):
        wire([(.262*d,0.),(.076*d,.041),(.078*d,.158),(.171*d,.273),(.256*d,.384),(.266*d,.506),(.134*d,.549),(.09*d,.592),(.117*d,.693),(.224*d,.728)],.024)
        wire([(.034*d,.077),(.034*d,.35),(.248*d,.524),(.004*d,.546)],.015,'gilt',-.006)
        wire([(.196*d,.498),(.372*d,.625),(.43*d,.343),(.28*d,.358)],.019)
        pathcurl(b,x+.302*d*s,y,z+.386*s,.068*s,d,'iron',-.28,-1.19,.215,.96,29)
        if high:
            wire([(.001*d,.722),(.134*d,.968),(.409*d,.965),(.348*d,1.206)],.014,'iron')
            for j in range(3):
                A.leaf(b,x+(.027+.091*j)*d*s,y,z+(.792+.1*j)*s,.203*s,.051*s,pi/2-d*1.003,'gilt',bend=.44*d,lobes=3)
            A.flower(b,x+.339*d*s,y-.017,z+1.186*s,.082*s,'bronze','gold',6)
    for a,r in [(0.,.269),(.073,.136),(.234,.115),(.538,.196),(.731,.22),(.777,.231)]:
        b.box(x,y,z+a*s,2.*r*s,.044*s,.033*s,'gilt'if a in (.073,.777)else'iron',.005)
    if high:
        b.pipe([(x,y,z+.75*s),(x,y,z+1.472*s)],.017*s,'iron',8)
        A.flower(b,x,y-.014,z+1.338*s,.148*s,'gilt','gold',8)
        for d in (-1,1):
            A.leaf(b,x,y,z+1.147*s,.27*s,.064*s,pi/2-d*.826,'bronze',bend=.318*d,lobes=3)

def ironwork():
    # A fixed transom under the arch with an urn of blossoms. Only the large
    # rectangular leaves swing. Each mesh origin is set at its actual hinge.
    b=Batch();y=-D-.057
    for z,h,w,key in [(4.424,.068,2.918,'iron'),(4.482,.059,2.937,'gilt'),(4.54,.056,2.905,'iron')]:
        b.box(0,y,z,w,.114,h,key,.007)
    for r,t,key in [(1.416,.041,'iron'),(1.367,.013,'gilt'),(1.112,.028,'iron'),(.902,.025,'iron'),(.865,.013,'gilt')]:
        b.pipe(A.arc(0.,y,H,r,r,0,pi,res(73,30)),t,key,9)
    for j in range(20):
        a=(j+.5)*pi/20
        x=1.239*cos(a);z=H+1.239*sin(a)
        pathcurl(b,x,y,z,.123,1 if j%2 else-1,'iron',a/tau,1.302,.142,.987,30)
        b.bead(1.101*cos(a),y,H+1.101*sin(a),.039,'gilt',n=11,m=6)
        if j%2:
            for s in (-1,1):A.leaf(b,.949*cos(a),y,H+.949*sin(a),.145,.036,a+s*.445,'gilt',bend=.21*s)
    # The fixed fan is a shallow cistern of pierced spandrels and sprays.
    for s in (-1,1):
        roll(b,[(s*.361,4.578),(s*.21,4.794),(s*.782,4.842),(s*.453,5.149),(s*.207,5.329),(s*.227,5.343),(s*.063,5.356)],y,.022,'iron')
        pathcurl(b,.475*s,y,4.858,.182,s,'iron',.26,-1.21,.111,.815,34)
        A.leaf(b,s*.138,y,4.9,.295,.068,pi/2-s*.802,'gilt',bend=.354*s,lobes=3)
        A.leaf(b,s*.238,y,4.963,.218,.051,pi/2-s*1.413,'bronze',bend=.529*s,lobes=4)
        roll(b,[(s*.049,4.721),(s*.283,4.899),(s*.02,5.076),(s*.192,5.256)],y,.014,'iron')
        b.bead(.285*s,y,4.579,.037,'gold',n=11,m=6)
    for z,w in [(4.674,.48),(4.783,.76),(4.841,.86)]:
        b.box(0,y,z,w,.037,.027,'gilt',.005)
    b.post(0,y,4.569,.021,.811,'iron',n=12)
    A.flower(b,0.,y-.025,5.209,.163,'gilt','gold',7)
    done(b,'定扇 · 半月铁花与折枝花篮',DOOR)
    b=Batch();h=4.339;w=1.397
    for x in (0.,w):
        b.box(x,0.,2.224,.072,.078,h,'iron',.008)
        for k in range(3):
            z=(.316,2.163,4.08)[k]
            if x==0:
                b.post(x,0.,z-.115,.063,.23,'bronze',n=21)
                for dz in (-.105,.105):b.ring(x,0,z+dz,.061,.013,'gilt',18,7)
            else:
                b.box(x,0.,z,.083,.096,.122,'bronze',.006)
                b.bead(x,-.052,z,.032,'gold',n=10,m=6)
    for z,t in [(.086,.072),(.298,.037),(.473,.034),(1.55,.045),(1.738,.035),(1.922,.045),(3.906,.033),(4.199,.041),(4.36,.072)]:
        b.box(w/2,0.,z,w,.066,t,'iron',.005)
    for x in (.262,w-.262):
        b.box(x,0,2.221,.037,.039,4.193,'iron',.004)
    for j in range(7):
        x=(j+.5)*w/7
        for z in [.191,1.645,1.826,4.281]:
            b.pipe(ellipse(x,0.,z,.097,.084,18),.014,'iron',7,True)
            b.bead(x,0,z,.031,'gilt',ry=.026,n=9,m=6)
    # S-shaped outer straps, pinched into a figure eight and leaf bound.
    for x in (.151,w-.151):
        for za,zb,count in [(.322,1.52,3),(1.935,4.188,5)]:
            d=(zb-za)/count
            for j in range(count):
                z=za+j*d
                for sign in (-1,1):
                    roll(b,[(x,z),(x+sign*.124,z+.278*d),(x+sign*.124,z+.713*d),(x,z+d)],0.,.016,'iron',7,7)
                b.bead(x,-.007,z,.034,'gilt',n=11,m=6)
    c=w/2
    for s in (-1,1):
        roll(b,[(c,.37),(c+s*.033,.795),(c+s*.459,.917),(c+s*.346,1.332),(c+s*.249,1.603),(c+s*.01,1.46),(c+s*.091,1.286)],0,.032,'iron',14,9)
        pathcurl(b,c+s*.149,0.,1.323,.106,s,'iron',.581,1.298,.188,1.21)
        pathcurl(b,c+s*.282,0.,.606,.173,s,'iron',.418,1.21,.128,.96)
        roll(b,[(c,.55),(c+s*.197,.788),(c+s*.176,1.031),(c,1.176)],-.008,.017,'gilt')
        A.leaf(b,c,-.02,.815,.324,.068,pi/2-s*.807,'bronze',bend=.32*s,lobes=3)
        for z,d in [(2.136,1.),(3.874,-1.)]:
            roll(b,[(c+.044*s,z),(c+.211*s,z+.201*d),(c+.449*s,z+.089*d),(c+.407*s,z-.056*d)],0.,.024,'iron')
            pathcurl(b,c+.31*s,0.,z-.024*d,.116,s,'iron',-.056*d,-1.26*d,.156,.91)
        roll(b,[(c+.267*s,2.23),(c+.435*s,2.564),(c+.231*s,2.946),(c+.381*s,3.184)],0.,.016,'iron')
    A.flower(b,c,-.025,.493,.116,'gilt','gold',7)
    _z=2.19
    grille_vase(b,c,-.003,_z,1.073,True)
    b.box(c,0.,4.03,.031,.04,.639,'iron',.006)
    b.box(c,0.,1.994,.039,.041,.47,'iron',.006)
    A.flower(b,c,-.034,4.052,.107,'gilt','gold',6)
    for j in range(3):
        x=.391+.303*j
        b.pipe(ellipse(x,0.,.379,.139,.073,19),.013,'iron',7,True)
    for d in (-1,1):
        b.bead(w-.074,d*.069,1.369,.048,'gilt',ry=.064,n=16,m=9)
        b.pipe(ellipse(w-.074,d*.114,1.303,.073,.091,23),.013,'bronze',9,True)
    # Both leaves open away from the corridor. The hinge axis stays clear of
    # the rusticated archivolt. Centre clearance is 2.07 m at the narrowest.
    ob=b.flush('铁花左扇 · 门枢',DOOR,(1.418,D+.471,0.),pi-radians(76.))
    C.copy(ob,DOOR,'铁花右扇 · 门枢',(-1.418,D+.471,0.),pi+radians(76.),(-1.,1.,1.))
    b=Batch()
    for z in [.316,2.163,4.08]:
        b.box(1.493,-D-.338,z,.177,.304,.085,'bronze',.014)
        b.box(1.486,-D-.217,z,.179,.097,.268,'iron',.018)
        for dz in (-.089,.089):b.bead(1.492,-D-.269,z+dz,.027,'gilt',n=12,m=8)
    done(b,'门枢 · 三道抱箍入石',DOOR,.006,True)

def terrace(x):return FZ+rise(x)+wave(x)*.92

def upright_urn(b):
    # A hollow, open-fretted flame finial. The two handles rise out of the
    # lower pad, frame the pendant, and curl back under the double neck.
    b.square_profile(0,0,[(0.,.537,.492),(.036,.537,.492),(.061,.493,.451),(.091,.474,.43),(.124,.391,.362)],'stone',.018)
    b.turn(0,0,[(.112,.207),(.174,.199),(.207,.145),(.228,.161),(.258,.14),(.29,.074),(.36,.092),(.427,.071),(.456,.059)],'light',30)
    b.bead(0.,0.,.492,.121,'stone',rz=.166,n=22,m=12)
    b.turn(0,0,[(.584,.067),(.665,.041),(.736,.076),(.811,.149),(.84,.166),(.90,.203),(.941,.159),(1.038,.128),(1.128,.099),(1.154,.117),(1.217,.139),(1.249,.111),(1.276,.086),(1.438,.091),(1.472,.127),(1.506,.102),(1.531,.081),(1.649,.069),(1.689,.108),(1.711,.084)],'stone',34)
    for z,r,t,col in [(.217,.151,.02,'edge'),(.856,.181,.014,'gilt'),(1.218,.14,.021,'light'),(1.48,.121,.017,'gilt'),(1.691,.101,.015,'light')]:
        b.ring(0.,0.,z,r,t,col,26,7)
    for i in range(4):
        k=len(b.v)
        p=[(.028,.198),(.246,.219),(.353,.375),(.298,.609),(.238,.87),(.07,1.012),(.136,1.157)]
        roll(b,p,0.,.061,'stone',12,10)
        roll(b,[(a+.015,h)for a,h in p],-.055,.018,'ivory',13,7)
        pathcurl(b,.166,0.,1.122,.077,1,'light',.421,-1.24,.294,1.04,25)
        A.leaf(b,.082,-.009,.84,.346,.077,pi/2-.26,'ivory',bend=-.54,lobes=3,ridge=True)
        A.leaf(b,0.,-.145,.14,.237,.049,-pi/2+.28,'light',bend=.35,lobes=3)
        b.xy_transform(k,tau*i/4)
    for i in range(8):
        k=len(b.v)
        A.leaf(b,0.,-.091,1.217,.221,.029,pi/2,'light',bend=.06,roll=.154)
        b.xy_transform(k,i*tau/8)
    b.turn(0.,0.,[(1.68,.047),(1.742,.043),(1.776,.062),(1.794,.063),(1.834,.056),(1.894,.036),(1.974,.004)],'gilt',24)
    b.bead(0.,0.,1.746,.046,'gold',n=15,m=8)

def sky_relief(b,x,y,z):
    # Carved, downturned heart with an inverted tulip and three leaf scales.
    outline=[(-.286,.464),(-.286,-.082),(-.328,-.252),(-.28,-.383),(-.16,-.412),(0,-.35),(.16,-.412),(.28,-.383),(.328,-.252),(.286,-.082),(.286,.464)]
    b.front([(x+u,z+h)for u,h in outline],y,.066,'plaster')
    mould(b,[(x+u,z+h)for u,h in outline],y-.009,.03,'light',True)
    for s in (-1,1):
        pathcurl(b,x+.143*s,y-.047,z-.238,.139,s,'ivory',.308,-1.23,.216,1.06,36)
        roll(b,[(x+s*.16,z-.114),(x+.04*s,z-.081),(x+.018*s,z+.234),(x+s*.016,z+.357)],y-.028,.018,'stone')
        for j in range(3):
            A.leaf(b,x,y-.018,z+.35-j*.151,.168,.034,-pi/2+s*.987,'light',bend=.38*s,lobes=3)
    b.bead(x,y-.058,z+.358,.033,'gilt',n=10,m=6)

def parapet():
    b=Batch()
    # Smooth grades are shared by the coping, thin bronze top fillet and the
    # baluster feet. The piers pass through the rails, as on the engraving.
    for sec,key in [
        ([(-.177,0.),(.411,0.),(.411,.075),(.364,.117),(-.115,.117),(-.177,.084)],'edge'),
        ([(-.124,.114),(.361,.114),(.361,.159),(-.124,.159)],'light'),
        ([(-.035,1.162),(.323,1.162),(.323,1.212),(.357,1.253),(-.093,1.253),(-.093,1.211)],'stone'),
        ([(-.128,1.245),(.375,1.245),(.414,1.296),(.414,1.351),(-.128,1.351)],'light'),
        ([(-.137,1.35),(.425,1.35),(.425,1.382),(-.137,1.382)],'bronze')]:
        sweep(b,.0,10.297,sec,key,terrace,106)
    for lo,hi,count in [(.14,2.733,8),(3.639,6.572,9)]:
        for i in range(count):
            x=lo+(hi-lo)*(i+.5)/count;y=-wall(x)-.152;z=terrace(x)
            b.turn(x,y,[(z+h,r)for h,r in [( .127,.13),(.204,.13),(.243,.1),(.296,.083),(.331,.085),(.384,.13),(.501,.128),(.632,.094),(.706,.101),(.743,.088),(.843,.068),(.954,.076),(.995,.095),(1.04,.111),(1.103,.106),(1.138,.141),(1.226,.141)]],'stone',8,pi/8,False)
            for h,r,t in [(.245,.103,.014),(.327,.091,.015),(.708,.098,.014),(1.039,.106,.018)]:
                b.ring(x,y,z+h,r,t,'light',20,7)
    # End wings are solid panels behind the applied piers and vase terminals.
    x=8.567;y=-wall(x)-.133
    b.block(x,y,FZ+rise(x)+.03,3.355,.439,1.292,'stone')
    clip(b,8.69,y-.243,FZ+rise(x)+.696,1.039,.794,.196,'plaster','light',.031)
    clip(b,8.69,y-.262,FZ+rise(x)+.696,.917,.675,.167,'stone','edge',.016)
    for x,adv,angle in [(3.153,.197,0.),(6.91,.211,-.624),(7.837,.353,0.),(9.541,.353,0.)]:
        k=len(b.v)
        b.square_profile(0.,0.,[(h,q,q*.82)for h,q in [(-.004,1.138),(.094,1.138),(.141,1.01),(.183,.918),(.236,.859),(1.159,.857),(1.183,.932),(1.249,.974),(1.291,1.061),(1.371,1.061),(1.43,.957)]],'stone',.024)
        for h,q,t in [(.142,1.044,.037),(.222,.928,.042),(1.182,.971,.036),(1.313,1.095,.047)]:
            b.box(0.,0.,h,q,q*.821,t,'light',.013)
        sky_relief(b,0.,-.396,.69)
        for i in range(7):
            b.bead((i-3)*.124,-.409,1.211,.041,'light',ry=.036,n=11,m=6)
        b.xy_transform(k,angle,x=x,y=-wall(x)-adv,z=terrace(x))
    done(b,'栏楯 · 波线扶手、宝瓶立柱与透空间格',SKY,.004,True)
    b=Batch();upright_urn(b)
    ob=None
    for s in (-1,1):
        for i,(x,adv,f)in enumerate([(3.153,.197,1.),(6.91,.211,1.062),(7.837,.353,1.148),(9.541,.353,1.245)]):
            p=(-s*x,wall(x)+adv,terrace(x)+1.411)
            name='石焰宝瓶 · %s%d'%('南'if s<0 else'北',i+1)
            if ob is None:ob=b.flush(name,SKY,p,rot=pi,sz=f)
            else:C.copy(ob,SKY,name,p,pi,f)
    # Palmette with fluted, folded petals and two asymmetric flowering sprays.
    b=Batch();z0=terrace(0)+1.315;y=-D-.243
    b.square_profile(0.,y,[(z0-.24,.31,.35),(z0-.059,.572,.44),(z0,.697,.457),(z0+.063,.718,.45),(z0+.14,.618,.369)],'stone',.058)
    for j in range(-4,5):
        a=pi/2+j*.189;length=1.456-.021*j*j;u=cos(a);v=sin(a);q=-v;h=u
        baseX=.097*u;baseZ=z0+.13+.097*v
        def at(t,w):return (baseX+length*u*t+w*q,baseZ+length*v*t+w*h)
        outline=[at(0.,-.038),at(.786,-.105),at(.812,-.137),at(.912,-.125),at(.943,-.072),at(.979,-.041),at(1.,0),at(.979,.041),at(.943,.072),at(.912,.125),at(.812,.137),at(.786,.105),at(0.,.038)]
        b.front(outline,y-.091,.22,'stone'if j%2 else'light')
        mould(b,outline,y-.091,.021,'ivory',True,8)
        mould(b,[at(.058,0),at(.884,0)],y-.102,.027,'edge')
        x,z=at(.986,0);b.bead(x,y-.082,z,.047,'gilt',n=15,m=7)
    for s in (-1,1):
        pathcurl(b,.276*s,y-.184,z0+.243,.263,s,'stone',-.09,-1.34,.319,1.03)
        pathcurl(b,.276*s,y-.252,z0+.243,.263,s,'light',-.09,-1.34,.109,1.03)
        for zz,r,dy,col in [(0.,.076,.168,'stone'),(.065,.03,.223,'light'),(-.052,.019,.225,'gilt')]:
            roll(b,[(.372*s,z0+.047+zz),(.627*s,z0+.025+zz),(.856*s,z0+.4+zz),(1.236*s,z0+.434+zz)],y-dy,r,col,16)
        pathcurl(b,.807*s,y-.095,z0+.129,.291,s,'ivory',.006,-1.239,.191,.68)
        for i,(endX,endZ)in enumerate([(1.169,.967),(1.623,.541),(1.773,.119),(1.465,-.202)]):
            roots=[(.832*s,z0-.074),((.985+.24*i)*s,z0-.106),((1.079+.103*i)*s,z0+endZ-.252),(endX*s,z0+endZ)]
            roll(b,roots,y+.018,.029,'bronze',11)
            for j,(u,v)in enumerate(curve(roots,12)[4:12:3]):
                A.leaf(b,u,y+.034,v,.341,.088,pi/2-s*(.127+1.21*(j%2)+.18*i),'jade'if (i+j)%3 else'aqua',bend=.5*s,lobes=3,ridge=True)
            A.flower(b,s*endX,y-.014,z0+endZ,.162 if i!=2 else.133,'light','gilt',6)
    done(b,'花冠 · 扇叶、双涡与缠枝花簇',SKY)
def niches():
    b=Batch();x0=NX;r=NR
    # The whole screen is bent onto the concave wing after carving. The shell
    # has a real scalloped, deeply fluted lining visible behind the upper urn.
    for s in (-1,1):
        x=x0+s*(r+.121)
        b.square_profile(x,-D-.076,[(z,w,d)for z,w,d in [(.0,.322,.36),(.118,.332,.369),(.203,.28,.295),(.948,.271,.295),(1.042,.33,.357),(1.16,.33,.362),(1.204,.239,.253),(5.539,.224,.268),(5.616,.283,.317),(5.76,.282,.357),(5.81,.328,.371),(5.854,.358,.391),(5.906,.358,.392)]],'stone',.013)
        for z,t,w in [(1.138,.052,.371),(5.594,.046,.318),(5.732,.053,.339),(5.869,.057,.371)]:
            b.box(x,-D-.09,z,w,w+.051,t,'light',.015)
        b.box(x0+s*(r+.278),-D-.034,3.388,.085,.148,4.4,'edge',.009)
    # A deep return with an inner marble roll at the springing.
    for z,t,key in [(5.684,.029,'edge'),(5.748,.022,'light'),(5.839,.031,'stone')]:
        b.pipe([(x0+r*cos(a),-D+.809*sin(a),z)for a in [i*pi/36 for i in range(37)]],t,key,8)
    for r0,r1,dep,col in [(.802,.847,.181,'light'),(.848,.945,.157,'stone'),(.948,1.012,.093,'edge')]:
        faceband(b,x0,NS,0.,pi,[(r0,-D-.012),(r0,-D-dep+.017),(r0+.012,-D-dep),(r1,-D-dep),(r1,-D-.012)],col,48)
    for s in (-1,1):
        line=[(x0+s*.829,5.977),(x0+s*1.165,5.96),(x0+s*.768,6.685),(x0+s*.649,6.86),(x0+s*.494,7.089),(x0+s*.254,6.894),(x0+s*.063,7.209)]
        for extra,dz,t,key in [(.173,.0,.076,'stone'),(.238,.018,.03,'light'),(.191,.121,.036,'ivory')]:
            roll(b,[(x,z+dz)for x,z in line],-D-extra,t,key,12)
        pathcurl(b,x0+.863*s,-D-.219,6.031,.127,s,'light',.099,-1.37,.18)
        pathcurl(b,x0+.371*s,-D-.245,7.313,.198,s,'ivory',.527,1.18,.179)
        for j in range(4):
            A.leaf(b,x0+s*(.885-.034*j),-D-.121,6.32+j*.123,.29,.059,-pi/2+s*(1.054+.27*j),'light',bend=s*.47,lobes=4,ridge=True)
        roll(b,[(x0+s*.064,7.068),(x0+s*.58,7.291),(x0+s*.266,7.539),(x0+s*.022,7.877)],-D-.191,.049,'light')
        for j in range(5):
            u=x0+s*(.206+.204*j)
            A.leaf(b,u,-D-.172,8.149+.029*j+rise(u),.344,.078,-pi/2+s*(1.027+.14*j),'light',bend=.67*s,lobes=4,ridge=True)
        vine=[(x0+.088*s,8.068),(x0+.539*s,8.424),(x0+.876*s,8.136),(x0+1.263*s,8.397)]
        roll(b,[(u,z+rise(u))for u,z in vine],-D-.186,.033,'ivory',12)
        pathcurl(b,x0+.895*s,-D-.202,8.262+rise(x0+.895*s),.127,s,'ivory',.278,1.29,.173,.76)
    A.shell(b,x0,-D-.213,7.244,.275,'light','stone','gilt',7,'shadow')
    A.flower(b,x0,-D-.271,7.091,.129,'ivory','gilt',7)
    A.flower(b,x0,-D-.242,7.822,.18,'light','gilt',7)
    for f in (-1,1):A.leaf(b,x0,-D-.201,7.837,.344,.084,pi/2+f*.502,'ivory',bend=f*.62,lobes=4,ridge=True)
    for k in range(11):
        a0=pi*k/11;a1=pi*(k+1)/11
        rows=[]
        for i in range(16):
            f=.043+.957*i/15;row=[]
            for j in range(11):
                g=j/10;a=a0+g*(a1-a0)
                radius=.781*f*(1.-.054*(1.-sin(g*pi))**2)
                h=-D+.359*(1.-f**1.3)-.041-.086*sin(pi*g)*sin(pi*f*.89)
                row.append((x0+radius*cos(a),h,NS-.074+radius*sin(a)))
            rows.append(row)
        b.skin(rows,'ivory'if k%2 else'light',True,False,False,False,True)
        b.pipe([row[0]for row in rows],.021,'stone',8)
        b.pipe(rows[-1],.024,'light',8)
    bend(b)
    done(b,'贝壳龛 · 拱肋、反卷叶和折带',WELL,.003,True)

def radial_flutes(b,profile,number,thickness,key='light',twist=.0):
    for j in range(number):
        a=tau*(j+.5)/number
        pts=[]
        for i,(z,r)in enumerate(profile):
            t=i/(len(profile)-1)
            pts.append((r*cos(a+twist*t),r*sin(a+twist*t),z))
        b.pipe(pts,[thickness*(.34+.72*sin(pi*i/(len(pts)-1))**.72)for i in range(len(pts))],key,9)

def lotus(b,z,r,count,key='light'):
    # A course of overlapping carved petals. Each rises from under the cup,
    # folds over a median rib and tapers at the rim.
    for j in range(count):
        a=tau*(j+.5)/count;rows=[];spine=[]
        for k in range(11):
            t=.015+.971*k/10;mid=.502+.481*t**.66
            row=[]
            for i in range(10):
                f=tau*i/10;u=(.89*sqrt(sin(pi*t))*cos(f)*pi/count)
                rad=r*(mid+.031*sin(pi*t)*sin(f)+.038*(1.-abs(cos(f)))*sin(pi*t))
                row.append((rad*cos(a+u),rad*sin(a+u),z+r*(-.62+.564*t)))
            rows.append(row)
            spine.append((r*(mid+.067*sin(pi*t))*cos(a),r*(mid+.067*sin(pi*t))*sin(a),z+r*(-.62+.564*t)))
        b.skin(rows,key,True,flip=True)
        b.pipe(spine,r*.011,'edge',7)

def basin(b,z,r,count,upper=False):
    profile=[(-.66,.354),(-.617,.527),(-.549,.596),(-.425,.743),(-.312,.834),(-.196,.918),(-.117,.945),(-.11,.986),(-.062,1.),(-.032,1.),(0.,.975),(.015,.923),(.006,.886),(-.037,.876),(-.114,.861),(-.231,.815),(-.293,.698),(-.321,.539),(-.324,.032)]
    b.turn(0,0,[(z+h*r,p*r)for h,p in profile],'stone',72)
    for h,p,t,col in [(-.61,.516,.021,'edge'),(-.131,.943,.021,'light'),(-.089,.981,.018,'edge'),(.013,.935,.019,'light')]:
        b.ring(0.,0.,z+r*h,r*p,r*t,col,64,8)
    lotus(b,z,r,count)
    b.post(0.,0.,z-.086*r,.883*r,.042*r,'water',n=64)
    if upper:b.ring(0.,0.,z-.037*r,.752*r,.027*r,'jet',54,7)
    else:
        for j in range(count):
            a=tau*j/count
            b.bead(.945*r*cos(a),.945*r*sin(a),z-.154*r,.034*r,'ivory',rz=.061*r,n=12,m=7)

def cascade(b,z1,z2,r1,r2,a,rng,tube,anchors):
    # Radial discharge with constant horizontal speed under free fall.
    pts=[];rad=[];delta=z1-z2;lift=rng.uniform(.063,.169)*delta
    for i in range(25):
        t=i/24
        r=r1+(r2-r1)*t;z=z1+lift*t-(delta+lift)*t*t
        sway=.006*sin(t*18+a)*t
        pts.append((r*cos(a)+sway,r*sin(a)+.004*sin(24*t+2*a)*t,z))
        rad.append(tube*(1.057-.474*sqrt(t)+.093*sin(32*t+4*a)))
    anchors.append(len(b.v))
    b.pipe(pts,rad,'jet',9)
    for j in range(12):
        t=rng.uniform(.396,.993);r=r1+(r2-r1)*t
        z=z1+lift*t-(delta+lift)*t*t
        u=a+rng.uniform(-.071,.071)
        b.bead(r*cos(u)+rng.uniform(-.022,.022),r*sin(u),z,rng.uniform(.004,.013),'jet',rz=rng.uniform(.009,.039),n=9,m=5)
    x,y,z=pts[-1]
    for j in range(12):
        u=tau*j/12;r=.074*rng.random()
        b.bead(x+r*cos(u),y+r*sin(u),z+rng.uniform(.012,.093),rng.uniform(.006,.018),'jet',rz=rng.uniform(.014,.029),n=8,m=5)
    for j in range(2):b.ring(x,y,z+.022,.039+j*.028,.005 if j else.008,'jet',23,6)

def fountain():
    b=Batch()
    # Freestanding, octagonal pedestal with two incised ledges and a drop foot.
    b.turn(0,0,[(0.,.822),(.11,.822),(.172,.771),(.203,.738),(1.009,.738),(1.068,.776),(1.146,.778),(1.193,.669)],'edge',8,pi/8,False)
    b.turn(0,0,[(.178,.749),(.209,.754),(.232,.739),(1.014,.739),(1.041,.761),(1.068,.771)],'stone',8,pi/8,False)
    b.turn(0,0,[(1.188,.574),(1.227,.57),(1.299,.443),(1.346,.411),(1.379,.406),(1.45,.449),(1.491,.458),(1.551,.427),(1.596,.371),(1.639,.283),(1.716,.262),(1.777,.299),(1.797,.434),(1.852,.494)],'stone',60)
    for z,r,t in [(1.238,.534,.024),(1.342,.418,.019),(1.476,.435,.032),(1.628,.288,.021),(1.773,.353,.024)]:
        b.ring(0.,0.,z,r,t,'light',48,8)
    for i in range(8):
        k=len(b.v)
        clip(b,0,-.689,.632,.411,.562,.089,'stone','edge',.015)
        b.xy_transform(k,i*tau/8)
    basin(b,2.424,.966,28)
    # Reversed bell feet support two real overflow basins.
    for lo,hi,r,ct in [(2.342,3.53,.46,16),(3.48,4.573,.323,13)]:
        h=hi-lo-.602*r
        steps=[(0.,.889),(.087,1.012),(.132,.993),(.179,.812),(.248,.696),(.364,.548),(.422,.521),(.478,.564),(.533,.435),(.61,.337),(.692,.309),(.76,.371),(.808,.475),(.876,.482),(.967,.393),(1.057,.327)]
        b.turn(0,0,[(lo+t*h,q*r)for t,q in steps],'stone',48)
        radial_flutes(b,[(lo+t*h,q*r)for t,q in steps[1:8]],14,.026,'light',.073)
        for t,q in [(.106,.988),(.461,.549),(.539,.458),(.807,.469)]:
            b.ring(0.,0.,lo+t*h,r*q,r*.061,'light',38,8)
        for j in range(6):
            k=len(b.v)
            for s in (-1,1):
                roll(b,[(.016*s,lo+.439*h),(.65*r*s,lo+.504*h),(.081*r*s,lo+.765*h),(.55*r*s,lo+.867*h)],-r*.336,.024,'ivory')
                pathcurl(b,.239*r*s,-r*.422,lo+.572*h,r*.188,s,'light',.468,-1.19,.204,1.21,26)
                A.leaf(b,0.,-r*.297,lo+.706*h,r*.538,r*.088,pi/2-s*.738,'light',bend=.43*s,lobes=3)
            b.xy_transform(k,tau*j/6)
        basin(b,hi,r,ct,True)
    # Pendant vase attached to the hinge of the scallop. A stone elbow runs
    # back into the shell and is hidden by the pierced, petalled base.
    b.pipe([(0.,.02,5.934),(0.,.39,5.952),(.0,.812,5.954),(.0,1.039,5.954)],.124,'stone',24)
    profile=[(5.114,.048),(5.133,.082),(5.183,.105),(5.224,.148),(5.255,.159),(5.299,.133),(5.333,.089),(5.422,.109),(5.497,.128),(5.567,.111),(5.603,.135),(5.671,.179),(5.788,.192),(5.853,.161),(5.916,.128),(5.937,.198),(5.997,.212),(6.041,.168)]
    b.turn(0,0,profile,'stone',46)
    radial_flutes(b,profile[9:16],9,.014,'light')
    for z,r,t,key in [(5.134,.083,.019,'gilt'),(5.253,.163,.019,'light'),(5.529,.127,.017,'edge'),(5.945,.203,.022,'light')]:
        b.ring(0,0,z,r,t,key,42,9)
    for j in range(8):
        k=len(b.v)
        A.leaf(b,0.,-.121,5.985,.239,.055,pi/2,'light',bend=.431,roll=1.11,lobes=3,ridge=True)
        A.leaf(b,0.,-.143,5.262,.147,.04,-pi/2,'ivory',bend=.231,roll=.361)
        b.xy_transform(k,j*tau/8)
    for s in (-1,1):
        pathcurl(b,s*.141,-.044,5.411,.101,s,'ivory',-.297,-1.22,.19,1.344)
        roll(b,[(s*.093,5.527),(s*.291,5.56),(s*.261,5.325),(s*.256,5.272)],-.056,.029,'stone')
    b.post(0,0,5.078,.041,.054,'bronze',n=19)
    b.ring(0,0,5.079,.039,.008,'gilt',21,7)
    cy=5.738
    ob=b.flush('叠水塔 · 莲盏、折腰座、倒悬宝瓶',WELL,(-NX,cy,0.),pi)
    C.copy(ob,WELL,'叠水塔 · 北龛',p=(NX,cy,0.),rot=pi)
    b=Batch();rng=random.Random(3571)
    anchors=[]
    cascade(b,5.09,4.539,0.,.021,-pi/2,rng,.038,anchors)
    for z1,z2,r1,r2,ct,tube in [(4.574,3.487,.293,.347,6,.022),(3.529,2.364,.427,.753,10,.023)]:
        for j in range(ct):
            a=tau*j/ct-pi/2
            cascade(b,z1,z2,r1,r2+rng.uniform(-.026,.023),a,rng,tube*rng.uniform(.87,1.12),anchors)
            b.bead(r1*cos(a),r1*sin(a),z1-.008,.039,'jet',rz=.026,n=11,m=7)
    ob=b.flush('叠水 · 中流与两层溢流、落珠和漪纹',WELL,(-NX,cy,0.),pi)
    C.copy(ob,WELL,'叠水 · 北龛',p=(NX,cy,0.),rot=pi)

    import numpy as np
    ob.shape_key_add(name='涌流原位',from_mix=False)
    v=np.asarray(b.v,dtype='f')
    z=v[:,2]
    strength=np.ones(len(z),dtype='f')
    # Anchor both the lip and the plunge point so the jet never detaches.
    for h in (2.364,2.424,3.487,3.529,4.539,4.574,5.09):
        strength*=np.clip(abs(z-h)*10.,0.,1.)
    a=np.arange(25)
    u=np.minimum(1.,np.minimum(a,24-a)/4.)
    for idx in anchors:
        strength[idx:idx+225]*=np.repeat(u*u*(3.-2.*u),9)
    for k,phase in enumerate([0.,pi/2]):
        key=ob.shape_key_add(name=('落水甲','落水乙')[k],from_mix=False)
        pos=v.copy()
        pos[:,0]+=.0043*strength*np.cos(z*11.4+v[:,1]*4.9+phase)
        pos[:,1]+=.0061*strength*np.sin(z*14.8+v[:,0]*3.3+phase)
        key.data.foreach_set('co',pos.ravel())
        key.slider_min=-1.
        for f in range(0,33,4):
            key.value=sin(tau*f/32+phase)
            key.keyframe_insert('value',frame=f+1)
    for layer in ob.data.shape_keys.animation_data.action.layers:
        for strip in layer.strips:
            for bag in strip.channelbags:
                for f in bag.fcurves:f.modifiers.new('CYCLES')
