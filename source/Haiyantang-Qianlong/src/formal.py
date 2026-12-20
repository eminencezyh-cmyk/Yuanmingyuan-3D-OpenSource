"""Formal gardens of the Haiyantang service court. Metres, +Y east.

The five centres per side follow the scaled plan and plates 11 to 13.
The four octagonal water features and galleries belong to reservoir.py.
The circular planted enclosures are an interpretation of the engraved rails.
See docs/arch-log.md for sources, uncertainties and tests.
"""
import bpy, math, random
from mathutils import Vector as V
from math import sin,cos,pi,tau,sqrt,atan2,ceil,floor
from functools import partial
import common as G
from common import (add,cube,rod,orb,cyl,frieze,skin,lathe,line,frame,group,
                    prism,flush,stone,limestone,cream,deep,lite,slate,dark,
                    grey,bronze,bronzelight,gold,oxide,patina,bark,teal,
                    jade,celadon,eavegold,lerp)
R=random.Random(17831759)
U=R.uniform
W=R.choice
Z=V((0,0,1))
X=V((1,0,0))
Y=V((0,1,0))
centres=(17.83,27.40,45.6,64.,73.61)
radii=(4.164,4.764,5.171,4.764,4.164)
CX=20.30
YEND=115.
XEND=28.17
samples={}
objects=[]
counts={}
paths=[]
stems=[]
prints=[]
M={}

def setup():
    """Unified lookdev categories. Keep new plants and stones in the same palette."""
    if M and len(G.mats)>max(M.values()):return
    M.clear()
    for k,h in [('藓下棕壤','403925'),('松下草地','647636'),('阴地草地','4B6329')]:
        M[k]=G.material('E01  '+k,h,.894,0,6)
    for k,h in [('青边','66665E'),('灰瓦','868479'),('浅青','989A8D'),('方砖','A79A80'),('浅砂','BCAD90')]:
        idx=G.material('E02  细墁 · '+k,h,.721,0,1)
        G.paves.append(idx);M[k]=idx
    for k,h in [('柏荫','283A20'),('柏阴枝','374929'),('侧柏','465D35'),
                ('柏新叶','5F7444'),('柏嫩梢','71884C'),('柏浅梢','838E4F'),
                ('槐荫','283F1F'),('槐叶','425E2F'),('槐叶半明','596D35'),
                ('槐向阳叶','768944'),('槐新叶','8D993F'),
                ('草青','5F732F'),('草深','45582A'),('草尖','8A9040'),
                ('松下草','354422'),('野花','D7C8AB'),('菊蕊','B27836'),
                ('粉红','CB7068'),('藕粉','E4A991'),('绣红','922F3B'),
                ('象牙','E3D1B4'),('牡丹叶','234D28'),('牡丹青','456027')]:
        M[k]=G.material('E03  '+k,h,.71,0,9)

def put(key,name,fn,x=0,y=0,z=0,ang=0,scale=1):
    if key not in samples:
        assert not G.pts,key
        uv_records.clear();frame();fn();frame()
        obj=flush(name)
        assert obj is not None,key
        atlas_uv(obj.data)
        samples[key]=obj
    else:
        obj=samples[key].copy()
        G.col.objects.link(obj);obj.name=name
    obj.location=(x,y,z)
    obj.rotation_euler.z=ang
    obj.scale=scale if isinstance(scale,(tuple,list)) else (scale,)*3
    objects.append(obj)
    tag=key[0] if isinstance(key,tuple) else key
    counts[tag]=counts.get(tag,0)+1
    return obj
def polar(a,r=1,h=0):
    return V((r*cos(a),r*sin(a),h))
def polarpt(x,y,z,r,a):
    return (x+r*cos(a),y+r*sin(a),z)
def bead(p,z,r,m,k=24):
    line([(p[0]+r*cos(tau*i/k),p[1]+r*sin(tau*i/k),z) for i in range(k+1)],.014,m,5)
def stemline(path,r,mat,n=6):
    # Polyline swept from a butt to a tapered tip. Very short branches use
    # one underslung edge so leaves can overlap the junction naturally.
    line([V(p) for p in path],r,mat,n)

# ------------------ floor plan, mortared joints, edge returns -----------------
def ground():
    # Avoid the four well openings under the lifting rooms. Their substructure
    # and the buried watercourses are generated independently.
    for side in (-1,1):
        for a,b,w in [(12.,21.95,3.25),(21.95,31.47,11.61),(31.47,59.73,7.07),
                      (59.73,84.31,11.72),(84.31,YEND,0)]:
            cube(side*(XEND+w)*.5,(a+b)/2,-.0617,XEND-w,b-a,.099,M['地被'])
    # The floor under the stone landings and beyond the east return.
    # Shadow gaps between the paving blocks reveal their quiet mortar bed.
    for side in (-1,1):
        for y,rad in zip(centres,radii):
            cyl(CX*side,y,-.069,rad-.063,.062,M['藓下棕壤'],48)
    # Fine paving next to the stepped plan of the main west hall.
    for side in (-1,1):
        rectbed(side*18.75,11.651,9.32,.568,90*side)
        rectbed(side*5.244,11.651,3.624,.568,0)
        rectbed(side*10.43,10.45,7.425,.48,21*side)
        for x in (6.947,13.905):
            cube(x*side,11.531,-.034,.396,1.228,.074,slate)
        cube(side*10.425,11.496,-.062,7.294,1.224,.099,M['阴地草地'])
def rectbed(x,y,w,d,seed):
    n=round(w/.75)
    for i in range(n):
        cube(x+((i+.5)/n-.5)*w,y+d/2,-.029,w/n-.006,d-.009,.067,M['灰瓦'] if (seed+7*i)%5 else M['浅青'])
