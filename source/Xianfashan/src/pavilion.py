"""Eight-sided hilltop pavilion. Cardinal through openings, four solid diagonal faces, two radiating roofs."""
import math,random
from math import *
import craft as C
from craft import Batch,curve,circle,ellipse,res
from carver import *
from layout import PAV
F=PAV['floor'];AP=PAV['flats']/2;T=tan(pi/8);CO=cos(pi/8);I=2.48
MAIN='03　山巅 · 双檐八角亭'
BASE='亭一　台基与室内'
WALL='亭二　四门四壁'
LEAD='亭三　山花和角柱'
ROOF='亭四　曲面筒瓦与脊饰'
CROWN='亭五　收顶花冠'
def radial(proto,coll,count,start=0.,row_name=''):
    if row_name:proto.name=row_name+' 01'
    proto.rotation_euler[2]=start
    for j in range(1,count):
        C.copy(proto,coll,(row_name or proto.name)+' '+format(j+1,'02d'),rot=start+tau*j/count)
def octagon(r):return [(r/CO*cos((k+.5)*pi/4),r/CO*sin((k+.5)*pi/4))for k in range(8)]
def eight(b,z,r,h,key):
    b.turn(0.,0.,[(z,r/CO),(z+h,r/CO)],key,8,pi/8,False)
def band(b,L,key,offset=F):
    b.turn(0,0,[(offset+a,r/CO)for a,r in L],key,8,pi/8,False)
def octclip(poly,ap):
    for k in range(8):
        a=k*pi*.25;nx,ny=cos(a),sin(a)
        result=[]
        for p,q in zip(poly,poly[1:]+poly[:1]):
            a0=p[0]*nx+p[1]*ny-ap;a1=q[0]*nx+q[1]*ny-ap
            if a0<=0:result.append(p)
            if (a0<0<a1)or(a1<0<a0):
                t=a0/(a0-a1);result.append((p[0]+(q[0]-p[0])*t,p[1]+(q[1]-p[1])*t))
        poly=result
    return poly
def platform():
    b=Batch()
    for k,(z,r,c)in enumerate([(7.95,3.78,'foot'),(8.145,3.5,'stone'),(8.305,3.204,'light')]):
        top=8.16+.16*k
        eight(b,z,r,top-z-.021,c)
        band(b,[(top-.049,r-.02),(top-.028,r+.027),(top-.008,r+.024),(top,r+.013)],'light',0.)
    b.flush('八方叠涩 · 三级踏跺',BASE,bevel=.009)
    # Separate slabs and radial joint lines. These do not continue through the sill.
    b=Batch();H=Batch()
    for z,r1,r2,div in [(8.16,3.516,3.78,8),(8.32,3.22,3.50,8),(8.48,2.935,3.2,8)]:
        for j in range(1,div):
            k=2*j/div-1
            H.pipe([(k*T*r1,-r1,z+.001),(k*T*r2,-r2,z+.001)],.0033,'shadow',6)
    radial(H.flush('踏面 · 放射拼缝',BASE),BASE,8,row_name='须弥座拼缝')
    eight(b,F-.012,2.54,.025,'joint')
    pitch=.381
    for i in range(-7,7):
        for j in range(-7,7):
            x=(i+.5)*pitch;y=(j+.5)*pitch;t=pitch*.5-.0038
            q=octclip([(x-t,y-t),(x+t,y-t),(x+t,y+t),(x-t,y+t)],2.49)
            if len(q)>=3 and abs(C.xzarea(q))>.0007:
                b.plan(q,F+.009,.019,'foot'if (i+j)%2 else 'light')
    b.flush('室内 · 青白相间方砖',BASE,bevel=.003,segments=2)
    # A coffered ceiling with a central boss and radial ribs, fully modelled from below.
    q=Batch()
    eight(q,F+3.41,I+.12,.118,'wood')
    for a,r,h,c in [(3.21,2.5,.08,'wood'),(3.19,1.91,.043,'bronze'),(3.155,1.795,.048,'ink'),(3.115,1.0,.058,'honey'),(3.042,.81,.081,'jade')]:
        eight(q,F+a,r,h,c)
    for i in range(8):
        a=(i+.5)*pi*.25
        q.pipe([(r*cos(a),r*sin(a),F+z)for r,z in [(.92,3.066),(1.8,3.122),(2.68,3.178)]],.046,'gold',13)
    for i in range(16):
        a=tau*i/16;u=len(q.v)
        q.bead(.43,0,F+3.044,.334,'ivory'if i%2 else 'honey',ry=.083,rz=.098,n=22,m=10,tilt=.074)
        q.xy_transform(u,a)
    q.bead(0,0,F+2.996,.201,'gold',rz=.15,n=40,m=17)
    q.flush('仰视 · 八角藻井与垂珠',BASE,bevel=.003,weighted=False)
