"""Curved pool field, dorsal spillways, folded stone fish and the two tower pools."""
from craft import *
from pathlib import Path
import json,random,numpy as np
data=json.loads((g.ROOT/'assets/site.json').read_text(encoding='utf8'))
g.bed=[g.material('11-%d　青石池底 · 见光'%k,h,.394,0,1) for k,h in enumerate(['7D7B63','807C69','837C6B','758071','80816F','78785D','85836A'])]
clay=g.material('11b　晒土 · 细砾甬道','9E927C',.805,0,6)
earth=g.material('11c　小径 · 暗色垫土','54452E',.846,0,6)
lawn=g.material('11d　园坪 · 初夏','58633A',.86,0,6)
g.lawn=lawn;g.walk_clay=clay;g.soil_dark=earth
pebs=[g.material('11e-%d　花子石'%i,c,.67,0,1)for i,c in enumerate(('E1DCC9','393D39','6E6A5D','817866'))]
bed=lambda v:.478+.716*max(0.,min(1.,(v-12.16)/5.03))**1.5
def patch(q,mat,h,name):
    P,F=q;g.add([(u,v,h(u,v) if callable(h)else h)for u,v in P],F,mat)
    return flush(name)
def ground():
    bay();g.group('G01　西洋楼 · 前场及连接甬路')
    for i,(key,p,l) in enumerate(data['irregular']):
        if key==202:
            g.group('P01　逐鹿池 · 折沿与基床')
            patch((p,l),stone,lambda u,v:bed(v)-.098,'菊花池 · 踏面接缝下方')
            # Radially jointed stones, with a narrow margin for the coping.
            A=data['main'];B=data['edge']
            for k in range(0,len(A),6):
                ra=A[k:k+7];rb=B[k:k+7]
                if k==len(A)-6:ra+=[A[0]];rb+=[B[0]]
                def shrink(p):return [(.996*V(v)+.004*V(p[3]))for v in p]
                ra,rb=shrink(ra),shrink(rb)
                Q=[[(a,b,bed(b)-h)for a,b in p]for p,h in ((ra,.106),(rb,.106),(rb,.046),(ra,.046),(ra,.106))]
                skin(Q,limestone if k%18 else stone,False,False,False,True)
            flush('逐鹿池 · 依池曲线排铺砌块')
        elif key==207:
            g.group('P02　池底与暗水标高')
            patch((p,l),slate,-.516,'砌池 · 底床 %02d'%i)
        else:
            g.group('G01　西洋楼 · 前场及连接甬路')
            patch((p,l),{201:clay,203:earth,205:lawn}[key],{201:-.003,203:.043,205:-.078}[key],'庭院 · '+{201:'细砾地面',203:'花坛垫土',205:'远地接山野'}[key])
    for dry in (True,False):
        g.group('G01　西洋楼 · 前场及连接甬路' if dry else 'P02　池底与暗水标高')
        for i,(k,poly) in enumerate(data['blocks']):
            if (k<300)!=dry:continue
            if k>=300:
                prism(poly,-.543,-.492,g.bed[k-300])
            else:
                mat=g.paves[(k-100)%7] if k<=109 else (deep if k==111 else slate)
                # Millimetre-scale changes in cross-path elevation prevent coincident seams.
                prism(poly,-.056,.017+(i/300000 if k<110 else i/510000),mat)
        flush('院心十字、双环和弯道 · 条石'if dry else'砌池 · 三座池底的纵横石板',.0027)
    g.group('G02　黑白花子石 · 席纹镶边')
    rng=random.Random(1791)
    for i,(p,k) in enumerate(data['pebbles']):
        if i>=12 and i%2:continue
        for j,(a,b) in enumerate(zip(p,p[1:])):
            ang=atan2(b[1]-a[1],b[0]-a[0]);d=dist(a,b)
            n=max(1,round(d/.079))
            for h in range(n):
                f=(h+.5)/n;u=a[0]+(b[0]-a[0])*f;v=a[1]+(b[1]-a[1])*f
                # Cut pebbles with six-sided flat shoulders, in pairs forming a herringbone.
                for s in (-1,1):
                    theta=ang+s*.59
                    x=u-s*sin(ang)*.046;y=v+s*cos(ang)*.046
                    f0= .917+rng.random()*.14
                    pts=[]
                    for r,z0 in ((1,.024),(.795,.031+.002*rng.random())):
                        for t in range(6):
                            q=cos(t*pi/3)*.031*r*f0;w=sin(t*pi/3)*.052*r*f0
                            pts.append((x+q*cos(theta)-w*sin(theta),y+w*cos(theta)+q*sin(theta),z0))
                    g.add(pts,[(t,(t+1)%6,(t+1)%6+6,t+6)for t in range(6)]+[tuple(range(6,12))],pebs[0 if h%3==1 else rng.choice((1,1,2,3))])
        if i%6==0:flush('白子双排 · 席纹%02d'%i)
    flush('白子双排 · 收边')
    release()