def paving(x0,y0,x1,y1,width,r0=0,r1=0,kind=0):
    """Tiled walk. Ends of each course are fitted to concentric paved roundels."""
    dx=x1-x0;dy=y1-y0;L=math.hypot(dx,dy);tx=dx/L;ty=dy/L
    paths.append((x0,y0,tx,ty,L,width))
    def xy(u,v):
        return x0+v*tx-u*ty,y0+v*ty+u*tx
    def bounds(u):
        a=sqrt(max(.001,r0*r0-u*u)) if r0 else 0.
        b=L-sqrt(max(.001,r1*r1-u*u)) if r1 else L
        return a,b
    sides=(-width*.5,width*.5)
    trim=min(.174,width*.083)
    n=max(2,round((width-trim*2)/(.354 if kind!=1 else .398)))
    pos=[sides[0]]+[lerp(-width/2+trim,width/2-trim,i/n) for i in range(n+1)]+[sides[1]]
    for i in range(len(pos)-1):
        u0=pos[i]+.0028;u1=pos[i+1]-.0028
        v0,w0=bounds(u0);v1,w1=bounds(u1)
        nrow=max(1,round(min(w0-v0,w1-v1)/(.736 if not kind else .817)))
        edge=i==0 or i==n+1
        # Boundary stones are narrower, with shorter joints against a round forecourt.
        if edge:nrow=max(1,round(nrow*.771))
        stagger=.47 if i%2==0 and nrow>2 and not edge else 0
        ts=[0]+[(j-stagger)/nrow for j in range(1,nrow)]+[1]
        for a,b in zip(ts,ts[1:]):
            p=[xy(u0,lerp(v0,w0,a)+.0031),xy(u1,lerp(v1,w1,a)+.0031),
               xy(u1,lerp(v1,w1,b)-.0031),xy(u0,lerp(v0,w0,b)-.0031)]
            mat=W((M['青边'],M['灰瓦'],M['青边'])) if edge else W((M['灰瓦'],M['方砖'],M['浅青'],*G.paves[1:5]))
            prism(p,-.049,0. if y0==12. and a==0 else U(.0006,.0032) if kind!=2 else U(.005,.0078),mat)
def pathset():
    for side in (-1,1):
        x=side*CX
        # Front court / rear garden floor datum is exactly zero at the joint.
        paving(26.10*side,12.,26.10*side,18.912,3.)
        paving(x,centres[0],24.597*side,centres[0],2.165,radii[0],0,2)
        for i in range(4):
            paving(x,centres[i],x,centres[i+1],2.092,radii[i],radii[i+1])
        for i,base,foot,w in [(0,16.81,4.702,2.13),(1,26.75,13.113,1.884),
                            (2,45.60,8.034,1.947),(3,64.45,13.109,1.891)]:
            paving(side*foot,base,x,centres[i],w,0,radii[i])
        paving(x,centres[4],x,89.25,2.125,radii[4])
        paving(side*2.43,87.94,side*(CX-1.065),87.94,2.617,kind=1)
    paving(0.,85.16,0.,YEND,4.864,kind=1)
    for i in (-1,1):
        # Herringbone-patterned east threshold between the axial stone courses.
        for j in range(36):
            x0=i*(2.443+j*.433);x1=i*(2.87+j*.433)
            ya=86.049+.138*(j%2);yb=86.049+.138*(1-j%2)
            for k in range(2):
                y0=ya+k*.214;y1=yb+k*.214
                prism([(x0,y0),(x1,y1),(x1,y1+.207),(x0,y0+.207)],
                    -.039,.0037,M['浅青'] if (j+k)%2 else M['灰瓦'])
def roundel(outer,inner,octagon=False):
    # Four broad sweeps of radially dressed stone, with pale and dark edging.
    if octagon:
        # Thin setting bed below the stonework in B14. The pool bottom
        # starts at +6 mm, just above the slightly varied coursed paving.
        prism([(3.352*cos((j+.5)*pi/4),3.352*sin((j+.5)*pi/4)) for j in range(8)],-.025,.011,limestone)
    n=max(3,round((outer-inner)/.394))
    rings=[inner,inner+.154]+[lerp(inner+.154,outer-.178,i/n) for i in range(1,n+1)]+[outer]
    def polar0(r,a):
        if octagon:
            extent=1.-(r-inner)/(outer-inner)
            # Modified only at the inner edge to hug the existing octagonal rim.
            f=cos(pi/8)/cos((a+pi/8)%(pi/4)-pi/8)
            r=r*(1-(1-f)*extent**1.383)
        return r*cos(a),r*sin(a)
    for i in range(len(rings)-1):
        border=i in (0,len(rings)-2)
        steps=48 if (rings[i]+rings[i+1])*.5>3.461 else 40
        offset=.5 if not border and i%2==1 else 0
        for a in range(steps):
            q0=tau*(a+offset)/steps+.00082;q1=tau*(a+1+offset)/steps-.00082
            r0=rings[i]+.0026;r1=rings[i+1]-.0026
            qh=(q0+q1)*.5
            p=[polar0(r0,q0),polar0(r0,qh),polar0(r0,q1),polar0(r1,q1),polar0(r1,qh),polar0(r1,q0)]
            mat=W((M['青边'],M['灰瓦'])) if border else W((M['方砖'],M['浅青'],M['灰瓦'],*G.paves[1:6]))
            prism(p,-.039,U(.0031,.0056),mat)
def baseworks():
    group('E01  后庭 · 草地与墙根散水')
    put('soil','后庭 · 两厢种植地及散水',ground)
    group('E02  后庭 · 五处节点与甬路')
    put('walks','后庭 · 甬路、镶边与东阶前坪',pathset)
    for j in (-1,1):
        for i,(y,r) in enumerate(zip(centres,radii)):
            name='北' if j<0 else '南'
            shape='树圈' if i in (0,4) else '花坛' if i==2 else '八角池'
            inner=2.295 if i in (0,4) else 2.798 if i==2 else 3.337
            put(('pavement',r),name+'庭 · '+shape+'外放射砖',
                partial(roundel,r,inner,i in (1,3)),CX*j,y,0,pi if j<0 else 0)


# --------------------- foliage primitives and trained trees ------------------
def normal(v,fallback=Z):
    return v.normalized() if v.length_squared>1.e-12 else fallback
def bowed(foot,tip,axis,w,mat,raise_=0.17,broad=False):
    """Double-curved leaf with a convex midrib and a drooping cuticle."""
    v=tip-foot
    n=normal(v.cross(axis),X);q=normal(n.cross(v),Z)
    w1=w*U(.84,1.148)
    if broad:
        # A wider leaf is resolved using a lower pair and an upper pair of lobes.
        a=foot+v*.268+q*(raise_*w*.83)
        b=foot+v*.614+q*(raise_*w*1.34)
        body=[foot,a-n*w*.747,b-n*w1,tip,b+n*w*.972,a+n*w1*.712,b+q*w*.289]
        add(body,[(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)],mat,True)
    else:
        c=foot+v*U(.367,.582)+q*(w*raise_)
        add([foot,c-n*w1,tip,c+n*w,c+q*w*.34],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat,True)
