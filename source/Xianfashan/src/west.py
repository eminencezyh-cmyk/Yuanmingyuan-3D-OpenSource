"""Plate XVII. Flat entablature, stepped top, four pilasters, seven glazed crown groups."""
from math import *
import craft as C
from layout import W_GATE as S,FIRST,NORTH
from craft import Batch,res
from gatecraft import *
MAIN='01　西门 · 琉璃花冠'
FRAME='西一　墙身和过道'
BAY='西二　券口与方门'
ORDER='西三　四柱与额枋'
TOP='西四　七组番花顶'
SIDE='西五　翼墙和内门'
PIER=(3.97,10.18)
def front():
    b=Batch();v=Batch()
    for sign in [-1,1]:
        for i,off in enumerate(PIER):
            x=off*sign
            base_pilaster(v,x,.056,.04,1.024,8.623,.735,'light','ivory','stone',True)
            # Attic block above the capital.
            b.square_profile(x,-.224,[(8.57,1.49,.959),(8.74,1.54,1.02),(8.758,1.338,.885),(9.212,1.245,.872),(9.281,1.472,1.031),(9.34,1.405,.947),(9.702,1.318,.882),(10.194,1.338,.901),(10.426,1.667,1.248),(10.638,1.769,1.334),(10.722,1.884,1.381)],'stone',.027,3)
            b.box(x,-.268,9.314,1.557,1.119,.082,'ivory',.033,4)
            b.box(x,-.306,10.341,1.713,1.27,.072,'honey')
            panel(v,x,-.693,9.888,.926,.749,'aqua','light','ivory',False)
            for q in (-1,1):
                cord(v,[(x,-.86,9.616),(x+.034*q,-.87,9.87),(x+.405*q,-.832,10.023),(x+.119*q,-.856,10.109),
                    (x+.033*q,-.879,10.116),(x+.047*q,-.883,9.902),(x,-.858,9.773)],.032,'ivory',11)
            v.bead(x,-.861,9.658,.063,'gold',n=12,m=7)
        x=6.903*sign
        panel(v,x,-.114,9.886,4.137,.491,'jade','light','honey',False)
        flower(v,x,-.263,9.88,.167,'honey','ivory',8)
        for q in (-1,1):
            scroll(v,x+q*1.589,-.26,9.878,.148,q,'ivory',-.22,1.31,.131)
            cord(v,[(x+q*.239,-.263,9.863),(x+q*.635,-.269,9.743),(x+1.271*q,-.273,10.02),(x+q*1.664,-.267,9.853)],.023,'ivory')
        panel(v,sign*1.934,-.111,9.884,2.125,.49,'blue','light','honey',False)
    put(b,S,ORDER,'壁柱 · 檐下挑头',.008)
    put(v,S,ORDER,'叠柱 · 叶饰和额枋',.0028)
    b=Batch()
    for z,w,d,h,key in [(8.547,22.08,3.50,.15,'light'),(8.719,22.26,3.614,.183,'shadow'),(8.901,22.4,3.69,.154,'light'),
                         (9.279,22.24,3.564,.097,'ivory'),(9.43,22.317,3.68,.098,'light'),(10.254,22.518,3.743,.138,'light'),
                         (10.411,22.692,3.935,.109,'shadow'),(10.514,22.99,4.04,.081,'ivory'),(10.666,23.65,4.063,.232,'stone'),(10.826,24.,4.166,.114,'light')]:
        b.box(0,0,z,w,d,h,key,.036,4)
    b.flush('通长檐线 · 石叠澄',ORDER,p=(0,S['axis'],0),bevel=.009)
    # The long recessed frieze lies on the front surface above all arch extrados.
    p=Batch()
    for d in (-1,1):
        cord(p,[(d*2.244,-.373,7.613),(d*2.327,-.39,8.243),(d*1.518,-.39,8.74),(d*.68,-.46,8.805)],.075,'light',19,.15)
        leaf(p,d*1.416,-.418,8.491,1.007,.139,atan2(.843,1.129*d),'ivory',1.1*d,roll=.003,lobes=4,ridge=True)
        scroll(p,.721*d,-.548,8.728,.375,d,'ivory',-.4,1.162,.175,1.24)
        p.bead(d*.444,-.594,9.202,.124,'honey',ry=.115,rz=.181,n=22,m=12)
    shell(p,0,-.573,8.74,.868,'aqua','ivory','honey',9,'ink')
    put(p,S,ORDER,'主券 · 叶形拱心与贝壳',0.)