def panel_mass(opening):
    b=Batch();A=AP*T;B=I*T
    if opening:
        h=PAV['door_h'];d=PAV['door']*.5
        for sign in (-1,1):
            b.plan([(d*sign,-AP),(A*sign,-AP),(B*sign,-I),(d*sign,-I)],F,h,'stone')
        b.plan([(-A,-AP),(A,-AP),(B,-I),(-B,-I)],F+h,3.475-h,'stone')
        for s in (-1,1):
            b.box(s*(d+.035),-(AP+I)*.5,F+1.335,.08,AP-I+.035,2.67,'light')
        # Jamb rebates and faceted thresholds on both sides of the opening.
        b.box(0,-(AP+I)*.5,F+.021,1.635,AP-I+.021,.047,'foot')
        b.box(0,-(AP+I)*.5,F+h-.015,1.635,AP-I+.021,.064,'light')
    else:
        b.plan([(-A,-AP),(A,-AP),(B,-I),(-B,-I)],F,3.475,'plaster')
        b.plan([(-(A+.027),-AP-.041),((A+.027),-AP-.041),(B,-I+.03),(-B,-I+.03)],F,.177,'foot')
    return b
def elevations():
    for door in (True,False):
        start=0. if door else pi/4
        name='东西南北券口'if door else'斜面实墙'
        radial(panel_mass(door).flush(name,WALL,bevel=.009),WALL,4,start,name)
        p=Batch()
        if door:
            for i,(w,h,d,th,m)in enumerate([(2.046,2.94,.068,.087,'light'),(1.924,2.831,.103,.087,'stone'),(1.805,2.737,.123,.047,'honey'),(1.747,2.7,.141,.066,'light')]):
                stair_frame(p,0,-AP-.005,F+h/2,w,h,th,m,d,False)
            for sign in (-1,1):
                for j in range(27):
                    z=F+.165+j*.096
                    p.bead(sign*.916,-AP-.124,z,.027,'ivory',n=12,m=8)
            for j in range(-9,10):p.bead(.096*j,-AP-.119,F+2.787,.026,'ivory',n=12,m=7)
            # Back frame is narrower to keep a genuine line of sight through each opening.
            for d in (-1,1):
                p.box(.892*d,-I+.047,F+1.389,.139,.098,2.778,'shadow')
                p.box(.859*d,-I+.102,F+1.333,.043,.034,2.666,'bronze')
            p.box(0,-I+.043,F+2.714,1.765,.103,.167,'shadow')
            p.box(0,-I+.107,F+2.655,1.762,.036,.044,'bronze')
        else:
            panel(p,0,-AP-.008,F+1.61,1.86,2.596,'aqua','light','honey',False)
            panel(p,0,-AP-.105,F+1.61,1.39,2.16,'ink','ivory','bronze',False)
            for d in [-1,1]:
                for s in [-1,1]:
                    leaf(p,d*.065,-AP-.232,F+1.611+s*.12,.702,.084,atan2(.6*s,.31*d),'jade',bend=d*1.94,roll=.39,lobes=3,ridge=True)
                    scroll(p,.359*d,-AP-.232,F+1.61+s*.598,.204,d,'honey',-.13,1.13,.109,1.,0. if s==1 else pi)
            for d in (-1,1):
                for q in (-1,1):
                    cx=.464*d;zz=F+1.61+q*.768
                    scroll(p,cx,-AP-.216,zz,.14,d,'ivory',.1,1.46,.089,1.07,0 if q==1 else pi)
                    cord(p,[(0,-AP-.236,F+1.61+q*.808),(.129*d,-AP-.237,F+1.61+q*1.025),
                        (.42*d,-AP-.238,F+1.61+q*.955),(cx,-AP-.238,zz+.08*q)],.0156,'honey',14,.013)
            p.pipe(ellipse(0,-AP-.197,F+1.61,.428,.455,res(48,24)),.024,'gold',9,True)
            flower(p,0,-AP-.253,F+1.61,.36,'ivory','honey',8)
            t=len(p.v)
            panel(p,0,I,F+1.473,1.51,2.218,'shadow','stone','bronze',True)
            p.xy_transform(t,pi)
        radial(p.flush(name+' · 雕花嵌边',WALL,bevel=.0029,segments=2,weighted=False),WALL,4,start,name+' · 嵌边')
    b=Batch()
    base_pilaster(b,0,-AP/CO+.075,F+.005,.382,3.323,.308,'stone','light','stone',False)
    sprig(b,0,-AP/CO-.311,F+2.07,.634,.233,'ivory','gold',level=2)
    radial(b.flush('八方角柱',LEAD,bevel=.0037,weighted=False),LEAD,8,pi/8,'折角石柱')
    # The shallow segmental reveal is above the rectangular outer casing.
    h=PAV['door_h'];r=PAV['door']*.5
    b=Batch()
    cap=F+h+.27
    # The inner arch is a relief high over the passage and never closes the rectangular opening.
    for j in range(11):
        a0=-1+j*2/11+.006;a1=-1+(j+1)*2/11-.006
        b.front([(r*a,F+h+.016+.165*(1-a*a))for a in [a0,a1]]+[(r*a,cap)for a in [a1,a0]],-I-.004,.067,'light'if j!=5 else'honey')
    radial(b.flush('门楣内侧 · 浅券石',WALL,bevel=.003),WALL,4,row_name='内圈浅券')
    q=Batch()
    band(q,[(3.18,2.881),(3.285,2.974),(3.34,3.021),(3.414,3.03),(3.48,2.988),(3.83,2.97),(3.92,3.025),(3.967,3.105),(4.183,3.144),(4.31,3.307),(4.369,3.311)],'stone')
    for z,r,h,m in [(3.303,3.06,.043,'shadow'),(3.41,3.08,.052,'light'),(3.61,2.999,.17,'blue'),(3.886,3.103,.052,'honey'),(4.07,3.207,.05,'light'),(4.197,3.284,.041,'ink'),(4.307,3.355,.072,'ivory')]:
        eight(q,F+z,r,h,m)
    q.flush('檐枋 · 叠线与釉板',LEAD,bevel=.007)