def swept(P,profile,zfunc,ma,smooth=False):
    # A section of stone taken around the true outline, with its normal pointing outwards.
    loops=[]
    for d,h in profile:
        R=offset(P,d,True)
        loops.append([(x,y,zfunc(y)+h) for (x,y)in R])
    loops.append(loops[0])
    skin(loops,ma,True,False,smooth,False)
def coping():
    g.group('P01　逐鹿池 · 折沿与基床')
    bay();P=data['main'];Q=data['edge']
    for R,a in [(P,1),(Q,-1)]:
        ri=offset(R,.212*a,True)
        # Vertical buried face and reveal with deliberately varied returns.
        U=[[(x,y,z) for x,y in p] for p,z in ((R,-.604),(ri,-.604))]
        for p,h in ((ri,-.111),(R,-.111),(R,-.609)):
            U.append([(x,y,bed(y)+h if h>-.6 else h)for x,y in p])
        skin(U,stone if R==Q else wetstone,True,False,False,a==-1)
        swept(R,[(-.058*a,-.164),(.237*a,-.164),(.238*a,-.047),(.205*a,-.019),(-.057*a,-.022),(-.091*a,-.066)],bed,lite)
        swept(R,[(-.008*a,-.318),(.063*a,-.316),(.053*a,-.22),(-.047*a,-.193),(-.069*a,-.214)],bed,limestone)
    flush('前后十瓣 · 叠涩与压顶')
    # The planters stand on dry ground beyond the raised coping. A stepped plinth
    # must carry each top slab all the way down through the gravel datum.
    from pot_layout import NORTH
    from arbor import place
    import bpy
    g.group('P04　北岸 · 卷叶方盆与细长叶丛')
    release()
    pad(0,0,-.117,1.452,.987,.221,limestone,.074)
    pad(0,0,.097,1.41,.967,.074,stone,.063)
    pad(0,0,.168,1.364,.921,.043,lite,.06)
    pad(0,0,.208,1.303,.857,.077,limestone,.051)
    pad(0,0,.282,1.253,.824,.368,stone,.056)
    pad(0,0,.639,1.303,.852,.057,deep,.059)
    pad(0,0,.689,1.354,.902,.035,lite,.062)
    pad(0,0,.721,1.423,.971,.057,stone,.068)
    pad(0,0,.765,1.481,.99,.49,limestone,.046)
    pad(0,0,1.244,1.516,1.008,.087,lite,.087)
    pad(0,0,1.327,.837,.831,.112,deep,.059)
    base=flush('北列 · 石承台样件')
    for s in (-1,1):
        for j,(x,v) in enumerate(NORTH):
            ob=place(base,local(x*s,v,0),pi/2-s*(.19+.077*j),(1,1,1),
                 ('东'if s>0 else'西')+'岸 %02d · 束腰石承台'%(j+1))
            ob['构造']='足墩下沉至 −0.117 米。承台上皮 1.439 米。北列十座同形。'
            bev=ob.modifiers.new('磨边线','BEVEL');bev.width=.005;bev.segments=2;bev.limit_method='ANGLE';bev.angle_limit=.691
    bpy.data.objects.remove(base,do_unlink=True)
    import planters
    planters.north()
    g.group('P01　逐鹿池 · 折沿与基床')
    bay()
    # Bracketed stones and the stream of pendants across the inner wall.
    A=[(u,v) for u,v in P if v>15.42]
    for n,(u,v) in enumerate(A[::4]):
        a=atan2(u,29.88)
        orb(u,v-.073,bed(v)-.346,.138,.079,.165,lite,8,5,0,a)
        orb(u,v-.072,bed(v)-.502,.087,.076,.086,cream,7,4)
    flush('后岸朝池面 · 垂珠与莲瓣')
    # Spaced piers in the arc; each projects slightly into the pool.
    for s in (-1,1):
        for i,(u,v) in enumerate(((4.71,18.933),(12.741,16.63))):
            x=s*u;z=bed(v)
            lathe(x,v,.044,[(0,.378),(.156,.439),(.207,.398),(.258,.339),(z-.445,.294),(z-.365,.32),(z-.314,.441),(z-.177,.474),(z-.076,.437),(z+.028,.36),(z+.076,.238),(z+.095,.207)],stone,30,1,.021)
            cone(x,v,z+.14,.476,cream)
    flush('后岸四出 · 瓜棱帽')
    release()