def cedar_frond(a,b,n,w,mat,dense=False):
    """Curved rachis, independently bent side sprays and relief along the midrib."""
    v=b-a
    right=normal(v.cross(n),X);out=normal(right.cross(v),n)
    twist=right*(w*U(-.371,.348))
    pts=[];uv=[]
    side=R.random()<.5
    scale=U(.86,1.057)
    for i,t in enumerate((0.,.391,.743,1.)):
        q=a+v*t+twist*(t*t)
        off=(.426,.971,.887,.382)[i]
        for j in (-1,0,1):
            loft=(.103+.221*sin(t*pi)) if j==0 else U(-.124,.116)
            pts.append(q+right*(j*w*off*scale)+out*(w*loft)+v*(.024*j*t))
            uv.append((.5+(-.5 if side else .5)*j,t))
    uv_records.append((len(G.pts),uv))
    add(pts,[(k,k+1,k+4,k+3) for k in (0,1,3,4,6,7)],spray_index[mat],True)
    if dense:
        for side in (-1,1):
            base=a+v*.271+right*(.068*side*w)+out*.13*w
            d=a+v*U(.626,.903)+twist*.58+right*side*w*U(.484,.703)+out*w*.51
            bowed(base,d,out,w*U(.079,.139),mat)
def juniper(seed=0,potted=False,tiers=3):
    """Clipped juniper, individually curved shoots over an open radial armature.

    The tree is never sealed with a sphere or cone. Short overlapping sprays
    carry the silhouette. The leader, whorls and branch junctions remain visible
    through the small gaps when the viewer moves around the tree.
    """
    local=R.getstate();R.seed(175900+seed)
    if not potted:
        dims=[(.664,1.368,.948),(1.317,2.102,.877),(2.075,3.662,.826)]
        if tiers==4:
            dims=[(.615,1.219,1.081),(1.082,1.948,.988),(1.834,2.708,.86),(2.609,4.334,.765)]
        trunk=.101
    else:
        dims=[(.124,.65,.539),(.568,1.118,.488),(1.013,1.598,.427),(1.521,2.168,.401)]
        trunk=.053
    height=dims[-1][1]
    sway=U(-.058,.051);seed0=U(-pi,pi)
    def axis(h):
        a=h/height
        return V((sway*a+sin(a*pi*1.114)*.018,.028*sin(pi*a*1.819),h))
    # Flared bole and shallow radial roots. The visible trunk is intentionally
    # short, as in the side views.
    prof=[(-.067,1.821),(.033,1.62),(.133,1.214),(.464,.918),
          (height*.331,.839),(height*.611,.61),(height*.857,.371),(height*.956,.086)]
    rr=[]
    for h,r in prof:
        rr.append([axis(h)+polar(tau*i/10,trunk*r*(1+.077*sin(tau*i*3/10+seed0))) for i in range(10)])
    skin(rr,bark,True,True,True)
    if not potted:
        for i in range(7):
            v=polar(seed0+i*tau/7)
            stemline([axis(.163),v*.15+Z*.049,v*U(.272,.389)-Z*.011],[.049,.059,.011],bark,5)
    baseM=[M['柏荫'],M['柏阴枝'],M['侧柏'],M['柏新叶'],M['柏嫩梢'],M['柏浅梢']]
    for k,(lo,hi,radius) in enumerate(dims):
        crown=k==len(dims)-1;H=hi-lo
        # Slightly inclined annular seams leave a narrow view of the branch stems.
        def shape(t):
            u=t**.879 if crown else t**.884
            f=max(.001,sin(pi*u))**(.804 if crown else .447)
            return radius*f*((1.209-.496*t) if crown else (.878+.225*t))
        def shoot(t,a):
            h=lo+t*H+.026*sin(3*a+seed0+1.263*k)+.014*cos(5*a-1.061*k)
            r=shape(t)*(.995+.016*sin(7*a+seed0)+.032*cos(3*a+2.19*k))
            return axis(h)+polar(a,r)
        main=10 if potted else 14
        for i in range(main):
            a=tau*(i+U(-.182,.176))/main+seed0
            p=axis(lo+.114*H)
            bend=polar(a+.31,radius*.341,H*U(.023,.128))
            mid=p+bend
            end=shoot(.381,a)
            branch=mid.lerp(end,.569)-Z*.044
            r=trunk*U(.196,.332)
            stemline([p,mid,branch,end],[r,r*.898,r*.607,r*.218],bark,5)
            for j in (-1,1):
                nxt=shoot(.727 if j==1 else .204,a+j*.174)
                stemline([branch,branch.lerp(nxt,.62)-Z*.023,nxt],[r*.61,r*.38,r*.091],bark,4)
                # Ramified inner foliage under the bright growing tips.
                vi=nxt-branch
                for f in (0.,.55):
                    origin=branch+vi*f
                    cedar_frond(origin,origin+vi*.643+polar(a+j*.37,.143,.084),polar(a),radius*.136,baseM[W((0,1,1,2))])
        rows=(7 if crown else 5) if not potted else (5 if crown else 4)
        sectors=23 if not potted else 14
        for row in range(rows):
            t0=row/rows;t1=(row+1)/rows
            r=shape(.5*(t0+t1))
            n=max(round(sectors*.48),round(sectors*r/radius))
            for i in range(n):
                a=tau*(i+.527*(row%2)+U(-.131,.131))/n+seed0+k*.218
                o=polar(a)
                q0=shoot(t0,a+.038)
                q1=shoot(min(.998,t1+.019),a-.036)
                mid=shoot((t0+t1)*.5,a)
                rise=normal(q1-q0);nrm=normal(polar(a+pi/2).cross(rise))
                span=max(.131,(q1-q0).length)
                wide=.814*max(.078,tau*r/n)
                foot=q0-nrm*U(.048,.128)-rise*(span*.243)
                tip=q1+nrm*U(.023,.074)+rise*(span*.148)
                # Dark overlapping interior fans and brighter offset branches.
                u=R.random()+.323*(row/rows)+.058*k
                index=1 if u<.18 else 2 if u<.753 else 3 if u<1.257 else 4
                cedar_frond(foot,tip,nrm,wide*U(.77,1.14),baseM[index],not potted and row%2==1)
                for j in (-1,1):
                    v=polar(a+pi/2,wide*j)
                    c=mid-v*.061-nrm*.078-rise*.061
                    d=mid+v*U(.331,.926)+rise*span*U(.204,.676)+nrm*U(.047,.107)
                    color=min(5,max(1,index+W((-1,0,0,0,1,1))))
                    cedar_frond(c,d,nrm,wide*U(.296,.536),baseM[color],False)
                    if not potted and row%2==0:
                        # Thin shoot raised above the coarser base of the spray.
                        e=mid+v*U(.148,.632)+rise*(span*U(-.087,.59))
                        bowed(e,e+(d-e)*.496+o*U(.029,.082)+Z*.038,nrm,wide*U(.061,.116),baseM[min(5,color+1)])
    R.setstate(local)


