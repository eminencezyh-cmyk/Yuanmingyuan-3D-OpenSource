"""An eight-metre terraced earthwork and six interrupted lines of low glazed masonry.
The plane function in layout.py is shared by the paths, level checks, trees and camera plans.
"""
from math import *
import random
import craft as C
from craft import Batch,res,circle
import layout as L
from layout import RINGS,TRACK_R,RAD,TRACK_WIDTH,GAP,TOP,polar,mound,grade,open_half,gap_axis
MAIN='02　线法山 · 六环与蹬道'
SOIL='山一　土山与平台'
WALK='山二　蹬道与转弯'
CROWN='山三　黄绿琉璃矮墙'
POST='山四　墙头与铺石收边'
from mound_options import ripple,elevation
def shape():
    b=Batch('lawn');n=res(560,168)
    rows=[];radial=set([31.,30.96,4.60,4.46,4.28,3.6])
    for i,r in enumerate(RINGS):
        radial.update([r-.15,r,r+.17])
        if i<5:
            t=TRACK_R[i]
            radial.update([t+.75,t,t-.75,t-.92])
            k=res(14,6)
            for j in range(k+1):radial.add(t-.94-(t-.94-RINGS[i+1]-.193)*j/k)
    radial.update([29.62+.125*i for i in range(11)])
    rs=sorted([r for r in radial if 3.47<r<=31],reverse=True)
    actual=[]
    for r in rs:
        if not actual or r<actual[-1]-.025:actual.append(r)
    rows.append(circle(0,0,-.42,31,n))
    for r in actual:
        rows.append([polar(r,j*tau/n,elevation(r,j*tau/n))for j in range(n)])
    b.skin(rows,'lawn',True)
    obj=b.flush('山体 · 四向登顶连续曲面',SOIL)
    obj['最高平台_m']=8.;obj['山脚过渡半径_m']=31.
    return obj
def ringsegment(b,r1,r2,a0,a1,i,key,top=.04,base=-.062,sections=1):
    # Sweep from small to large angle. Each end is capped and shares only its own ring.
    points=[]
    for j in range(sections+1):
        a=a0+(a1-a0)*j/sections;h=grade(i,a)
        points.append([polar(r,a,h+z)for r,z in [(r1,base),(r1,top),(r2,top),(r2,base)]])
    b.skin(points,key,False)
def paths():
    rng=random.Random(33242)
    for i,r in enumerate(TRACK_R):
        b=Batch();m=Batch('joint');c=Batch()
        strips=3 if C.QUALITY>.5 else 2
        n=max(26,round(tau*r/(.724 if C.QUALITY>.49 else 1.11)))
        for k in range(strips):
            # Staggered headers avoid a visible line running across the whole arc.
            r1=r-.75+1.5*k/strips+.0038;r2=r-.75+1.5*(k+1)/strips-.0038
            for j in range(n):
                a=tau*(j+.5*(k%2))/n
                gap=.0049/r
                key=rng.choices(['walk','walk3','walk2'],[76,20,4])[0]
                ringsegment(b,r1,r2,a+gap,a+tau/n-gap,i,key,top=.049+rng.uniform(-.0012,.0012),sections=2)
        # One continuous, closed mortar bed. Shared cross-sections prevent internal seam walls
        # from coinciding under adjacent pavers at the 1/4, 1/8 and 1/16 turn points.
        course=[]
        for j in range(n*3):
            a=tau*j/(n*3);z=grade(i,a)
            course.append([polar(rad,a,z+dz)for rad,dz in [(r-.755,-.06),(r-.755,.035),(r+.755,.035),(r+.755,-.06)]])
        m.skin(course,'joint',False,ends=False,loop=True)
        for j in range(n):
            a=j*tau/n;b1=a+tau/n
            # Narrow coping on the uphill shoulder. Open at every radial landing.
            if abs(sin((a+b1)/2-gap_axis(i+1)))*r>1.35:
                ringsegment(c,r-.865,r-.751,a+.003/r,b1-.003/r,i,'foot',.082,-.069,sections=2)
        obj=b.flush(f'第{i+1}坡道 · 弧形细墁',WALK,bevel=.0037,segments=2)
        obj['踏面净宽_m']=1.5;obj['起止高程_m']=[RAD[i],RAD[i+1]]
        m.flush(f'第{i+1}坡道 · 铺底灰缝',WALK)
        c.flush(f'第{i+1}坡道 · 靠山侧缘石',POST,bevel=.005,segments=2)
    for i in range(6):
        b=Batch();m=Batch();axis=gap_axis(i)
        a=TRACK_R[i]+.754 if i<5 else 3.82
        c=TRACK_R[i-1]-.754 if i else 31.43
        n=max(2,round((c-a)/.54))
        for s in (axis,axis+pi):
            # Both ends of the flat radial link are circular cuts.
            def point(r,d,z):
                x=sqrt(r*r-d*d)
                return (x*cos(s)-d*sin(s),x*sin(s)+d*cos(s),RAD[i]+z)
            def lay(target,r0,r1,d0,d1,top,key):
                polygon=[point(r0,d0,0),point(r1,d0,0),point(r1,d1,0),point(r0,d1,0)]
                target.plan([p[:2]for p in polygon],RAD[i]-.053,top+.053,key)
            for k in range(3):
                d0=-.75+k*.5+.003;d1=d0+.494
                for j in range(n):
                    r0=a+(c-a)*j/n;r1=a+(c-a)*(j+1)/n
                    lay(b,r0+.0036,r1-.0036,d0,d1,.048,'walk'if (k+j)%4 else 'walk3')
            # The radial bed enters the adjacent circular strip by a centimetre. Its upper
            # surface is 8 mm below the ring bed, leaving a clean fillet at the junction.
            section=[point(c+.012,-.75+1.5*j/14,0.)[:2]for j in range(15)]
            section.extend(point(a-.012,.75-1.5*j/14,0.)[:2]for j in range(15))
            m.plan(section,RAD[i]-.053,.080,'joint')
        b.flush(f'转弯 {i+1} · 一对过门石',WALK,bevel=.0037,segments=2)
        m.flush(f'转弯 {i+1} · 灰浆',WALK)
