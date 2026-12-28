"""Solid open gate shells and the applied stonework around their three real openings.
The two gates share a construction method, with different bays, heights, crowns and ornament.
"""
from math import *
import craft as C
from craft import Batch,res,ellipse,curve
from carver import *
def pair(obj,group,axis,depth,name):
    """Two finished elevations, sharing only the facing mesh."""
    obj.name=name+' · 西面'
    C.copy(obj,group,name+' · 东面',p=(0.,axis+depth*.5,0.),rot=pi)
    return obj
def put(b,s,group,name,bevel=0,both=True,shift=0.):
    o=b.flush(name,group,(0,s['axis']-s['depth']*.5+shift,0),bevel=bevel,segments=3,weighted=False)
    return pair(o,group,s['axis'],s['depth'],name)if both else o
def raised(b,x0,x1,lower,upper,face,depth,key='stone',segments=40):
    # A watertight section along X. Both profiles can follow different curves.
    rows=[]
    for i in range(segments+1):
        x=x0+(x1-x0)*i/segments
        a=lower(x)if callable(lower)else lower;h=upper(x)if callable(upper)else upper
        assert h>a
        rows.append([(x,face,a),(x,face+depth,a),(x,face+depth,h),(x,face,h)])
    b.skin(rows,key,False)
def cornice(b,x0,x1,prof,level,verge=0.,key='light',segments=64):
    # Seen from the east, (Y,Z) polygons have +X normal for CCW ordering.
    q=list(prof)
    if C.xzarea(q)<0:q.reverse()
    row=[]
    for j in range(segments+1):
        t=x0+(x1-x0)*j/segments
        h=level(t)if callable(level)else level
        row.append([(t,verge+y,h+z)for y,z in q])
    b.skin(row,key,False)
def openings(s):
    r=s['width']*.5;d=s['side']*.5;a=s['offset'];h=s['side_head'];cap=s['head']-r
    return r,d,a,h,cap
def body(s,group,half,head,side_depth=.0):
    # Four masonry piers and three separate headers, all on the same footing.
    r,d,a,h,spring=openings(s)
    b=Batch();u=s['depth'];Y=s['axis']
    for sign in (-1,1):
        for k,(l,m)in enumerate([(r,a-d),(a+d,half)]):
            p0,p1=sorted((sign*l,sign*m))
            raised(b,p0,p1,-.09,head,0,u,'stone',res(54,14)if callable(head)else 1)
            for z,rise,over,key in [(-.08,.246,.13,'foot'),(.158,.114,.091,'shadow'),(.269,.097,.14,'light'),(.354,.242,.044,'stone'),(.591,.063,.094,'light')]:
                b.box((p0+p1)*.5,u*.5,z+rise*.5,p1-p0+.016,u+over*2,rise,key)
        raised(b,a*sign-d,a*sign+d,h,head,0,u,'stone',res(32,12)if callable(head)else 1)
    # Circular soffit sampled by angle rather than by X, for smooth returns at the springings.
    n=res(128,45);row=[]
    for j in range(n+1):
        theta=pi*(1.-j/n)
        x=r*cos(theta);z=spring+r*sin(theta)
        high=head(x)if callable(head)else head
        row.append([(x,0,z),(x,u,z),(x,u,high),(x,0,high)])
    b.skin(row,'stone',False)
    o=b.flush('门身 · 四墩与三道通门',group,(0,Y-u*.5,0),bevel=.008,segments=2)
    o['中门净宽_m']=2*r;o['中门拱顶_m']=s['head'];o['次门净宽_m']=2*d;o['次门门头_m']=h
    k=Batch()
    for sign in (-1,1):
        for x in (r*sign,(a+d)*sign,(a-d)*sign):
            mid=(abs(x)==r)
            zmax=spring if mid else h
            # Door reveal block marks. These live in the shadow of the openings.
            for i in range(1,round(zmax/.51)):
                z=i*zmax/round(zmax/.51)
                k.box(x,u*.5,z,.009,u-.03,.008,'shadow')
            for i in range(1,4):
                y=u*i*.25
                k.box(x,y,zmax*.5,.008,.008,zmax-.076,'shadow')
    for i in range(1,13):
        a0=pi*i/13
        k.pipe([(r*cos(a0),j,spring+r*sin(a0))for j in [0,u]],.006,'shadow',6)
    for v in [.28,u*.5,u-.28]:
        k.pipe(arc(0,v,spring,r-.016,r-.016,0.,pi,res(72,24)),.035,'light',10)
        for sign in (-1,1):k.box(r*sign,v,spring*.5,.049,.06,spring,'light')
    k.flush('门洞内壁 · 分块与拱脚线',group,(0,Y-u*.5,0))