def pediments():
    p=Batch()
    z=F+3.171;y=-3.32
    p.front([(-1.38,z),(1.38,z),(0,z+1.028)],y,.586,'light')
    p.front([(-1.124,z+.1),(1.124,z+.1),(0,z+.894)],y-.021,.042,'aqua')
    p.front([(-.947,z+.145),(.947,z+.145),(0,z+.804)],y-.052,.045,'ink')
    for d in (-1,1):
        a0=d*1.395
        p.front([(a0,z-.022),(0,z+1.006),(0,z+1.138),(a0,z+.11)],y-.102,.47,'light')
        p.pipe([(a0,y-.124,z+.048),(0,y-.124,z+1.071)],.029,'ivory',12)
        p.pipe([(d*1.15,y-.086,z+.092),(0,y-.086,z+.918)],.017,'honey',10)
        scroll(p,.417*d,y-.115,z+.279,.153,d,'ivory',-.38,1.12,.137,1.202)
        leaf(p,.474*d,y-.128,z+.234,.364,.065,atan2(-.097,.298*d),'honey',bend=-.73,lobes=3)
        leaf(p,.164*d,y-.158,z+.449,.21,.067,atan2(.09,.226*d),'ivory',bend=.67,ridge=True)
        cord(p,[(.044*d,y-.163,z+.338),(.124*d,y-.22,z+.147),(.024*d,y-.176,z-.03),(.269*d,y-.148,z-.058)],.035,'light',15,.061)
        scroll(p,.29*d,y-.176,z-.008,.086,d,'light',-.28,1.12,.21)
    # Plate XVIII has a shield in the pediment, framed by two curved leaves. Keep the
    # shield independent of the relief on the diagonal walls of the octagon.
    edge=[(.0,.191),(.066,.222),(.129,.28),(.195,.371),(.188,.458),(.142,.523),(.135,.607),
          (.071,.652),(.038,.703),(.0,.716)]
    boundary=edge+[(-x,t)for x,t in reversed(edge[1:-1])]
    for scale,front,thick,color in [(1.258,.124,.104,'bronze'),(1.133,.152,.059,'ivory'),(.95,.178,.061,'aqua')]:
        p.front([(x*scale,z+.436+(h-.436)*scale)for x,h in boundary],y-front,thick,color)
    p.bead(0,y-.178,z+.426,.163,'blue',ry=.061,rz=.207,n=39,m=22)
    flower(p,0,y-.239,z+.434,.098,'ivory','honey',7)
    p.bead(0,y-.19,z+.672,.053,'honey',ry=.057,rz=.062,n=23,m=11)
    for d in (-1,1):
        cord(p,[(0.,y-.126,z+.722),(.072*d,y-.164,z+.785),(.164*d,y-.146,z+.619),(.282*d,y-.158,z+.604),
              (.42*d,y-.162,z+.552),(.348*d,y-.181,z+.298),(.129*d,y-.182,z+.263)],.023,'ivory',19,.044)
        leaf(p,.158*d,y-.165,z+.264,.298,.073,atan2(.239,.114*d),'honey',-d*.53,.036,4,True)
        leaf(p,.348*d,y-.112,z+.561,.286,.058,atan2(-.251,.154*d),'ivory',d*.651,.078,3,True)
        leaf(p,.375*d,y-.118,z+.53,.352,.052,atan2(-.197,.288*d),'ivory',d*.474,.151,3,True)
        p.bead(.137*d,y-.186,z+.19,.051,'ivory',ry=.062,rz=.046,n=20,m=11)
    p.box(0,y+.021,z-.002,2.794,.22,.102,'light')
    radial(p.flush('三角山花',LEAD,bevel=.004,segments=2,weighted=False),LEAD,4,row_name='四向山花')
    b=Batch()
    for x in [-.9,-.45,0,.45,.9]:
        flower(b,x,-3.05,F+3.689,.126,'ivory','honey',7)
    radial(b.flush('槛墙上枋 · 花钉',LEAD),LEAD,4,pi/4,'侧枋花钉')