# ---------------------- drooping scholar trees at the nodes ------------------
def hanging_spray(a,radial,h,wind,stage):
    # Pendulous compound leaves: a long rachis carries alternating pairs of blades,
    # with bent midribs. Every fan is independently turned about its stem.
    side=V((-radial.y,radial.x,0))
    u=U(-.211,.174)
    sweep=U(.108,.438)
    p=[a,a+radial*(sweep*.7)+side*u-Z*(h*.096),
       a+radial*(sweep*1.39)+side*(u*.74)-Z*(h*.374),
       a+radial*(sweep*1.471)+side*(u-.065)-Z*(h*.712)+wind*.5,
       a+radial*(sweep*1.13)+side*(u+.11)-Z*h+wind]
    r=U(.0061,.0113)
    stemline(p,[r,r*.759,r*.631,.0034,.0014],bark,4)
    set0=[M['槐荫'],M['槐叶'],M['槐叶半明'],M['槐向阳叶'],M['槐新叶']]
    lvs=9 if h>1.3 else 7
    color=1 if stage<.25 else 2 if stage<.68 else 3
    theta=U(-pi,pi)
    for q in range(lvs):
        t0=4*(q+U(.068,.329))/lvs
        k=int(t0)
        root=p[k].lerp(p[k+1],t0-k)
        ax=normal(p[k+1]-p[k])
        for j in (-1,1):
            di=normal(polar(theta+.43*q,.864)+radial*.193)
            az=di*j
            z=U(.147,.246)
            tip=root+az*U(.106,.192)+ax*U(.036,.091)-Z*z
            normal0=normal((az+.354*radial)*.57+Z*.442)
            tint=W((0,0,1,-1,-1 if q>.59*lvs else 1))
            bowed(root,tip,normal0,U(.032,.058),set0[max(0,min(4,color+tint))],U(.059,.421),True)
    bowed(p[-2].lerp(p[-1],.93),p[-1]-Z*.138+wind*.288+radial*.07,side,.039,set0[color])
def scholar(seed=0):
    state=R.getstate();R.seed(173514+seed)
    # Rough, slightly leaning trunk and graft junction. Bark texture supplied
    # by the common material, raised longitudinal ridges remain real geometry.
    rings=[];n=22
    for z,dx,dy,rad in [(-.071,0,0,.351),(.037,0,0,.336),(.239,.026,-.043,.261),
        (.841,.011,-.061,.212),(1.331,-.051,.036,.202),(2.113,-.081,.131,.208),
        (2.491,-.076,.126,.206),(2.796,-.011,.071,.352),(2.926,0,0,.319),(3.196,.063,-.082,.189)]:
        rings.append([V((dx,dy,z))+polar(i*tau/n+z*.137,rad*(1+.118*cos(7*tau*i/n)+U(-.047,.047))) for i in range(n)])
    skin(rings,bark,True,True,True)
    for k in range(10):
        a=tau*k/10+U(-.136,.133)
        path=[polar(a+.37,.163,.392),polar(a+.14,.33,.126),polar(a,.568,.058),polar(a-.21,U(.696,.994),-.061)]
        stemline(path,[.076,.126,.084,.046],bark,6)
    for i in (1,4,8,18,20):
        stemline([r[i] for r in rings],[.022,.051,.042,.021,.014,.027,.037,.062,.046,.022],bark,5)
    for j in range(11):
        a=tau*j/11+U(-.119,.138)
        span=U(1.91,2.463)
        height=U(4.367,4.811)
        curve=U(-.427,.544)
        wind=V((-.072,.087,.019))
        major=[V((-.017,.087,2.744)),polar(a+curve*.61,.304,3.012),
               polar(a+curve,.621,3.543),polar(a+curve*.74,span*.626,height-.471),
               polar(a+curve*.38,span*.883,height-.58),
               polar(a,span,height-1.283),polar(a-.184,span*.98,height-2.046)]
        r0=U(.109,.162)
        stemline(major,[r0,r0*.987,r0*.712,r0*.578,r0*.383,r0*.133,.013],bark,8)
        # Secondary forks are attached to the actual crooks in the armature.
        for i in range(6):
            f=(i+.7)/6
            j0=1+min(3,int(4*f));u=(4*f)%1
            src=major[j0].lerp(major[j0+1],u)
            sign=1 if i%2 else -1
            b=a+sign*U(.124,.441)+curve*(1-f)*.449
            r=(.38+.592*f)*span+U(.072,.427)
            z0=height+.428-(r/span)**2*1.139+U(-.239,.293)
            tip=polar(b,r,z0)
            elbow=src.lerp(tip,.578)+Z*U(.174,.481)+polar(b+.5*pi,.132*sign)
            down=tip+polar(b-.043,U(.066,.321),U(-.391,-.264))
            stemline([src,elbow,tip,down],[r0*.309,.028,.014,.008],bark,5)
            for m in range(6):
                theta=b+U(-.19,.19)
                root=elbow.lerp(tip,U(.113,1.)) if m>1 else tip.lerp(down,U(.012,.957))
                q=polar(theta,U(.146,.562),U(-.021,.29))+polar(b+pi/2,U(-.376,.339))
                if m==1:q.z+=.249
                node=root+q
                stemline([root,(root+node)*.5+Z*.086,node],[.012,.008,.006],bark,4)
                h=U(.727,1.51)+max(0.,(r-1.3)*.988)
                h=min(h,max(.477,node.z-U(1.239,1.849)))
                hanging_spray(node,polar(theta),h,wind,U(.05,.771)+max(0,node.z-4)*.276)
                if m%2==0:
                    bp=node+polar(theta+.433,.196,.121)
                    bowed(root,bp,Z,.126,M['槐叶半明'],.483,True)
                    for qi in range(4):
                        foot=root.lerp(node,(qi+1)/5)
                        ve=polar(theta+U(-.946,.951),U(.18,.39),U(-.023,.173))
                        bowed(foot,foot+ve,Z,U(.063,.108),W((M['槐新叶'],M['槐向阳叶'],M['槐叶半明'])),.31,True)
    R.setstate(state)