def voussoir(b,x,y,z,ri,ro,a0,a1,depth,key,n=9):
    # Annular wedge. Stones turn radially into the arch rather than overlapping cuboids.
    rows=[]
    for i in range(n+1):
        a=a0+(a1-a0)*i/n
        rows.append([(x+cos(a)*r,v,z+sin(a)*r)for r,v in [(ri,y),(ri,y+depth),(ro,y+depth),(ro,y)]])
    b.skin(rows,key,False,flip=True)
def centered(s,group,shallow=False):
    r,d,a,h,z=openings(s)
    b=Batch();p=Batch()
    for sign in (-1,1):
        x=(r+.227)*sign
        b.box(x,-.121,z*.5,.486,.285,z,'light',.022,3)
        b.box(x,-.269,z*.5,.321,.102,z-.46,'shadow',.015,2)
        # Cartouches on both vertical legs. A small boss joins the upper and lower vines.
        for v in (.29,.696):
            panel(p,x,-.31,z*v,.254,z*.342,'stone','ivory','honey',False)
            sprig(p,x,-.427,z*(v-.145),z*.292,.211,'ivory','honey',level=2)
        flower(p,x,-.403,z*.497,.151,'honey','ivory',7)
        b.square_profile(x,-.184,[(.015,.674,.55),(.13,.674,.55),(.214,.61,.49),(.505,.522,.45),(.586,.612,.502),(.65,.535,.416)],'light',.02,3)
        b.square_profile(x,-.132,[(z-.496,.531,.442),(z-.387,.552,.485),(z-.294,.577,.523),(z-.234,.699,.63),(z-.132,.611,.536),(z-.092,.719,.62),(z+.005,.741,.684)],'light',.028,3)
        b.box(x,-.401,z-.232,.704,.165,.044,'honey')
        b.box((r+.044)*sign,-.259,z*.495,.083,.195,z-.10,'ivory',.016,3)
    for i in range(17):
        a0=pi*i/17+.002;a1=pi*(i+1)/17-.002
        voussoir(b,0,-.257 if i!=8 else -.313,z,r-.003,r+.552,a0,a1,.342,'light'if i%2==0 else 'stone',res(9,4))
        a=(a0+a1)/2
        if i!=8:
            x=(r+.303)*cos(a);h=z+(r+.303)*sin(a)
            leaf(p,x-.116*cos(a),-.327,h-.116*sin(a),.264,.082,a,'honey'if i%4==0 else 'ivory',-.39,.5,2)
            p.bead(x-.117*cos(a),-.354,h-.117*sin(a),.047,'aqua',n=13,m=8)
    for rr,yy,th,key in [(r+.012,-.275,.038,'ivory'),(r+.072,-.266,.031,'bronze'),(r+.132,-.286,.052,'light'),(r+.48,-.263,.054,'light'),(r+.555,-.236,.061,'ivory')]:
        p.pipe(arc(0,yy,z,rr,rr,0.,pi,res(121,36)),th,key,12)
    p.front([(-.153,z+r-.093),(.153,z+r-.093),(.315,z+r+.621),(-.315,z+r+.621)],-.364,.302,'light')
    flower(p,0,-.388,z+r+.192,.163,'ivory','gold',8)
    for d in (-1,1):
        xx=d*.59;zz=z+r+.531
        scroll(p,xx,-.338,zz,.247,d,'light',-.29,1.19,.154,.844)
        leaf(p,d*.068,-.413,z+r+.401,.528,.098,atan2(.267,.42*d),'ivory',d*.7,.48,3,True)
    put(b,s,group,'中券 · 放射券石与起脚',.005)
    put(p,s,group,'中券 · 拱线和花叶',.0)
