"""Plate XIX, the curving east gate. A horizontal sweep holds the two pavilions and projecting end bays."""
from math import *
import random
import craft as C
from layout import E_GATE as S,SECOND,NORTH,EAST
from craft import Batch,res,curve,ellipse,circle
from gatecraft import *
MAIN='04　东门 · 螺蛳牌楼'
FRAME='东一　三门券身'
COLUMNS='东二　起伏檐枋与束柱'
BLOOM='东三　壁泉花树'
CROWN='东四　双盔与华盖'
WING='东五　转角翼楼'
SCREEN='东六　门前夹墙'
Y=EAST-S['depth']*.5
def level(x):
    keys=[(0.,9.67),(.27,9.608),(1.682,8.958),(3.653,8.138),(4.93,8.119),(6.697,8.618),(7.57,8.677),(9.237,8.32),(10.297,8.174),(11.1,8.106)]
    x=abs(x)
    if x>=keys[-1][0]:return keys[-1][1]
    for i in range(len(keys)-1):
        a,h=keys[i];b,k=keys[i+1]
        if a<=x<=b:
            q=keys[max(0,i-1)];r=keys[min(len(keys)-1,i+2)]
            ta=(k-q[1])/(b-q[0])if i else 0.;tb=(r[1]-h)/(r[0]-a)
            if (k-h)*(h-q[1])<0:ta=0.
            if (r[1]-k)*(k-h)<0:tb=0.
            t=(x-a)/(b-a);p=t*t
            return (2*t-3)*p*(h-k)+h+((t-2)*t+1)*t*(b-a)*ta+(t-1)*p*(b-a)*tb
def express():
    b=Batch();limit=10.626
    template=[(.091,-.966),(-.097,-.951),(-.109,-.801),(-.185,-.768),(-.194,-.645),(-.157,-.581),(-.17,-.387),(-.224,-.354),(-.289,-.234),(-.358,-.208),(-.431,-.104),(-.462,-.052),(-.48,.06),(.156,.06)]
    cornice(b,-limit,limit,template,level,key='light',segments=res(236,96))
    for z,y,h,depth,m in [(-.938,-.158,.062,.13,'ivory'),(-.847,-.196,.029,.174,'honey'),(-.684,-.229,.066,.18,'light'),
            (-.547,-.2,.137,.133,'shadow'),(-.385,-.247,.055,.129,'ivory'),(-.236,-.351,.045,.147,'bronze'),(-.106,-.464,.073,.138,'light'),(.038,-.51,.075,.184,'ivory')]:
        cornice(b,-limit-.012,limit+.012,[(0.,z),(0.,z+h),(depth,z+h),(depth,z)],level,y,m,res(192,92))
    put(b,S,COLUMNS,'三段曲线叠檐',.004)
    b=Batch()
    raised(b,-10.593,10.593,lambda x:level(x)-.028,lambda x:level(x)+.129,0,S['depth']+.634,'light',res(211,88))
    b.flush('门楼背脊 · 顶石',COLUMNS,(0,Y-.318,.0),bevel=.019)
    b=Batch();p=Batch()
    for sign in (-1,1):
        for j,off in enumerate((4.052,9.852)):
            x=off*sign;H=level(x)
            b.box(x,-.138,.315,1.22,1.399,.666,'foot',.052,4)
            b.box(x,-.197,.653,1.264,1.36,.19,'light',.042,3)
            turned_column(p,x,-.264,.733,.357,H-1.611,'shadow','stone','light','honey')
            b.square_profile(x,-.244,[(H-.988,1.232,1.18),(H-.752,1.34,1.203),(H-.625,1.46,1.349),
                          (H-.4,1.338,1.277),(H-.23,1.597,1.391),(H-.151,1.751,1.494),(H+.096,1.814,1.543)],'light',.034,3)
            b.box(x,-.262,H-.382,1.561,1.434,.076,'aqua')
            b.box(x,-.262,H-.187,1.754,1.499,.07,'honey')
            b.box(x,-.262,H+.136,1.913,1.562,.112,'ivory')
    put(b,S,COLUMNS,'曲檐 · 突出墩头',.011)
    put(p,S,COLUMNS,'四柱 · 仰叶柱头与升线',.002)
    b=Batch()
    for x in (-2.67,2.67):
        for s in [-1,1]:
            scroll(b,x+s*.172,-.339,6.803,.186,s,'light',-.274,1.25,.118,1.17)
    for side in (-1,1):
        # Carved spandrels, fanning away from the arch key.
        for j in range(5):
            a=.22*j+.056
            x=side*(.257+.229*j)
            h=8.031-.043*j
            leaf(b,x,-.11,h-.177*j,.643,.166,atan2(1.-a,.175*side*(j+1)),'light'if j%2 else'ivory',bend=side*.943,roll=.211,lobes=4,ridge=True)
        scroll(b,.626*side,-.197,7.875,.373,side,'aqua',.405,1.708,.118,1.066)
        cord(b,[(.041*side,-.386,7.657),(.194*side,-.308,8.045),(.714*side,-.275,8.052),(1.177*side,-.151,7.687)],.063,'ivory')
    shell(b,0,-.389,8.52,.604,'honey','ivory','gold',9,'blue')
    put(b,S,COLUMNS,'拱心 · 垂珠花叶',0.)