def animate_crown(ob,offset):
    # Keyframe only two local angles on the living tree, around its root.
    # No handlers, scripts or deforming mesh cache are needed during playback.
    # Linked mesh copies otherwise inherit the action of the first placement.
    # Detach only the new object's action before inserting its local phase.
    if ob.animation_data:ob.animation_data_clear()
    for frame_no in list(range(G.FIRST,G.LAST,19))+[G.LAST]:
        t=frame_no/G.FPS
        v=.5+.5*sin(.532*t+offset)
        rx=(.00097*sin(1.92*t+offset)+.000518*sin(2.793*t+1.94*offset))*(.75+.37*v)
        ry=(.001351*sin(1.41*t+.499+offset)+.00077*sin(2.433*t-1.19))*(.579+.581*v)
        ob.rotation_euler.x=rx;ob.rotation_euler.y=ry
        ob.keyframe_insert(data_path='rotation_euler',index=0,frame=frame_no)
        ob.keyframe_insert(data_path='rotation_euler',index=1,frame=frame_no)
    ob.animation_data.action.name=ob.name+' · 微风'
def planted_rows():
    group('E05  后庭 · 对植整形圆柏')
    # Receipt of each individual tree. First three rows share only data,
    # with distinct rotations and growth. Keep the three doors readable.
    def tree(x,y,k=1,t=3):
        idx=R.randrange(4) if t==3 else 4
        scale=U(.929,1.06)*k
        put(('juniper',idx),'圆柏 · '+('北' if x<0 else '南')+'行 %02d'%(len(stems)+1),partial(juniper,idx,False,t),
            x,y,-.016,U(-pi,pi),(scale*U(.918,1.072),scale*U(.938,1.051),k*U(.923,1.092)))
        stems.append((x,y,scale))
    for s in (-1,1):
        for y in (22.636,31.931,37.446,42.073,49.137,53.823,59.612,68.836,76.404,83.289):
            tree(s*26.417,y,1.102)
        for y in (13.967,21.348,31.632,37.231,41.83,49.339,54.413,59.942,68.806,74.071,79.579):
            tree(s*14.38,y,.902 if y<16 else .981)
        for y in (34.742,39.962,51.18,56.487):
            tree(s*18.292,y,.923)
            tree(s*22.331,y,.938)
        for y in (34.808,39.981,50.47,55.562):tree(s*10.162,y,.927)
        for x in (6.634,10.572):tree(s*x,14.079,.815)
        # Paired rows in the east plate, flanking the low central access step.
        for x in (6.304,10.226,14.218):tree(s*x,85.554,.833)
        for x,y in [(17.39,91.496),(22.59,91.473),(26.018,89.663),
                    (10.146,100.949),(22.541,101.43),(9.671,108.14),(18.302,109.047)]:
            tree(s*x,y,1.073,4 if y>95 else 3)
    group('E06  后庭 · 树圈内垂枝槐')
    for j in (-1,1):
        for k,y in enumerate((centres[0],centres[4])):
            idx=(k+int(j>0))%2
            ob=put(('scholar',idx),('北' if j<0 else '南')+('庭西' if not k else '庭东')+' · 龙爪槐',
                   partial(scholar,idx),j*CX,y,.281,U(-pi,pi),(1.136,1.101,1.077 if j<0 else 1.034))
            animate_crown(ob,1.488*j+.799*k)


# -------- Generated coverage for fine scale leaves on the curved sprays --------
uv_records=[]
spray_index={}
def atlas_uv(object_data):
    """Only sprays use this atlas. Bole and woody branches have metre coordinates."""
    if uv_records:
        import numpy as np
        vertex_uv=np.zeros((len(object_data.vertices),2),dtype=np.float32)
        for start,uv in uv_records:
            vertex_uv[start:start+len(uv)]=uv
        corner_id=np.empty(len(object_data.loops),dtype=np.int32)
        object_data.loops.foreach_get('vertex_index',corner_id)
        surface=object_data.uv_layers.new(name='圆柏细梢')
        surface.data.foreach_set('uv',vertex_uv[corner_id].ravel())
        uv_records.clear()
def scale_leaf_atlas():
    # Direct botanical strokes in UV space, not a photograph, impostor tree or
    # billboard. One texture resolves only the millimetre-scale leaflets of a
    # single twig. The silhouette and world-scale branches remain geometric.
    import numpy as np
    size=512
    state=R.getstate();R.seed(1785024)
    pixels=np.zeros((size,size,4),dtype=np.float32)
    def twig(start,end,t,shade):
        p0,q0=start;p1,q1=end
        x0=p0*size-0.5;y0=q0*size-0.5
        x1=p1*size-0.5;y1=q1*size-0.5
        t*=size
        xlo=max(0,int(min(x0,x1)-t-2));xhi=min(size,ceil(max(x0,x1)+t+2))
        ylo=max(0,int(min(y0,y1)-t-2));yhi=min(size,ceil(max(y0,y1)+t+2))
        if xhi<=xlo or yhi<=ylo:return
        y,x=np.mgrid[ylo:yhi,xlo:xhi]
        u=x1-x0;v=y1-y0
        f=np.clip(((x-x0)*u+(y-y0)*v)/max(1.e-4,u*u+v*v),0.,1.)
        d=np.sqrt((x-x0-f*u)**2+(y-y0-f*v)**2)
        amount=np.clip(t*(1-.671*f)-d+.487,0,1)
        sub=pixels[ylo:yhi,xlo:xhi]
        ao=shade*(.76+.212*f)*np.clip(1.11-.217*d/t,.49,1.)
        for j,s in enumerate((.927,1.,.784)):
            sub[:,:,j]*=1-amount
            sub[:,:,j]+=ao*s*amount
        sub[:,:,3]=np.maximum(sub[:,:,3],amount)
    def branch(root,tip,r,depth,shade,az):
        u=tip[0]-root[0];v=tip[1]-root[1]
        bend=U(-.189,.177)
        def interp(t):
            f=sin(pi*t)*bend
            return root[0]+u*t-v*f,root[1]+v*t+u*f
        p=root
        count=6 if depth>=2 else 3 if depth==1 else 1
        for j in range(count):
            x=interp((j+1)/count)
            twig(p,x,r*(1-.587*j/count),shade)
            p=x
        if depth==0:return
        count=(0,4,6,9)[depth]
        for j in range(count):
            for side in (-1,1):
                t=(j+U(.399,.932))/count
                p=interp(t)
                if depth==3:
                    rr=U(.393,.504)*(.39+.61*sin(pi*t)**.651)
                    d=(p[0]+side*rr,p[1]+min(1.-p[1],U(.129,.281))*.708)
                    d=(min(.934,max(.077,d[0])),d[1])
                else:
                    k=U(.146,.452)*(1-.602*t)
                    ang=side*U(.28,1.22)
                    d=(p[0]+(u*cos(ang)-v*sin(ang))*k,p[1]+(v*cos(ang)+u*sin(ang))*k)
                branch(p,d,r*(.71 if depth==3 else .626),depth-1,U(.51,.98)*(.8+.244*t),side)
    # Several shoots are allowed to overlap, preserving holes between terminal scales.
    branch((.485,.022),(.519,.927),.0183,3,.464,0)
    branch((.483,.046),(.446,.963),.0146,3,.548,0)
    R.setstate(state)
    im=bpy.data.images.new('E · 圆柏小枝叶片覆盖率（程序生成）',width=size,height=size,alpha=True,float_buffer=False)
    im.alpha_mode='CHANNEL_PACKED'
    im.colorspace_settings.name='Non-Color'
    im.pixels.foreach_set(pixels.ravel())
    im.update();im.pack()
    return im