def crest():
    # Four smaller finial groups sit directly over the piers.
    v=Batch();z=10.885
    for d in (-1,1):
        for x in PIER:
            a=x*d
            v.box(a,0,z+.072,1.436,1.34,.144,'ivory',.037,4)
            bouquet(v,a,0,z+.141,1.627,'blue','honey','ivory',True)
        for x in (11.38,):
            a=x*d
            v.box(a,0,z+.075,.651,.73,.157,'light',.038,3)
            v.turn(a,0,[(z+.143,.141),(z+.377,.17),(z+.558,.242),(z+.638,.276)],'blue',26)
            for j in range(10):
                start=len(v.v);leaf(v,0,-.116,z+.383,.513,.102,pi*.5,'honey'if j%2==0 else 'ivory',roll=1.975)
                v.xy_transform(start,j*tau/10,x=a)
    v.flush('四角花瓶与两端叶托',TOP,(0,S['axis'],0),bevel=.003,weighted=False)
    a=Batch();center=Batch()
    for d in (-1,1):
        x=d*S['offset']
        a.front([(x-2.26,z),(x-2.17,z+.26),(x-1.402,z+.463),(x-.77,z+.799),(x,z+1.142),(x+.77,z+.799),(x+1.402,z+.463),(x+2.17,z+.26),(x+2.26,z)],-1.2,2.4,'stone')
        a.box(x,0,z+.09,4.416,2.672,.185,'light',.043,3)
    a.front([(-2.635,z),(-2.565,z+.279),(-1.831,z+.457),(-1.403,z+1.118),(-.79,z+1.32),(0,z+1.896),(.79,z+1.32),(1.403,z+1.118),(1.831,z+.457),(2.565,z+.279),(2.635,z)],-1.217,2.434,'plaster')
    a.flush('门冠 · 三座石台与分段基座',TOP,(0,S['axis'],0),bevel=.022)
    # Different orders of relief make a silhouette against the sky and the gate's far side.
    for sign in (-1,1):
        a=Batch()
        for xx,base,variant in [(S['offset'],z,False),(-S['offset'],z,False),(0.,z,True)]:
            t=1.28 if variant else 1.
            y=-1.277;rise=.478 if variant else 0.
            h=base+rise
            if variant:
                a.front([(-1.338,z+.659),(-1.417,z+1.141),(0,z+1.962),(1.417,z+1.141),(1.338,z+.659)],-1.253,.274,'blue')
            for d in (-1,1):
                cord(a,[(xx+d*1.984*t,y,h+.127),(xx+d*1.651*t,y-.121,h+.506),(xx+d*1.428*t,y-.02,h+.148),(xx+d*.692*t,y-.085,h+.429*t),
                       (xx+d*.309*t,y-.091,h+.651*t),(xx+d*.177*t,y-.1,h+.46*t),(xx,y-.158,h+.421*t)],.068*t,'ivory',17,.107*t,12)
                cord(a,[(xx,y-.068,h+.899*t),(xx+d*.342*t,y-.042,h+1.164*t),(xx+d*.719*t,y-.09,h+.714*t),(xx+d*1.788*t,y-.015,h+.692*t)],.064*t,'gold',18,.038*t)
                scroll(a,xx+.326*d*t,y-.137,h+.759*t,.345*t,d,'light',.32,1.718,.196)
                scroll(a,xx+1.475*d*t,y-.045,h+.667*t,.345*t,d,'ivory',-.39,1.021,.192)
                leaf(a,xx+d*.49*t,y-.134,h+.895*t,.948*t,.164*t,atan2(.507,.908*d),'jade',bend=d*.954,roll=.381,lobes=4,ridge=True)
                leaf(a,xx+d*.91*t,y-.163,h+.852*t,.667*t,.121*t,atan2(.172,.568*d),'ivory',bend=d*.84,lobes=3)
            shell(a,xx,y-.223,h+.788*t,.507*t,'honey','ivory','aqua',9,'blue')
            wreath(a,xx,-.593,h+(2.198 if variant else 1.797),1.148 if variant else .689,'gold','jade','honey',28 if variant else 21)
            # A bifurcated collar carries the wreath back to the stone plinth.
            for d in (-1,1):
                R=1.148 if variant else .689
                wh=h+(2.198 if variant else 1.797)
                seat=(xx+d*R*cos(.633),-.593,wh-1.05*R*sin(.633))
                cord(a,[(xx+d*.273*t,-.612,h+.66*t),(xx+d*1.292*t,-.462,h+.424*t),
                    (xx+d*1.041*t,-.598,h+.986*t),seat],.099*t,'aqua',21,.075*t,15)
                a.bead(*seat,.099*t,'gold',ry=.112*t,rz=.112*t,n=21,m=11)
                # The higher leaf tip is backed by a stem into the masonry.
                cord(a,[(xx+d*.345*t,-1.195,h+.647*t),(xx+d*.486*t,-1.295,h+.842*t),
                  (xx+d*.813*t,-1.513,h+1.031*t),(xx+d*1.294*t,-1.472,h+1.336*t)],.048*t,'bronze',19,.018*t,11)
            if variant:
                for d in (-1,1):
                    cord(a,[(0,-.625,h+2.94),(.33*d,-.62,h+3.245),(.542*d,-.61,h+3.557),(.751*d,-.612,h+3.854)],.053,'gold',13,.012)
                    for i in range(5):
                        leaf(a,d*(.107*i+.273),-.646,h+3.185+.135*i,.433,.076,atan2(.198,.277*d),'honey'if i%2 else'ivory',bend=-d*.69,lobes=3)
        a.flush('檐上 · 穿花环与分层宝冠 '+('正'if sign==1 else'背'),TOP,(0,S['axis'],0),rot=0. if sign==1 else pi)
    # Tie openwork to the far face. Bars sit inside the two rings at each side of the arch.
    for x,w,z0 in [(0,1.148,z+2.676),(-S['offset'],.689,z+1.797),(S['offset'],.689,z+1.797)]:
        for sign in (-1,1):center.pipe([(x+w*sign,-.59,z0),(x+w*sign,.59,z0)],.055,'bronze',13)
    center.flush('花环间穿芯铜杆',TOP,(0,S['axis'],0))