def flowering():
    # Planted reliefs are a second skin of real stems and leaves in front of the columns.
    for sign in (-1,1):
        stream=random.Random(4715+(1 if sign>0 else 0));b=Batch();q=Batch()
        for j,cx in enumerate([2.911,4.911,9.053]):
            x=sign*cx;sz=1.037 if j!=2 else .913
            b.square_profile(x,-.445,[(.125,.61,.64),(.327,.66,.654),(.406,.55,.539),(.568,.402,.485),(.983,.491,.521),(1.279,.691,.662),(1.315,.742,.72)],'stone',.046,3)
            bouquet(b,x,-.466,1.272,1.189*sz,'aqua','honey','jade',True,False)
            for h in [.59,1.025]:flower(b,x,-.776,h,.134,'ivory','gold',7)
            t=-1 if j==1 else 1
            ctrl=[(x,-.49,2.075),(x-.311*sign*t,-.886,3.047),(x+.938*sign*t,-1.016,3.985),(x+.497*sign*t,-.947,4.91),
                  (x-.15*sign*t,-.886,5.874),(x+.274*sign*t,-.72,6.45),(x+.581*sign*t,-.446,6.998)]
            if j==2:ctrl=[(x+(u-x)*.622,y+.113,z*.989)for u,y,z in ctrl]
            path=curve(ctrl,res(23,13))
            q.bead(*path[0],.097,'bronze'if j==1 else'light',rz=.136,n=20,m=12)
            q.pipe(path,[.094*(1.-.838*i/(len(path)-1))for i in range(len(path))],'bronze'if j==1 else'light',12)
            count=15 if C.QUALITY>.75 else 12
            for i in range(count):
                f=(i+1)/(count+1)
                a,b0,h=path[round(f*(len(path)-1))]
                flip=sign*(1 if (i+j)%2 else -1);length=stream.uniform(.478,.967)
                if j==2:length*=.69
                rise=stream.uniform(.278,.697)
                tip=(a+flip*length,min(-.493,b0+.028),h+rise)
                leaf_curve=curve([(a,b0,h),(a+.35*flip,b0-.073,h-.072),(tip[0]-.29*flip,b0-.13,tip[2]+.118*flip),tip],res(16,8))
                q.pipe(leaf_curve,[.033*(1.-.844*k/(len(leaf_curve)-1))for k in range(len(leaf_curve))],'ivory'if j%2==0 else 'bronze',8)
                for t0 in (.23,.43,.67,.94):
                    p0,q0,r0=leaf_curve[round(t0*(len(leaf_curve)-1))]
                    for o in [-1,1]:
                        l=stream.uniform(.152,.277);ang=atan2(o*.614+rise,flip)
                        hue=stream.choice(['jade','jade','ivory','leaf','aqua'])
                        # Socket under each leaf. The relief turns away from the wall at its base.
                        foot=(p0+l*.071*cos(ang),q0-.019-l*.139,r0+l*.071*sin(ang))
                        q.pipe([(p0,q0,r0),foot],[.0115,.0098],'bronze'if j==1 else'ivory',8)
                        leaf(q,p0,q0-.012,r0,l,l*.289,ang,hue,flip*.628,.5,3,C.QUALITY>.83)
                if i%3==0:flower(q,*tip,.116,'ivory','honey',5)
                elif i%2:q.bead(*tip,.062,'honey',n=14,m=7)
        put(b,S,BLOOM,'瓶座和锦葵 '+('南'if sign>0 else '北'),.004)
        put(q,S,BLOOM,'缠绕花树 '+('南'if sign>0 else '北'),0.)