def twig_materials():
    if spray_index:return
    atlas=scale_leaf_atlas()
    for label in ('柏荫','柏阴枝','侧柏','柏新叶','柏嫩梢','柏浅梢'):
        h=G.specs[G.mats[M[label]].name][0]
        idx=G.material('E04  圆柏细梢 · '+label,h,.721,0,0);spray_index[M[label]]=idx
        ma=G.mats[idx];nt=ma.node_tree
        p=nt.nodes.get('Principled BSDF');p.location=(50,410)
        p.inputs['Specular IOR Level'].default_value=.218
        target=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        target.location=(818,312)
        nt.links.remove(next(e for e in nt.links if e.to_node==target))
        def new(node_type,x,y):
            n=nt.nodes.new('ShaderNode'+node_type);n.location=(x,y);return n
        im=new('TexImage',-1048,297);im.image=atlas
        im.interpolation='Linear';im.extension='CLIP'
        col=new('MixRGB',-731,393);col.blend_type='MULTIPLY'
        col.inputs[0].default_value=1
        col.inputs[1].default_value=(*(c*2.177 for c in G.rgb(h)),1.)
        nt.links.new(im.outputs['Color'],col.inputs[2])
        rand=new('ObjectInfo',-956,-178);var=new('MapRange',-633,-158)
        var.inputs[3].default_value=.839;var.inputs[4].default_value=1.237
        nt.links.new(rand.outputs['Random'],var.inputs[0])
        v=new('VectorMath',-317,469);v.operation='SCALE'
        nt.links.new(col.outputs[0],v.inputs[0]);nt.links.new(var.outputs[0],v.inputs['Scale'])
        nt.links.new(v.outputs[0],p.inputs['Base Color'])
        tr=new('BsdfTranslucent',37,603);nt.links.new(v.outputs[0],tr.inputs['Color'])
        veil=new('MixShader',318,544);veil.inputs[0].default_value=.217
        nt.links.new(p.outputs[0],veil.inputs[1]);nt.links.new(tr.outputs[0],veil.inputs[2])
        zero=new('BsdfTransparent',285,722)
        cov=new('Math',-274,209);cov.operation='GREATER_THAN';cov.inputs[1].default_value=.285
        nt.links.new(im.outputs['Alpha'],cov.inputs[0])
        mix=new('MixShader',567,432);nt.links.new(cov.outputs[0],mix.inputs[0])
        nt.links.new(zero.outputs[0],mix.inputs[1]);nt.links.new(veil.outputs[0],mix.inputs[2])
        nt.links.new(mix.outputs[0],target.inputs['Surface'])


# ---------------- Forecourts, jardinières and openwork flower fence ----------
def annular(poly,m,n=48,breaks=False):
    # Turned masonry, closed at both radial ends. Rebate faces are real.
    count=n if breaks else 1
    for k in range(count):
        steps=3 if breaks else n
        t0=k*tau/n+.00126 if breaks else 0.
        da=tau/n-.00252 if breaks else tau
        rings=[]
        for i in range(steps+1):
            a=t0+da*i/steps
            rings.append([(cos(a)*r,sin(a)*r,z) for r,z in poly])
        # A section oriented in R-Z is extruded around +Theta.
        area=sum(poly[j-1][0]*poly[j][1]-poly[j][0]*poly[j-1][1] for j in range(len(poly)))
        skin(rings,m,True,breaks,False,area>0)
def tree_well():
    cyl(0,0,-.026,2.312,.229,limestone,48)
    annular([(1.985,.137),(2.338,.137),(2.351,.214),(2.323,.259),(1.985,.26)],stone,24,True)
    annular([(2.03,.219),(2.255,.219),(2.256,.387),(2.036,.387)],deep,48)
    annular([(1.997,.319),(2.277,.323),(2.313,.369),(2.311,.406),(2.274,.436),(2.019,.426)],cream,24,True)
    cyl(0,0,.202,2.043,.097,M['藓下棕壤'],48)
    for i in range(60):
        a=tau*i/60;rr=U(1.893,1.979)
        orb(*polarpt(0,0,.299,rr,a),U(.069,.109),U(.071,.131),U(.037,.063),
            W((grey,limestone,slate,deep)),7,3,0,a)
def ornamental_pedestal():
    for z,w,h,m in [(.079,.837,.158,limestone),(.172,.776,.051,lite),(.245,.707,.104,stone),
                   (.301,.742,.063,cream),(.54,.651,.464,stone),(.773,.716,.073,limestone),
                   (.814,.747,.034,deep),(.862,.803,.064,lite),(.925,.714,.077,stone)]:
        cube(0,0,z,w,w,h,m)
    for j in range(4):
        frame(0,0,0,j*pi/2)
        cube(0,-.324,.533,.533,.024,.329,deep)
        cube(0,-.342,.537,.466,.026,.278,limestone)
        for sign in (-1,1):
            cube(.241*sign,-.345,.536,.022,.038,.296,lite)
            cube(0,-.345,.536+sign*.152,.501,.04,.021,lite)
            line([(sign*.014,-.364,.532),(sign*.11,-.369,.581),(sign*.183,-.366,.544)],
                 [.023,.046,.009],stone,5)
        orb(0,-.368,.529,.046,.034,.064,lite,8,4)
    frame()
    # Shallow fluted bowl below the trained plant.
    lathe(0,0,.937,[(0,.279),(.057,.284),(.083,.228),(.155,.169),
               (.191,.199),(.23,.319),(.269,.373),(.346,.384)],stone,24,1,.043)
    lathe(0,0,1.27,[(0,.385),(.044,.398),(.081,.378),(.107,.346)],celadon,24)
    cyl(0,0,1.358,.335,.029,M['藓下棕壤'],24)