def flanks():
    b=Batch();v=Batch()
    for sign in [-1,1]:
        x0=sign*11.035
        cord(v,[(x0,-.73,5.409),(x0+.287*sign,-.71,2.854),(x0+1.23*sign,-.753,2.306),(x0+2.211*sign,-.754,1.335)],.217,'stone',24,.158,17)
        scroll(v,x0+1.588*sign,-.742,1.365,.859,sign,'light',-.018,1.284,.189,.84)
        leaf(v,x0+.616*sign,-.688,.897,1.394,.195,atan2(.579,.951*sign),'ivory',bend=.696*sign,roll=.77,lobes=5,ridge=True)
        b.box(x0+1.209*sign,0,.306,2.613,1.75,.652,'foot',.124,3)
        u0,u1=10.958,NORTH
        w=u1-u0
        for h0,h1,th,key in [(-.09,5.149,.936,'plaster'),(-.056,.578,1.177,'foot'),(.531,.715,1.243,'light'),(4.867,5.131,1.099,'stone'),(5.137,5.313,1.211,'light'),(5.31,5.416,1.23,'jade')]:
            b.box(.5*(u0+u1)*sign,0,.5*(h0+h1),w,th,h1-h0,key)
        # Alternating narrow and broad facing panels from XVII.
        for k in range(10):
            x=(u0+(k+.5)*w/10)*sign
            width=1.396 if not k%2 else 1.185
            panel(v,x,-.467,2.747,width,3.798,'shadow','light','ivory',False)
            if not k%2:panel(v,x,-.533,2.747,width-.211,3.498,'plaster','stone','stone',False)
    b.flush('西门翼墙 · 阶石和压檐',SIDE,(0,S['axis'],0),bevel=.013)
    o=v.flush('披肩 · 依墙卷草与折角盲窗',SIDE,(0,S['axis'],0),bevel=.003,weighted=False)
    C.copy(o,SIDE,'翼墙内侧 · 依墙卷草与折角盲窗',(0,S['axis'],0),pi)
    inner_screen(SIDE,FIRST,5.216,NORTH,True)
def build():
    for g in [FRAME,BAY,ORDER,TOP,SIDE]:C.layer(g,MAIN)
    body(S,FRAME,11.042,10.683)
    centered(S,BAY);side_doors(S,BAY,'W')
    front();crest();flanks()