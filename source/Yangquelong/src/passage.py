"""The longitudinal interior. Crown and side chambers occupy the real gap between two elevations."""
from math import *
import craft as C, carver as F, random
from craft import Batch, circle, ellipse, curve
L='03　穿堂 · 雀室'
def vault():
    b=Batch()
    # actual masonry under the tiled saddle, with an open barrel vault
    for side in (-1,1):
        for x in (1.96,7.59):
            for y in (-3.34,-1.115,1.115,3.30):
                b.box(side*x,y,3.62,.34,.36 if abs(y)<2 else .40,7.26,'stone',.023)
                for z,w,h,ma in [(.225,.52,.46,'foot'),(.492,.55,.091,'edge'),(.57,.437,.065,'light'),(4.33,.478,.081,'stone'),(4.46,.54,.176,'light'),(4.58,.602,.091,'edge')]:
                    b.box(side*x,y,z,w,w,h,ma,.034,3)
            for z,w,h,k in [(.17,.32,.34,'foot'),(.38,.361,.091,'edge'),(4.51,.414,.18,'light'),(5.94,.33,2.72,'stone')]:
                b.box(side*x,-.055,z,w,7.13,h,k)
            for j in range(3):
                q=Batch()
                yc=(j-1)*2.23
                rad=.913;high=3.42
                # arched grilles along the passage, giving oblique views of the plumage
                arch=[(rad*cos(i*pi/48),high+rad*sin(i*pi/48))for i in range(49)]
                q.front(arch+[(-rad,4.51),(rad,4.51)],-.105,.21,'edge')
                rim=[(-rad,-.119,.424)]+[(u,-.119,v)for u,v in arch[::-1]]+[(rad,-.119,.424)]
                q.pipe(rim,.049,'jade',12)
                for a in (-1,1):
                    q.pipe([(u,.13*a,v)for u,t,v in rim],.028,'bronze',12)
                q.pipe([(0,0,.40),(0,0,4.335)],.022,'bronze',12)
                for z in [1.19,2.4,3.42]:q.box(0,0,z,1.835,.052,.045,'ink')
                for k in range(-13,14):
                    u=k*rad/14.
                    q.pipe([(u,-.004,.411),(u,-.004,high+sqrt(rad*rad-u*u))],.0048,'bronze',6)
                for k in range(58):
                    h=.482+k*.066
                    w=sqrt(rad*rad-max(0,h-high)**2)
                    q.pipe([(-w,.003,h),(w,.003,h)],.0041,'bronze',6)
                q.flush('编铜 · 侧券 '+str(j+1),L,(side*x,yc,0),-side*pi/2)
        for x in (1.96,7.59):
            b.box(side*x,-3.575,3.6,.37,.395,7.21,'stone')
        for y in (-3.641,3.246):
            for z,r in [(1.15,.059),(2.97,.082),(4.77,.103)]:
                b.pipe([(side*2.08,y,z),(side*7.53,y,z+.017)],r,'walnut',12)
        b.box(side*4.81,-.012,-.043,5.34,7.193,.126,'slate3')
        b.box(side*4.86,-.02,7.315,5.43,7.093,.214,'walnut')
        for j in range(12):
            y=-3.262+j*.578
            b.box(side*4.84,y,7.085,5.68,.215,.292,'red')
            b.box(side*4.84,y,6.92,5.64,.222,.067,'jade')
    b.flush('穿堂 · 柱础与雀室顶梁',L,bevel=.011)
    # Model intrados individually so that the radial stone joints catch the light
    b=Batch('stone')
    for j in range(21):
        u=j*pi/21+.00098;v=(j+1)*pi/21-.00098
        def pts(r):return [(r*cos(u+(v-u)*k/6),4.55+r*sin(u+(v-u)*k/6))for k in range(7)]
        b.front(pts(1.734)+pts(1.985)[::-1],-3.51,7.02,'light'if j%2==0 else 'stone')
    for j in range(-3,4):
        y=j*1.111
        for off,rad,wd,key in [(0,1.723,.057,'jade'),(-.071,1.708,.014,'gilt'),(.071,1.708,.014,'gilt')]:
            b.pipe(F.arc(0,y+off,4.55,rad,rad,0,pi,96),wd,key,12)
        for i in range(1,12):
            t=pi*i/12.
            b.bead(1.662*cos(t),y,4.55+1.662*sin(t),.054,'gold',ry=.052,rz=.054,n=19)
    for s in (-1,1):
        b.box(s*1.635,0,4.544,.307,7,.091,'light')
    b.front([(1.93*cos(i*pi/72),4.55+1.93*sin(i*pi/72))for i in range(73)]+[(-1.93,7.422),(1.93,7.422)],-3.501,7.002,'plaster')
    b.flush('穿堂 · 分券与鎏金脊花',L,bevel=.005,segments=3)
    # continuous sloping tiled roof hidden behind both balustrades
    b=Batch('tile')
    for s in (-1,1):
        b.front([(0,7.4),(s*8.012,7.38),(s*8.012,7.54),(0,8.59)],-3.551,7.17,'blue')
        for j in range(34):
            y=-3.454+j*.21
            b.pipe([(0,y,8.57),(s*8.026,y,7.532)],.078,'tile' if j%4 else 'blue',14)
            b.bead(s*8.019,y,7.523,.062,'jade',ry=.088,rz=.088)
        b.box(s*7.781,0,7.35,.42,7.112,.186,'ink')
    b.pipe([(0,-3.55,8.6),(0,3.56,8.6)],.135,'jade',24)
    b.flush('三卷之间 · 过脊与筒瓦',L)
def orchard():
    rng=random.Random(7712)
    b=Batch('bark')
    for s in (-1,1):
        x=s*5.32
        b.turn(x,1.73,[(.012,.359),(.097,.374),(.23,.243),(.38,.228),(.67,.327),(.713,.334),(.767,.271)],'cliff',32)
        b.pipe(curve([(x,1.73,.688),(x+.2,1.68,1.35),(x-.52,1.56,1.294),(x-.17,1.85,2.264)]),[.189-i*.004 for i in range(25)],'bark',16)
        for a in range(5):
            t=a*2.496
            w=cos(t);v=sin(t);z=2.1+.411*a
            branch=curve([(x-.17,1.85,2.19),(x+.27*w,1.89,2.29),(x+.94*w,1.8+.62*v,z-.11),(x+1.56*w,1.8+v,z)],21)
            b.pipe(branch,[.089-i*.0032 for i in range(22)],'bark',12)
            for u in range(13,22,2):
                px,py,pz=branch[u];t2=rng.random()*tau
                b.pipe([(px,py,pz),(px+.25*cos(t2),py+.25*sin(t2),pz+.22)], [.029,.007],'pale_bark',9)
                for j in range(7):
                    t3=t2+j*2.392
                    b.bead(px+.25*cos(t2)+.088*cos(t3),py+.25*sin(t2)+.081*sin(t3),pz+.22+rng.uniform(-.06,.14),.089,'leaf' if j%3 else 'moss',ry=.039,rz=.018,tilt=t3,n=10,m=5)
        bx=s*3.062;by=.62
        b.turn(bx,by,[(.018,.204),(.044,.254),(.147,.302),(.199,.302),(.202,.288),(.143,.251),(.075,.101)],'blue',56)
        b.post(bx,by,.145,.264,.01,'water',n=56)
        b.ring(bx,by,.196,.295,.012,'gilt')
    b.flush('栖木 · 窑蓝水钵',L)
def build():
    vault();orchard()