def circular_railing():
    # The printed views show a low circular enclosure in the central node of
    # each path. It is represented as a planted parterre with a pierced border.
    cyl(0,0,-.023,2.821,.129,limestone,64)
    annular([(2.47,.071),(2.842,.071),(2.853,.107),(2.829,.138),
             (2.734,.171),(2.701,.22),(2.688,.324),(2.469,.324)],stone,32,True)
    annular([(2.419,.297),(2.734,.298),(2.782,.373),(2.755,.406),(2.421,.402)],lite,32,True)
    cyl(0,0,.1,2.448,.232,M['藓下棕壤'],48)
    r=2.563
    for h,d,m in [(.423,.055,bronze),(.517,.021,bronzelight),(.96,.021,bronze),(1.039,.046,bronze)]:
        line([polar(tau*i/96,r,h) for i in range(97)],d,m,6)
    n=14
    for i in range(n):
        a=tau*i/n;v=polar(a,r)
        x,y=v.x,v.y
        lathe(x,y,.409,[(0,.104),(.081,.115),(.142,.076),(.194,.052),(.403,.04),
              (.572,.065),(.636,.092),(.68,.071),(.706,.044),(.811,.036)],bronze,10)
        lathe(x,y,1.187,[(0,.056),(.056,.072),(.108,.057),(.179,.025)],bronzelight,8)
        orb(x,y,1.347,.038,.038,.065,gold,8,5)
        # Paired loops and a leaf finial fill the interval between posts.
        v=polar(a+pi/n,r-.006);frame(v.x,v.y,0,a+pi/n+pi/2)
        w=2*r*sin(pi/n)*.5
        for side in (-1,1):
            pts=[(side*dx*w,(dx*w)**2/(r*2),z) for dx,z in [(0,.542),(.32,.658),(.72,.665),
                 (.829,.788),(.737,.881),(.603,.856),(.546,.753)]]
            line(pts,.019,bronzelight,6)
            line([(side*.38*w,.01,.619),(side*.171*w,.007,.739),(side*.222*w,.003,.901),
                  (side*.411*w,.017,1.027)],[.022,.024,.022,.017],bronze,5)
            line([(side*.867*w,.042,.439),(side*.81*w,.038,.524),(side*.976*w,.057,.685)],.024,bronze,6)
        line([(0,0,.465),(0,0,.689),(0,0,.931),(0,0,1.031)],.021,bronze,6)
        orb(0,-.005,.793,.061,.039,.134,bronzelight,8,5)
        if i%2==0:
            line([(-.328,.009,1.042),(-.23,0,1.156),(0,0,1.191),(.23,0,1.156),(.328,.009,1.042)],.022,bronze,6)
            orb(0,-.019,1.145,.056,.038,.066,gold,7,4)
        frame()
def stonework():
    group('E03  后庭 · 树圈与圆柏盆座')
    for side in (-1,1):
        for j in (0,4):
            x=side*CX;y=centres[j]
            put('well',('北' if side<0 else '南')+'庭 · 槐树圈',tree_well,x,y)
            for k in range(4):
                a=pi*.25+k*pi*.5
                r=2.612
                u=x+r*cos(a);v=y+r*sin(a)
                put('pot','树圈 · 转角盆座',ornamental_pedestal,u,v,0,a+pi/2)
                put('bonsai','盆栽小圆柏',partial(juniper,11,True),u,v,1.352,
                    U(-pi,pi),(U(.689,.761),U(.682,.748),U(.636,.769)))
    group('E04  后庭 · 中央圆坛与镂空铜栏')
    for s in (-1,1):
        put('ring',('北' if s<0 else '南')+'庭 · 中央圆坛与花栏',circular_railing,s*CX,centres[2])


# ---------------- Tiny beds and mixed short grasses --------------------------
def peony(center,rad,mat,pale,axis):
    q=normal(axis.cross(Y),X);u=axis.cross(q)
    for row,n in [(0,8),(1,6),(2,5)]:
        for j in range(n):
            a=tau*(j+.494*row+U(-.067,.067))/n
            c=cos(a)*q+sin(a)*u
            v=axis.cross(c)
            d=rad*U(.847,1.037)
            t=d*(.955-.297*row)
            w=d*(.378-.098*row)
            root=center+v*U(-.016,.016)-axis*d*.102
            low=center+c*t*.434+axis*d*.037
            end=center+c*t+axis*d*U(.214+.147*row,.366+.209*row)
            p=[root,low-v*w*.584,end-v*w*.917,end+axis*w*.297,
               end+v*w*.993,low+v*w*.586,center+c*t*.736+axis*.006]
            add(p,[(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)],mat if j%3 or row==0 else pale,True)
    orb(*(center+axis*rad*.363),rad*.247,rad*.219,rad*.198,M['菊蕊'],7,4)
def flowering_shrub(index):
    local=R.getstate();R.seed(1886+index)
    mat,pale=[('绣红','粉红'),('粉红','藕粉'),('藕粉','象牙'),('象牙','藕粉')][index%4]
    for k in range(7):
        a=tau*k/7+index
        d=polar(a);j=polar(a+pi/2)
        base=polar(a,.071,-.046)
        h=U(.343,.653)
        c=d*U(.216,.335)+Z*h
        middle=base.lerp(c,.473)+j*.05
        stemline([base,middle,c],[.013,.009,.004],M['牡丹叶'],4)
        for k1 in range(3):
            t=.609*k1/3+.167
            q=base.lerp(c,t)+j*.028
            for sg in (-1,1):
                tip=q+d*U(.069,.132)+j*sg*U(.088,.169)+Z*U(-.061,.174)
                stemline([q,tip],[.004,.0021],M['牡丹叶'],3)
                for ang in (-1,0,1):
                    dest=tip+d*.061+j*.058*ang+Z*U(-.044,.05)
                    bowed(q.lerp(tip,.663),dest,Z,U(.026,.041),M[W(('牡丹叶','牡丹青','草深'))],U(.133,.329),True)
        # Flowering and non-flowering branches intermingle in the same bush.
        if k in (1,4) or (k==2 and index%2):
            axis=normal(Z*.849+d*U(.109,.619))
            peony(c,U(.082,.135),M[mat],M[pale],axis)
        else:
            for i in (-1,1):
                bowed(c-(c-middle)*.177,c+d*.129+j*.079*i+Z*.073,Z,.046,M['牡丹青'],.282,True)
    R.setstate(local)