def smooth_roof(t,upper):
    if upper:
        ap=1.295-.739*t
        h=7.507+1.512*(.115*t+.885*t**2.095)
        return ap,h
    ap=3.387-2.406*t
    h=4.392+2.544*(.108*t+.892*t**2.68)
    return ap,h
def roof_point(t,lane,upper=False,raise_h=0):
    # lane runs -1..1 between two arrises. The corners turn up along each hip.
    a,z=smooth_roof(t,upper)
    up=(.099 if upper else .215)*abs(lane)**2.95*(1-t)**1.75
    return (a*T*lane,-a,F+z+up+raise_h)
def roof(upper):
    shell_key='blue'if upper else 'tile'
    s=Batch();q=Batch();joints=Batch()
    width=10 if upper else 20;count=res(26 if upper else 47,18)
    n=res(24,8)
    rows=[]
    for j in range(count+1):
        t=j/count
        top=[roof_point(t,-1.+2*k/n,upper)for k in range(n+1)]
        rows.append(top+[(x,y,z-.126)for x,y,z in top[::-1]])
    # Section advances in +Y. The first edge of the profile goes right on top.
    s.skin(rows,shell_key,True)
    # A solid rising fascia closes the wedge below every upturned hip.
    ab=1.259 if upper else 3.324; low=F+(7.39 if upper else 4.25)
    row=[]
    for i in range(n+1):
        u=2*i/n-1
        x,y,z=roof_point(.01,u,upper)
        row.append([(ab*T*u,-ab,low),(ab*T*u,-ab,z-.043),((ab-.28)*T*u,-ab+.28,z+.019),((ab-.28)*T*u,-ab+.28,low)])
    s.skin(row,'blue'if upper else 'ink',False,flip=True)
    # A bead under the glaze and angled soffit struts give the roof a readable thickness.
    if not upper:
        for k in range(9):
            lane=(k-4)/4.16
            v,w,h=roof_point(.025,lane,False)
            q.pipe([(3.113*T*lane,-3.112,F+4.078),(3.323*T*lane,-3.331,h-.113)],.031,'ivory',10)
            q.bead(3.335*T*lane,-3.34,h-.102,.043,'gold',ry=.033,rz=.046,n=15,m=9)
    from tiles import ridges
    ridges(q,joints,upper,width,roof_point)
    for j in range(3):
        edge=[roof_point(.003,-1.+2*k/n,upper,-.023-.042*j)for k in range(n+1)]
        q.pipe(edge,.0235 if j!=1 else .033,'ivory'if j==1 else'honey',12)
    label='上檐'if upper else '下檐'
    radial(s.flush(label+' · 筒瓦底',ROOF),ROOF,8,row_name=label+'弧面')
    radial(q.flush(label+' · 瓦垄',ROOF),ROOF,8,row_name=label+'瓦垄与滴水')
    if joints.f:radial(joints.flush(label+' · 瓦缝',ROOF),ROOF,8,row_name=label+'搭缝')
    from acroteria import upper_trim,sculpture
    r,z=smooth_roof(0.,upper)
    if upper:upper_trim(r/CO,z+F+.099,ROOF,radial)
    else:sculpture(r/CO,z+F+.215,ROOF,radial)