def helm(x):
    b=Batch();q=Batch();zero=8.687
    def base(z,w,d):return (z+zero,w,d)
    # Set the heavy shoulder down on the curved entablature at every station.
    # The gap below a rectangular seat may exceed half a metre at its ends.
    raised(b,x-2.253,x+2.253,lambda u:level(u)-.045,zero+.176,-1.689,3.378,'stone',res(61,19))
    cornice(b,x-2.239,x+2.239,[(-.122,.044),(-.127,.114),(.03,.114),(.03,.044)],level,-1.69,'ivory',res(56,18))
    cornice(b,x-2.239,x+2.239,[(-.122,.044),(-.127,.114),(.03,.114),(.03,.044)],level,1.836,'ivory',res(56,18))
    b.square_profile(x,0,[base(0,4.533,3.395),base(.198,4.431,3.347),base(.346,4.535,3.487),base(.458,4.255,3.409),base(.761,3.542,2.773),base(1.811,2.477,2.143),base(2.044,2.544,2.281),base(2.246,2.893,2.562),base(2.363,2.956,2.655)],'stone',.102,4)
    for h,w,d,c in [(.411,4.588,3.572,'light'),(2.008,2.733,2.437,'honey'),(2.266,3.01,2.707,'light'),(2.408,3.097,2.792,'ivory')]:
        b.box(x,0,zero+h,w,d,.134,c,.071,3)
    # Concave helmet, four arrises, stepped neck and lidded urn.
    rows=[(2.469,2.69,2.47),(2.551,2.791,2.501),(2.701,2.448,2.25),(2.924,2.069,1.918),(3.2,1.742,1.603),
          (3.551,1.567,1.443),(3.971,1.479,1.374),(4.028,1.604,1.475),(4.202,1.843,1.652)]
    b.square_profile(x,0,[base(*r)for r in rows],'blue',.131,5)
    b.box(x,0,zero+4.232,2.023,1.878,.166,'light',.047,4)
    b.box(x,0,zero+4.354,1.844,1.674,.11,'honey',.09,4)
    bouquet(b,x,0,zero+4.402,1.694,'ivory','gold','honey',False)
    b.flush('侧楼 · 曲面盔顶和宝瓶',CROWN,(0,EAST,0),bevel=.009,segments=2,weighted=False)
    for d in (-1,1):
        q.pipe([(x+d*(w/2-.076),-dep/2+.006,zero+h)for h,w,dep in rows],.073,'honey',13)
        scroll(q,x+d*.962,-1.24,zero+2.746,.273,d,'ivory',-.241,1.221,.143)
        leaf(q,x+d*.101,-1.409,zero+2.781,.878,.13,atan2(.682,.548*d),'aqua',d*1.077,lobes=4)
        for j in range(3):
            leaf(q,x+d*(.26+.332*j),-1.491,zero+.598,.749-j*.088,.125,atan2(.862,.336*d*(j+.5)),'jade',d*.51,lobes=4)
    shell(q,x,-1.567,zero+.55,.634,'ivory','honey','gold',9,'ink')
    flower(q,x,-1.151,zero+3.253,.273,'ivory','honey',8)
    o=q.flush('盔面 · 釉花和收脊',CROWN,(0,EAST,0))
    C.copy(o,CROWN,'盔面 · 回首花纹',p=(2*x,EAST,0),rot=pi)