def beds():
    group('E07  后庭 · 花坛与树下小花')
    for side in (-1,1):
        for idx,y0 in enumerate([centres[0],centres[2],centres[4]]):
            x0=side*CX
            for band,(r,n,h) in enumerate(((2.013,16,.50),(1.363,13,.748),(.743,7,1.),(.22,2,1.13)) if idx==1 else ((1.631,14,.47),(1.174,8,.495))):
                for j in range(n):
                    a=tau*(j+.497*band+U(-.129,.129))/n
                    r1=r+U(-.116,.081)
                    idx1=(band+int(j%3==0)+int(side<0)*2+1)%4
                    h1=U(.841,1.158)*h
                    put(('flower',idx1),'树畔花丛' if idx!=1 else '圆坛 · 月季与牡丹',partial(flowering_shrub,idx1),
                        x0+r1*cos(a),y0+r1*sin(a),.307 if idx==1 else .273,U(-pi,pi),
                        (h1+.193,h1+.193,h1))
def grass_material():
    # Fine mottling in the sward sits below the geometry of individual tufts.
    if '地被' in M:return
    idx=G.material('E05  后庭 · 低草地','626F39',.89,0,0)
    M['地被']=idx
    ma=G.mats[idx];nt=ma.node_tree
    p=nt.nodes.get('Principled BSDF');p.inputs['Specular IOR Level'].default_value=.14
    def node(n,x,y):
        k=nt.nodes.new('ShaderNode'+n);k.location=(x,y);return k
    co=node('TexCoord',-1472,77)
    def field(freq,detail,row):
        n=node('TexNoise',-1232,row);nt.links.new(co.outputs['Object'],n.inputs['Vector'])
        n.inputs['Scale'].default_value=freq;n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=.643
        return n.outputs['Fac']
    broad=field(.694,5.014,411);fine=field(26.7,3.647,-29)
    grain=node('MixRGB',-907,416);grain.inputs[0].default_value=.517
    nt.links.new(broad,grain.inputs[1]);nt.links.new(fine,grain.inputs[2])
    color=node('ValToRGB',-663,417)
    cols=[(.169,'263117'),(.396,'404C23'),(.525,'626A35'),(.614,'798044'),(.779,'9E904D')]
    for i,(pos,h) in enumerate(cols):
        cs=color.color_ramp.elements
        key=cs[i] if i<2 else cs.new(pos)
        key.position=pos;key.color=(*G.rgb(h),1)
    nt.links.new(grain.outputs[0],color.inputs[0]);nt.links.new(color.outputs[0],p.inputs['Base Color'])
    b=node('Bump',-623,-97);b.inputs['Distance'].default_value=.034;b.inputs['Strength'].default_value=.457
    nt.links.new(fine,b.inputs['Height']);nt.links.new(b.outputs[0],p.inputs['Normal'])
def turf_patch(index,big=True):
    local=R.getstate();R.seed(13167+index+int(big)*927)
    for i in range(48 if big else 10):
        base=V((U(-.925,.925),U(-.957,.957),-.022)) if big else polar(U(0,tau),U(.016,.277),-.021)
        h=U(.056,.144) if big else U(.086,.207)
        for j in range(7):
            a=U(0,tau)
            spread=polar(a,U(.017,.093));up=Z*(U(.54,1.219)*h)
            side=polar(a+pi/2,U(.004,.0116));r=base+spread*.166
            tip=r+spread+up
            bend=r+spread*.28+up*.59
            add([r-side,r+side,bend+side*.681,tip,bend-side*.73],
                [(0,1,2,4),(2,3,4)],M[W(('草深','草尖','草青','草青','松下草'))],True)
        if i%19==9 and not big and index%3==1:
            p=base+Z*h*1.3
            stemline([base,p],[.004,.002],M['草深'],4)
            for j in range(5):
                a=tau*j/5;di=polar(a,.029,.006);side=polar(a+pi/2,.012)
                add([p,p+di-side,p+di*1.216,p+di+side],[(0,1,2,3)],M['野花'],True)
    R.setstate(local)

def open_ground(x,y,gap=0):
    q=abs(x)
    if y<12.27+gap or y>YEND-.18-gap or q>XEND-.05-gap:return False
    if y<22.+gap and q<4.724+gap:return False
    if (22.-gap<y<31.739+gap or 59.207-gap<y<84.678+gap) and q<12.863+gap:return False
    if 31.39-gap<y<59.94+gap and q<8.318+gap:return False
    if 84.271-gap<y<86.402+gap and q<10.12+gap:return False
    if abs(y-93.928)<.471+gap and q>7.721-gap:return False
    for y0,r in zip(centres,radii):
        if (q-CX)**2+(y-y0)**2<(r+gap)**2:return False
    for x0,y0,u,v,L,w in paths:
        t=max(0,min(L,(x-x0)*u+(y-y0)*v))
        if (x-x0-u*t)**2+(y-y0-v*t)**2<(w*.5+gap)**2:return False
    return True
def groundcover():
    group('E08  后庭 · 草叶与零星野花')
    for i in range(-14,14):
        x=(i+.5)*1.989
        for j in range(52):
            y=13.09+j*1.994
            if not open_ground(x,y,1.343):continue
            idx=R.randrange(5)
            put(('grass',idx),'细草 · 坪',partial(turf_patch,idx,True),
                x,y,0,pi*.5*R.randrange(4),(U(.889,1.044),U(.907,1.011),U(.749,1.231)))
    for j in range(625):
        x=U(-XEND,XEND);y=U(12.21,YEND)
        if not open_ground(x,y,.378):continue
        idx=R.randrange(6)
        put(('sedge',idx),'细草 · 丛',partial(turf_patch,idx,False),x,y,0,U(-pi,pi),
            (U(.744,1.04),U(.772,1.015),U(.747,1.113)))




def build(g):
    """Build the two side parterres and the east approach on the common datum."""
    assert g is G
    samples.clear();objects.clear();counts.clear();paths.clear();stems.clear();prints.clear()
    R.seed(17831759);frame()
    setup();twig_materials();grass_material()
    baseworks()
    stonework()
    planted_rows()
    beds()
    groundcover()
    frame()
    assert not G.pts
    return dict(objects=len(objects),meshes=len(samples),families=counts.copy(),axial_trees=len(stems),circles=10)