def spire():
    b=Batch()
    band(b,[(6.786,1.02),(6.92,1.04),(7.012,1.115),(7.084,1.162),(7.28,1.12),(7.345,1.235),(7.401,1.274),(7.517,1.279)],'light')
    for a,r,h,m in [(6.994,1.137,.062,'honey'),(7.109,1.181,.165,'aqua'),(7.345,1.257,.057,'ivory'),(7.404,1.306,.049,'honey')]:
        eight(b,F+a,r,h,m)
    band(b,[(8.8,.51),(8.97,.552),(9.01,.618),(9.081,.611),(9.158,.522),(9.448,.512),(9.559,.613),(9.603,.622),(9.651,.582)],'stone')
    eight(b,F+9.134,.559,.275,'blue')
    eight(b,F+9.469,.603,.063,'honey')
    band(b,[(9.592,.745),(9.626,.838),(9.705,.81),(9.764,.629),(9.92,.279),(10.005,.18)],'tile')
    eight(b,F+9.575,.84,.083,'honey')
    b.flush('天青束腰 · 双层檐座',CROWN,bevel=.005)
    b=Batch()
    for x in (-.3,0.,.3):flower(b,x,-1.191,F+7.191,.083,'ivory','gold',6)
    sprig(b,0,-.586,F+9.137,.252,.275,'ivory','gold',level=1)
    b.pipe([roof_point(t/31,0,True,.045)for t in range(32)],.027,'ivory',9)
    for sign in (-1,1):
        b.pipe([(.348*sign,-.833,F+9.629),(.351*sign,-.85,F+9.451)],.009,'gold',7)
        b.bead(.351*sign,-.85,F+9.423,.032,'gold',rz=.046,n=17,m=9)
    radial(b.flush('屋刹 · 釉花与角铃',CROWN),CROWN,8,row_name='刹座花带与檐铃')
    b=Batch()
    b.turn(0,0,[(F+z,r)for z,r in [(9.929,.224),(10.016,.25),(10.053,.29),(10.098,.3),(10.151,.22),(10.208,.213),(10.294,.259),(10.376,.256),(10.474,.182),(10.531,.084),(10.616,.076)]],'gold',56)
    b.bead(0,0,F+10.72,.155,'gold',rz=.16,n=46,m=24)
    for j in range(12):
        a=j*tau/12;v=len(b.v)
        leaf(b,0,-.246,F+10.103,.272,.064,pi/2,'honey',bend=.24,roll=.64)
        b.xy_transform(v,a)
    b.flush('宝顶 · 仰莲托金珠',CROWN)