def belt(b,i,a0,a1,prof,key,parts):
    r=RINGS[i]
    q=[]
    for j in range(parts+1):
        t=a0+(a1-a0)*j/parts;h=grade(i,t)
        q.append([polar(r+d,t,h+z)for d,z in prof])
    b.skin(q,key,False)
def wall(i):
    r=RINGS[i];mortar=Batch();tile=Batch();trim=Batch();cap=Batch()
    h=open_half(i);angle=pi-2*h
    N=max(33,round(r*angle/(.473 if C.QUALITY>=.51 else .806)))
    step=angle/N;u=gap_axis(i)
    rand=random.Random(2500+i)
    for side in (0,pi):
        a=u+side+h
        belt(mortar,i,a,a+angle,[(-.107,-.103),(-.107,.418),(.107,.418),(.107,-.103)],'joint',N*2)
        belt(trim,i,a-.023/r,a+angle+.023/r,[(-.152,.382),(-.153,.438),(-.144,.456),(-.05,.478),(.103,.467),(.151,.438),(.151,.382)],'honey',N*2)
        belt(trim,i,a,a+angle,[(-.133,.045),(-.133,.127),(-.118,.14),(.116,.14),(.133,.127),(.133,.045)],'foot',N*2)
        for j in range(N):
            f=a+j*step;g=f+step;gap=.005/r
            for row in range(2):
                key='jade'if rand.random()>.23 else 'leaf'
                z=.139+row*.122
                belt(tile,i,f+gap,g-gap,[(-.12,z),(-.12,z+.114),(.12,z+.114),(.12,z)],key,2)
            belt(tile,i,f+gap,g-gap,[(-.137,.431),(-.137,.46),(-.026,.515),(.026,.515),(.137,.46),(.137,.431)],'leaf'if j%8==0 else 'honey',2)
        for t in [a,a+angle]:
            x,y,z=polar(r,t,grade(i,t));before=len(cap.v)
            cap.square_profile(0,0,[(z-.084,.321,.321),(z+.096,.321,.321),(z+.15,.274,.274),(z+.467,.272,.272),(z+.486,.334,.334),(z+.521,.334,.334),(z+.56,.242,.242)],'light',.022,2)
            cap.post(0,0,z+.53,.119,.079,'honey',rt=.117,n=20)
            cap.bead(0,0,z+.686,.117,'jade',rz=.142,n=22,m=12)
            cap.xy_transform(before,t,x=x,y=y)
    prefix=f'第{i+1}环 · '
    mortar.flush(prefix+'墙心',CROWN)
    tile.flush(prefix+'翡翠砖与黄釉压顶',CROWN,bevel=.0032,segments=2)
    trim.flush(prefix+'脚石及滴水',CROWN,bevel=.004,segments=2)
    cap.flush(prefix+'转折石柱',POST,bevel=.0036,segments=2,weighted=False)
def build():
    for c in [SOIL,WALK,CROWN,POST]:C.layer(c,MAIN)
    L.audit();shape();paths()
    for i in range(6):wall(i)
    # layout.polar and all the profile/landing cuts above use local U,V (east,north).
    # Rotate the entire earthwork and its kerbs once, just like the planted positions L.xyz.
    # World +Y is east. Keeping each object origin on the common axis lets editors adjust a ring.
    for obj in C.layer(MAIN).all_objects:
        assert obj.location.length<1.e-5 and obj.rotation_euler.to_matrix().is_identity
        obj.rotation_euler[2]=pi*.5
    C.step('Mound and steps',elevation=TOP,route_width=TRACK_WIDTH,axis='UV to XY +90 degrees')