def side_doors(s,group,kind):
    w=s['side'];d=w*.5;pos=s['offset'];H=s['side_head']
    b=Batch();p=Batch()
    for sign in (-1,1):
        x=sign*pos
        for shift,depth,key,width in [(.42,.126,'shadow',.215),(.355,.218,'light',.147),(.224,.237,'stone',.158),(.12,.251,'honey',.044),(.068,.315,'light',.124)]:
            stair_frame(b,x,0.,(H+shift)*.5,w+shift*2,H+shift,width,key,depth,False,.014)
        for q in (-1,1):
            xx=x+q*(d+.451)
            b.box(xx,-.099,H*.522,.172,.231,H*1.042,'stone')
            if kind=='W':
                for i in range(38):
                    p.bead(x+q*(d+.244),-.269,.182+i*(H-.128)/37,.038,'ivory',n=12,m=7)
            else:
                p.pipe([(x+q*(d+.245),-.277,.244),(x+q*(d+.245),-.277,H+.165)],.034,'ivory',10)
            b.box(x+q*(d+.288),-.21,.295,.605,.445,.59,'light',.016,3)
            b.box(x+q*(d+.288),-.174,.586,.639,.417,.112,'stone')
            scroll(p,xx,-.242,H-.01,.176,q,'ivory',.092,1.52,.157,1.36)
            leaf(p,xx,-.203,H-.623,.506,.088,pi*.5,'light',q*.774,lobes=4)
        if kind=='W':
            for j in range(17):p.bead(x+(j-8)*.134,-.278,H+.224,.038,'ivory',n=13,m=8)
        # A projecting lintel and an indented band below the shell.
        for z,w0,depth,hh,key in [(H+.426,w+1.17,.24,.112,'light'),(H+.536,w+1.18,.232,.2,'aqua'if kind=='W'else'ivory'),(H+.713,w+1.354,.311,.131,'light'),(H+.827,w+1.505,.394,.112,'ivory')]:
            b.box(x,-depth*.452,z,w0,depth,hh,key,.019,3)
        for j in range(-5,6):p.bead(x+.243*j,-.243,H+.538,.056,'ivory'if j%2 else'honey',ry=.047,rz=.077,n=14,m=9)
        z0=H+.892
        shell(p,x,-.234,z0+.181,.916 if kind=='W'else .807,'ivory','light','honey',11,'blue')
        for q in [-1,1]:
            cord(p,[(x+.047*q,-.376,z0+.086),(x+.288*q,-.412,z0+.688),
                (x+1.35*q,-.36,z0-.23),(x+1.458*q,-.351,z0+.74)],.11,'light',21,.049,13)
            scroll(p,x+q*.511,-.408,z0+.244,.233,q,'ivory',.423,1.721,.142)
            leaf(p,x+q*.862,-.27,z0+.124,.557,.128,atan2(.188,.465*q),'honey',q*.71,0.,4,True)
            flower(p,x+q*1.456,-.356,z0+.74,.111,'ivory','gold',6)
    put(b,s,group,'次门 · 叠框与额枋',.005)
    put(p,s,group,'次门 · 双贝与卷草',0.)
def inner_screen(group,axis,width=5.2,half=31.15,hedge=False):
    """Wall with a central break and lower service openings near both ends."""
    a=Batch();top=2.732 if hedge else 3.048
    for d in (-1,1):
        for i,j in [(width*.5,half-4.28),(half-2.41,half)]:
            x=(i+j)*.5*d
            a.box(x,0,(top-.1)*.5,j-i,.597,top+.1,'plaster')
            a.box(x,0,.178,j-i,.716,.424,'foot')
            a.box(x,0,.381,j-i,.769,.08,'light')
            a.box(x,0,top-.062,j-i,.794,.136,'stone')
            a.box(x,0,top+.042,j-i,.878,.101,'blue')
            # A pitched cap, with real front and back returns.
            cornice(a,min(i*d,j*d),max(i*d,j*d),[(-.42,.074),(-.453,.15),(0,.333),(.453,.15),(.42,.074)],top,key='tile',segments=1)
        x=d*(half-3.345)
        a.box(x,0,top-.11,1.98,.725,.22,'stone')
        a.box(x,0,top+.082,2.07,.862,.152,'tile')
    a.flush('夹墙 · 中门及南北便门',group,p=(0,axis,0),bevel=.012)
    if hedge:
        t=Batch()
        for d in (-1,1):
            x=d*(width*.5+.307);base_pilaster(t,x,.318,.0,.672,top+.387,.89,'stone','light','stone',False)
            t.box(x,.012,top+.347,1.095,1.03,.119,'light',.028,3)
            for j in range(5):
                q=.941+j*.411
                t.box(x,-.446,q,.712,.129,.384,'ivory',.023,2)
                t.front([(x-.266,q),(x,q-.121),(x+.266,q),(x,q+.121)],-.553,.065,'aqua')
                t.bead(x,-.557,q,.047,'honey',n=12,m=7)
            bouquet(t,x,.014,top+.411,1.18,'blue','honey','ivory',True)
        t.flush('门柱 · 迭花方枋和宝瓶',group,(0,axis,0),bevel=.006,weighted=False)