def caisson():
    """Carving read from below. Build one real bay, then repeat it at every octagonal turn."""
    b=Batch()
    # Fit a thin, hollow moulding underneath each octagonal step.
    for r,z,wd,h,key in [(2.391,3.206,.063,.067,'ink'),(2.296,3.21,.044,.056,'honey'),(2.056,3.21,.036,.033,'gold'),
                 (1.925,3.186,.07,.049,'wood'),(1.831,3.189,.035,.038,'gold'),(1.767,3.153,.031,.052,'aqua'),
                 (1.69,3.153,.017,.039,'ivory'),(1.088,3.156,.029,.033,'bronze'),(1.016,3.11,.038,.046,'blue'),
                 (.94,3.115,.022,.037,'gold'),(.824,3.046,.034,.049,'honey')]:
        profile=[(z+.017,r-wd),(z-.31*h,r-wd),(z-.66*h,r-.82*wd),(z-h,r-.3*wd),
             (z-h,r+.39*wd),(z-.86*h,r+.75*wd),(z-.53*h,r+wd),(z+.014,r+wd)]
        b.turn(0.,0.,[(F+a,u/CO)for a,u in profile],key,8,pi/8,False,annulus=True)
    for rad,section,z,key in [(.752,.016,3.042,'gold'),(.682,.009,3.041,'ivory'),(.196,.023,2.954,'bronze'),(.124,.015,2.866,'gold')]:
        b.ring(0,0,F+z,rad,section,key,96,12)
    # The existing central boss interlocks with this short pendant. Its toe hangs below the gilt collar.
    b.turn(0,0,[(F+2.756,.013),(F+2.773,.043),(F+2.825,.077),(F+2.851,.069),(F+2.89,.088),(F+2.966,.106)],'aqua',56)
    b.ring(0,0,F+2.835,.074,.013,'gold',51,9)
    b.flush('藻井 · 套线与垂珠铜座',BASE,bevel=.0024,segments=2,weighted=False)
    b=Batch()
    # Drop the front-facing relief into the ceiling plane with local +Z pointing radially out.
    def invert(n,z):
        for j in range(n,len(b.v)):
            x,y,h=b.v[j];b.v[j]=(x,-h,F+z+y)
    # A diagonal lozenge and a small pendant flower in each spandrel.
    ctr=1.388
    for size,z,thick,key in [(1.,3.147,.057,'bronze'),(.908,3.131,.053,'jade'),(.711,3.125,.047,'blue')]:
        b.plan([(0.,-ctr-.282*size),(.32*size,-ctr),(.0,-ctr+.278*size),(-.32*size,-ctr)],F+z,thick,key)
    n=len(b.v)
    flower(b,0.,-.013,ctr,.167,'ivory','gold',8,.19)
    invert(n,3.126)
    n=len(b.v)
    for d in (-1,1):
        scroll(b,d*.327,-.016,ctr+.081,.148,d,'honey',-.29,1.24,.085,.91,.041)
        leaf(b,d*.218,-.013,ctr-.072,.287,.061,atan2(.14,d*.264),'aqua',-.54*d,.339,3,True)
        leaf(b,d*.223,-.014,ctr-.069,.252,.045,atan2(-.061,d*.274),'ivory',.626*d,.108,2,True)
        cord(b,[(.022*d,0.,1.616),(.159*d,-.032,1.553),(.347*d,-.023,1.696),(.529*d,-.018,1.47)],.018,'gold',14,.0086)
    invert(n,3.157)
    # Gilded pinheads, under-eave blocks and a blue-green register around the perimeter.
    for i in range(11):
        q=(i-5)/5
        b.bead(.666*q,-1.73,F+3.124,.029,'honey',ry=.021,rz=.032,n=12,m=8)
        b.bead(.309*q,-.878,F+3.098,.023,'ivory',rz=.025,n=12,m=7)
        b.box(.166*q*5,-2.202,F+3.166,.112,.137,.11,'wood',.017,2)
        b.box(.166*q*5,-2.202,F+3.116,.094,.117,.035,'blue',.012,2)
        b.bead(.166*q*5,-2.198,F+3.088,.027,'gold',n=10,m=6)
    for i in range(21):
        p=(i-10)*.077
        b.bead(p,-1.983,F+3.196,.024,'ivory',rz=.026,n=12,m=8)
    # Perimeter droppers are kept clear of all four door openings.
    b.box(0.,-2.414,F+3.083,1.995,.159,.257,'wood')
    for z,h,dep,key in [(2.931,.056,.18,'bronze'),(2.987,.043,.19,'honey'),(3.053,.088,.176,'ink'),(3.121,.047,.198,'ivory')]:
        b.box(0.,-2.417,F+z,1.998,dep,h,key)
    b.box(.962,-2.312,F+2.969,.108,.19,.269,'wood',.022,3)
    b.bead(.962,-2.287,F+2.845,.079,'honey',ry=.075,rz=.114,n=20,m=10)
    p=b.flush('藻井 · 花心扇面',BASE,bevel=.0016,segments=2,weighted=False)
    radial(p,BASE,8,row_name='藻井 · 花心和串珠')
def reflected_light():
    # Hidden area emitter approximates floor bounce lost with short diffuse paths.
    import bpy
    source=bpy.data.lights.new('亭内反射补光 · 地坪漫反射','AREA')
    source.shape='DISK';source.size=3.548;source.energy=45.89
    source.color=(1.,.799,.592)
    obj=bpy.data.objects.new('八角亭 · 仰视藻井补光',source);C.layer('光　云天与太阳').objects.link(obj)
    obj.location=(.07,-.297,F+.11);obj.rotation_euler=(pi,.0,-.027)
    obj.visible_glossy=False;obj.visible_transmission=False
    obj['用途']='模拟地砖反射，补偿低反弹次数对室内画面的影响。可单独关闭。'
def build():
    for name in (BASE,WALL,LEAD,ROOF,CROWN):C.layer(name,MAIN)
    platform();elevations();pediments();roof(False);roof(True);spire();caisson();reflected_light()