def herald():
    b=Batch();m=Batch();z=9.684
    b.square_profile(0,0,[(9.327,4.395,3.081),(9.792,3.447,2.613),(10.026,3.337,2.545),(10.45,3.205,2.417),(10.632,3.688,2.842),(10.821,3.77,2.925)],'light',.139,4)
    b.box(0,0,10.786,3.917,3.072,.104,'honey',.087,4)
    b.box(0,0,10.666,3.901,3.032,.116,'ivory',.066,4)
    b.flush('中门华盖 · 卷草石座',CROWN,(0,EAST,0),bevel=.012)
    for i in range(-4,5):
        x=.344*i
        cord(m,[(x*1.19,-1.346,9.406-.047*i*i),(x*1.159,-1.514,9.754),(x*.919,-1.374,10.209),(x,-1.326,10.436)],.064,'aqua',16,.097)
        m.bead(x,-1.356,10.416,.067,'honey',n=13,m=8)
    for sign in (-1,1):
        scroll(m,sign*1.836,-1.42,9.701,.393,sign,'ivory',.14,1.492,.154)
        leaf(m,sign*1.48,-1.321,9.973,.715,.142,atan2(-.713,.644*sign),'jade',sign*.81,lobes=4)
    def shield(x,h,s,mode=0):
        y=-1.448 if abs(x)>2 else -.824
        for sig in (-1,1):
            m.pipe([(x-.541*sig*s,y+.162,h+.077*s),(x+.714*sig*s,y+.134,h+1.627*s)],.051*s,'bronze',11)
            leaf(m,x+sig*.59*s,y+.048,h+1.41*s,.481*s,.104*s,atan2(.859,.608*sig),'gold',sig*.564,lobes=2)
            leaf(m,x+sig*.513*s,y-.104,h+.657*s,.964*s,.202*s,atan2(.312,.785*sig),'blue',sig*.394,lobes=5)
            scroll(m,x+.942*sig*s,y-.152,h+.456*s,.346*s,sig,'light',-.357,1.245,.126)
            m.bead(x+sig*.676*s,y-.146,h+.287*s,.226*s,'aqua',ry=.167*s,rz=.223*s,n=25,m=12)
            m.pipe(ellipse(x+sig*.676*s,y-.294*s,h+.287*s,.166*s,.171*s,res(32,12)),.035*s,'honey',9,True)
        m.bead(x,y-.051,h+.744*s,.686*s,'ink',ry=.269*s,rz=.852*s,n=35,m=21)
        m.pipe(ellipse(x,y-.242,h+.774*s,.607*s,.75*s,res(50,18)),.076*s,'ivory',11,True)
        flower(m,x,y-.348,h+.797*s,.446*s,'honey','gold',10)
        m.bead(x,y-.048,h+1.534*s,.188*s,'gold',rz=.189*s,n=22,m=12)
        if mode:bouquet(m,x,y-.06,h+1.515*s,.72*s,'blue','honey','light')
    shield(0,10.816,1.136,1)
    for sig in (-1,1):
        shield(sig*4.091,level(4.052)+.209,.798,1)
        shield(sig*9.85,level(9.852)+.209,.91)
    o=m.flush('卷盾 · 花叶、华冠与仪仗纹',CROWN,(0,EAST,0))
    C.copy(o,CROWN,'卷盾 · 反面',p=(0,EAST,0),rot=pi)
    links=Batch()
    for x,z0 in [(0,10.938),(4.091,8.48),(-4.091,8.48),(9.85,8.55),(-9.85,8.55)]:
        links.box(x,0,z0,.71,3.042 if x else 1.853,.354,'light',.047,4)
    links.flush('华盖内撑',CROWN,(0,EAST,0),bevel=.008)
def wings():
    b=Batch();a=Batch()
    for d in (-1,1):
        # A splayed octagonal return over the end of the axial wall, following D6.
        p=[(10.401*d,-1.309),(10.877*d,-1.515),(12.898*d,-2.618),(13.42*d,-2.54),(13.42*d,2.54),(12.898*d,2.618),(10.877*d,1.515),(10.401*d,1.309)]
        for h,z,m,fac in [(7.994,-.056,'stone',1.),(.729,.015,'foot',1.042),(.173,.73,'light',1.059),(.18,7.209,'light',1.042),
              (.348,7.365,'shadow',1.046),(.194,7.677,'light',1.15),(.121,7.862,'honey',1.118),(.248,7.946,'ivory',1.143)]:
            b.plan([(d*11.927+(x-d*11.927)*fac,y*fac)for x,y in p],z,h,m)
        for sig in (-1,1):
            first=len(a.v)
            panel(a,0,0.,4.014,1.582,5.97,'shadow','light','honey',False)
            sprig(a,0,-.172,1.989,4.25,1.064,'ivory','honey',level=4)
            bouquet(a,0,-.356,.745,1.503,'aqua','honey','ivory',True)
            for x in (-1.077,1.077):base_pilaster(a,x,-.003,.724,.355,6.537,.257,'light','ivory','stone',False)
            a.xy_transform(first,-d*.499 if sig==-1 else pi+d*.499,x=d*11.921,y=sig*2.089)
        first=len(a.v);panel(a,0,0.,4.038,3.846,5.74,'plaster','light','honey',True)
        a.xy_transform(first,d*pi*.5,x=d*13.422)
        for k in (-1,1):bouquet(a,d*12.67,k*1.77,8.167,1.079,'jade','gold','honey',True)
    b.flush('螺蛳牌楼 · 八字翼墙',WING,(0,EAST,0),bevel=.015)
    a.flush('转角 · 供瓶、门盲及折返纹',WING,(0,EAST,0),bevel=.0026,weighted=False)
    inner_screen(SCREEN,SECOND,6.41,NORTH,False)
def build():
    for name in (FRAME,COLUMNS,BLOOM,CROWN,WING,SCREEN):C.layer(name,MAIN)
    body(S,FRAME,10.575,level)
    centered(S,FRAME);side_doors(S,FRAME,'E')
    express();flowering();helm(-S['offset']);helm(S['offset']);herald();wings()