def aquatic():
    """Small white-marble fish; the roe-like crown turns back over the arched spine."""
    g.group('P03　池后 · 翻尾石鱼')
    outlets=[]
    for side in (-1,1):
        x=side*8.594;v=17.84;z=bed(v)-.028;a=-side*.36
        bay(x,v,z,a)
        pad(0,.035,-.133,.918,1.338,.128,stone,.11)
        # The open mouth is the first and smallest ring.
        rings=[]
        for y,w,t,h in [(-.626,.116,.118,.211),(-.571,.131,.131,.214),(-.517,.171,.15,.221),(-.362,.281,.214,.224),(-.184,.315,.229,.238),(.009,.328,.228,.244),(.224,.285,.209,.252),(.416,.181,.173,.268),(.519,.126,.121,.356),(.544,.087,.059,.443)]:
            rings.append([(w*cos(tau*j/32),y,h+t*sin(tau*j/32))for j in range(32)])
        skin(rings,lite,True,False,True,True)
        torus3((0,-.615,.211),(0,1,0),.109,.036,stone,32,8)
        line([(0,-.581,.211),(0,-.497,.211)],.091,slate,20)
        for sign in (-1,1):
            orb(.208*sign,-.447,.331,.073,.061,.077,stone,15,7)
            orb(.226*sign,-.47,.345,.045,.048,.046,deep,12,7)
            orb(.244*sign,-.474,.357,.032,.036,.033,cream,10,6)
            for i in range(5):
                A=.037*i;P=[(sign*.196,.424,.317),(sign*(.247+A),.212,.348),(sign*(.282+A),.052,.238),(sign*(.244+A),-.146,.167)]
                line(spline(P,4),.021,stone if i%2 else lite,7)
            for k in range(4):
                for i in range(4):
                    y0=-.189+.117*i;z0=.152+.063*k
                    x0=sign*(.279+.028*sin(i*.863)-.018*(k-1.5)**2)
                    line([(x0,y0-.026,z0-.042),(x0+sign*.015,y0+.038,z0),(x0,y0-.028,z0+.042)],.01,cream,6)
        # Turned caudal fin; channels run to its rolled edge.
        for j in range(13):
            t=(j-6)/6;P=[(t*.12,.472,.291),(t*.184,.493,.47),(t*.256,.343,.533),(t*.33,.134,.522),(t*.296,.047+.055*abs(t),.387)]
            tpts=spline(P,5)
            line(tpts,[.015+.027*sin(j*pi/(len(tpts)-1)) for j in range(len(tpts))],stone if j%2 else lite,7)
        p=g.world((0,-.629,.211));outlets.append(p)
        flush(('东'if side>0 else'西')+'翻尾石鱼 · 鳞线及环唇',center=(-v,x,z))
    release();return outlets
def pools():
    for s in (-1,1):
        bay(s*31.6,0);g.group('T01　西塔 · 折瓣围池'if s<0 else'T11　东塔 · 折瓣围池')
        P,Q=data['tower'],data['rim']
        for P0,h,d,ma in ((P,.352,.124,wetstone),(Q,.378,-.143,limestone)):
            swept(P0,[(0,-.592),(d,-.592),(d,h),(0,h)],lambda v:0,ma)
        skin([[(x,y,.326)for x,y in p]for p in (P,Q)],stone,True,False,False,True)
        for i in range(0,480,8):
            edges=[]
            for h0 in (.299,.445):
                edges.append([(q[j%480][0],q[j%480][1],h0)for j in range(i,i+9)for q in [P]]+[(q[j%480][0],q[j%480][1],h0)for j in range(i+8,i-1,-1)for q in [Q]])
            skin(edges,lite if i%24 else stone,True,True,False,True)
        for p in (P,Q):
            line([(u,v,.384)for u,v in p+p[:1]],.049,cream,8)
        flush('宝花曲岸 · 券口池沿',.004)
    release()
def build(g):
    ground();coping();fish=aquatic();pools();return fish
