"""Shared metre frame, surveyed constraints, materials and construction primitives.
Blender background or imported by the geometry modules, 1 blender unit = 1 m.
"""
import bpy, sys, os, math, random, json, time
from pathlib import Path
from math import sin,cos,atan2,pi,tau,sqrt,radians,exp
from mathutils import Vector as V
from collections import defaultdict
assert bpy.app.background
ROOT=Path(__file__).resolve().parents[1]
W=ROOT/'work'
s=bpy.context.scene
s.unit_settings.system='METRIC'
rng=random.Random(1759); U=rng.uniform
def lerp(a,b,t):return a+(b-a)*t
def rgb(h):return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
mats=[]

specs={}
def material(n,h,r=.56,metal=0,grain=0,emit=0):
    m=bpy.data.materials.new(n)
    m.diffuse_color=(*rgb(h),1);m.roughness=r;m.metallic=metal
    if not m.node_tree:m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
    if emit:
        p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=emit
    mats.append(m);specs[m.name]=(h,r,metal,grain,emit)
    return len(mats)-1
# Palette assignments. Detail shaders added after building the geometry.
stone=material('01a　玉石 · 石柱与栏板','DCD6C6',.51,0,1)
lite=material('01b　玉石 · 透雕','E8E4D5',.46,0,1)
deep=material('01c　浅驼 · 雕花衬板','B3A893',.6,0,1)
grey=material('01d　花岗岩 · 压沿','8E897D',.68,0,1)
wall=material('02a　胭脂粉墙 · 灰泥','D59C8C',.77,0,2)
inset=material('02b　青灰 · 装饰条','9EACA4',.52,0,1)
teal=material('03a　琉璃 · 翠绿滴水','187357',.26,.06,3)
jade=material('03b　琉璃 · 翠釉','328461',.25,.05,3)
roof=material('03c　琉璃 · 底瓦','143940',.35,.08,3)
tile=material('03d　琉璃 · 蓝筒瓦','1B5360',.29,.08,3)
tile2=material('03e　琉璃 · 孔雀蓝','1E5E6A',.29,.08,3)
eavegold=material('03f　琉璃 · 蜜蜡','BE7829',.28,.04,3)
gold=material('04a　铜胎 · 薄金','B58842',.345,.94,4)
bronze=material('04b　古铜 · 青铜构件','83583B',.369,.87,4)
oxide=material('04c　阴刻 · 沉乌','412921',.51,.79,4)
patina=material('04d　铜绿 · 锈斑','427765',.596,.22,4)
dark=material('04e　古铜 · 暗色','422F25',.382,.82,4)
copper=material('04f　红铜 · 兽首','985C3D',.351,.95,4)
bronzelight=material('04g　红铜 · 抛磨','B77850',.271,.96,4)
eye=material('04h　乌铜 · 明瞳','1C1816',.225,.72,4)
shadow=material('04i　铜管内膛','131916',.8)
glass=material('05a　窗玻璃 · 微青','837F76',.108,.06,5)
pane=material('05b　窗玻璃 · 浅','918F85',.13,.06,5)
rock=material('01e　水蚀石','858475',.78,0,6)
water=material('06a　池水 · 盈光','5C9694',.044,0,7)
jet=material('06b　喷泉 · 水珠','B3DCDD',.059,0,7)
foam=material('06c　水花 · 气沫','CFDDDC',.191,0,7)
wood=material('07a　楠木 · 清漆','825533',.405,0,8)
redwood=material('07b　木作 · 丹漆','692D1C',.351,0,8)
timber=material('07c　木作 · 深色硬木','4C3126',.456,0,8)
brick=material('02c　青砖 · 砌体','787670',.735,0,2)
slate=material('01f　青石','646B68',.616,0,1)
limestone=material('01g　灰白石','C6BEAD',.526,0,1)
marble=material('01h　汉白玉 · 宽袍','D7D6C9',.509,0,1)
cream=material('01i　汉白玉 · 细刻','E6DDC5',.483,0,1)
rose=material('02d　粉色灰泥 · 深','BA7668',.766,0,2)
wetstone=material('01j　玉石 · 浸水','BBB9A6',.294,0,1)
umber=material('02e　赭石 · 线脚','8C5D3C',.662,0,2)
celadon=material('03g　琉璃 · 青瓷','7FADA1',.283,.03,3)
paves=[material('08-%02d　甬道石'%i,x,.665,0,1) for i,x in enumerate(['A0998C','B3AA9E','BCB3A6','B4AA98','AEA495','AEA899','BAB5AA'])]
bark=material('09a　槐皮','493B29',.88,0,6)
leaves=[material('09-%02d　园叶'%i,x,.69,0,9) for i,x in enumerate(['273A21','35491B','4B6527','637F33','81943D','9AA248'])]
ZODIAC='鼠牛虎兔龙蛇马羊猴鸡狗猪'
HOURS='子丑寅卯辰巳午未申酉戌亥'
FPS=24;FIRST=1;LAST=1440
EDGES=((2.53,-18.93),(9.84,-23.43))
BASIN=(0.,-28.73,1.235)
POOL_Z=.185
SEAT_Z=1.342
seats=[]
for side,names in ((1,'鼠虎龙马猴狗'),(-1,'牛兔蛇羊鸡猪')):
    for i,name in enumerate(names):
        t=(i+.5)/6
        x=side*lerp(EDGES[0][0],EDGES[1][0],t);y=lerp(EDGES[0][1],EDGES[1][1],t)
        seats.append(dict(name=name,idx=ZODIAC.index(name),side=side,place=i,
                          origin=(x,y,SEAT_Z),yaw=atan2(-x,y-BASIN[1]),axis=-side*atan2(EDGES[0][1]-EDGES[1][1],EDGES[1][0]-EDGES[0][0])))
cols={}
def group(n):
    global col
    if n not in cols:
        col=bpy.data.collections.new(n);s.collection.children.link(col);cols[n]=col
    col=cols[n]
# Local horizontal frame + material-tagged mesh batches.
org=V((0,0,0));ca=1;sa=0
def frame(x=0,y=0,z=0,a=0):
    global org,ca,sa
    org=V((x,y,z));ca=cos(a);sa=sin(a)
def world(v):
    x,y,z=v;return (org.x+ca*x-sa*y,org.y+sa*x+ca*y,org.z+z)
pts=[];faces=[];mi=[];sm=[]
def add(v,f,m,smooth=False):
    k=len(pts);pts.extend([world(x) for x in v]);faces.extend([tuple(k+i for i in face) for face in f]);mi.extend([m]*len(f));sm.extend([smooth]*len(f))
def flush(name,bevel=0,center=None):
    if not pts:return
    me=bpy.data.meshes.new(name)
    cen=V(center) if center else V((0,0,0))
    me.from_pydata(pts if not center else [V(p)-cen for p in pts],[],faces)
    tab={j:i for i,j in enumerate(sorted(set(mi)))}
    for j in tab:me.materials.append(mats[j])
    me.polygons.foreach_set('material_index',[tab[x] for x in mi]);me.polygons.foreach_set('use_smooth',sm);me.update()
    o=bpy.data.objects.new(name,me);col.objects.link(o);o.location=cen
    if bevel:
        b=o.modifiers.new('石材倒角','BEVEL');b.width=bevel;b.segments=2;b.limit_method='ANGLE';b.angle_limit=.62;b.harden_normals=True
    pts.clear();faces.clear();mi.clear();sm.clear();return o
def cube(x,y,z,w,d,h,m=stone,ang=0):
    u,v=w/2,d/2;l=h/2;c=cos(ang);q=sin(ang)
    poly=[(x+c*a-q*b,y+q*a+c*b,z+t) for t in (-l,l) for a,b in [(-u,-v),(u,-v),(u,v),(-u,v)]]
    add(poly,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],m)
def prism(poly,a,b,m,vertical=False):
    n=len(poly)
    if sum(poly[i-1][0]*poly[i][1]-poly[i][0]*poly[i-1][1] for i in range(n))<0:poly=poly[::-1]
    v=[(x,-t,z) if vertical else (x,z,t) for t in [a,b] for x,z in poly]
    add(v,[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)],m)
def frieze(poly,y,dep,m):prism(poly,-y-dep/2,-y+dep/2,m,True)
def skin(rings,m,loop=True,caps=False,smooth=True,flip=False):
    n=len(rings[0]);fs=[]
    for j in range(len(rings)-1):
        for i in range(n if loop else n-1):
            k=j*n+i;l=j*n+(i+1)%n;fs.append((k,l,l+n,k+n))
    if caps:fs.extend([tuple(range(n-1,-1,-1)),tuple(range(n*(len(rings)-1),n*len(rings)))])
    add([p for row in rings for p in row],[f[::-1] for f in fs] if flip else fs,m,smooth)
def lathe(x,y,z,prof,m=stone,n=24,fy=1,flute=0):
    skin([[(x+cos(a)*r*(1+flute*cos(12*a)),y+sin(a)*r*fy*(1+flute*cos(12*a)),z+h) for a in [tau*i/n for i in range(n)]] for h,r in prof],m,True,True)
def cyl(x,y,z,r,h,m,n=24):lathe(x,y,z,[(0,r),(h,r)],m,n)
def orb(x,y,z,rx,ry,rz,m,n=12,v=8,tilt=0,turn=0):
    rings=[]
    for j in range(v+1):
        b=pi*(j/v-.5)*.997;row=[]
        for i in range(n):
            a=tau*i/n;u=rx*cos(b)*cos(a);q=ry*cos(b)*sin(a);t=rz*sin(b)
            u,t=u*cos(tilt)+t*sin(tilt),t*cos(tilt)-u*sin(tilt)
            row.append((x+u*cos(turn)-q*sin(turn),y+q*cos(turn)+u*sin(turn),z+t))
        rings.append(row)
    skin(rings,m,True,True)
def line(path,r,m,n=8):
    path=[V(p) for p in path];radii=r if isinstance(r,list) else [r]*len(path)
    rings=[];u=None
    for i,p in enumerate(path):
        a=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        if u is None or abs(a.dot(u))>.96:u=a.orthogonal().normalized()
        u=(u-u.dot(a)*a).normalized();v=a.cross(u);rr=radii[i]
        rings.append([p+rr*(cos(tau*j/n)*u+sin(tau*j/n)*v) for j in range(n)])
    skin(rings,m,True,True)
def rod(a,b,r,m,n=8):line([a,b],r,m,n)
def arc(x,y,z,rx,rz,r,m,a=0,b=tau,n=28):
    line([(x+rx*cos(t),y,z+rz*sin(t)) for t in (a+(b-a)*i/n for i in range(n+1))],r,m)
def loop(x,y,z,rx,ry,r,m):
    line([(x+rx*cos(tau*i/40),y+ry*sin(tau*i/40),z) for i in range(41)],r,m,6)
def flower(x,y,z,r,m=lite,k=8):
    for i in range(k):
        t=tau*i/k;orb(x+sin(t)*r*.56,y,z+cos(t)*r*.56,r*.19,r*.17,r*.47,m,8,4,t)
    orb(x,y-r*.12,z,r*.33,r*.24,r*.33,gold if r>.16 else stone,10,5)
def curl(x,y,z,w,h,r,m,rev=1):
    path=[];rs=[]
    for i in range(27):
        t=i/26;a=t*pi*2.36;q=(1-t)**1.1
        path.append((x+rev*w*q*cos(a),y-.05*t,z+h*q*sin(a)));rs.append(r*(1.28-.93*t))
    line(path,rs,m,7)
def fan(x,y,z,w,h,m):
    for i in range(-5,6):
        a=i*.242
        end=V((x+w*sin(a),y-.05,z+h*(.20+.8*cos(a))))
        start=V((x+.09*w*sin(a),y,z))
        line([start,start.lerp(end,.55)+V((0,-.05,0)),start.lerp(end,.88),end],[.039*w,.105*w,.12*w,.025*w],m,8)
    arc(x,y-.025,z+.2*h,w,h*.8,w*.041,stone,.35,pi-.35,24)
def urn(x,y,z,k=1,m=stone):
    lathe(x,y,z,[(a*k,b*k) for a,b in [(0,.26),(.09,.27),(.15,.16),(.26,.12),(.31,.23),(.45,.3),(.61,.26),(.75,.15),(.8,.23),(.86,.2),(.88,.12)]],m,24,1,.07)
    orb(x,y,z+k*.98,k*.125,k*.125,k*.17,m)
    cyl(x,y,z+.785*k,.23*k,.033*k,gold)
def stripe(x,y,z,w,d,h,m=stone):cube(x,y-d/2,z,w,d,h,m)
def edge(x,y,z,w,scale=1):
    for dz,dep,h,extra,ma in [(-.33,.16,.21,.1,stone),(-.21,.23,.08,.18,deep),(-.124,.31,.105,.33,lite),(.013,.445,.18,.49,stone),(.144,.49,.08,.62,lite),(.218,.375,.064,.43,deep)]:
        stripe(x,y,z+dz*scale,w+extra*scale,dep*scale,h*scale,ma)
def pillar(x,y,z,h,w):
    k=h/5.1
    for t in range(4):
        a=z+(.41+t*1.015)*k
        stripe(x,y,a+.49*k,w,.235,.98*k,stone)
        stripe(x,y-.238,a+.48*k,w*.73,.048,.755*k,lite)
        stripe(x,y-.04,a,w*1.18,.322,.087*k,deep)
        stripe(x,y-.04,a+.077*k,w*1.13,.335,.056*k,lite)
    for j in [-1,1]:
        curl(x+j*w*.31,y-.335,z+4.69*k,.19*k,.178*k,.048*k,lite,j)
    flower(x,y-.35,z+4.57*k,.225*k)
    for zz,ww,hh,dd in [(0.13,1.35,.26,.32),(.33,1.23,.15,.33),(4.37,1.15,.12,.32),(4.84,1.4,.15,.38),(5.015,1.55,.17,.43)]:stripe(x,y,z+zz*k,w*ww,dd,hh*k,stone)
def window(x,y,z,w,h,kind):
    # recessed glazing, a timber lattice, and sculptured surrounds
    stripe(x,y,z+h/2,w+.40,.085,h+.34,deep)
    stripe(x,y-.092,z+h/2,w+.17,.084,h+.14,dark)
    stripe(x,y-.178,z+h/2,w,.022,h,glass)
    for i in range(5):
        for j in range(9):
            if rng.random()<.29:stripe(x+w*((i+.5)/5-.5),y-.201,z+(j+.5)*h/9,w/5-.028,.008,h/9-.025,pane)
    for i in range(6):
        stripe(x+w*(i/5-.5),y-.208,z+h*.5,.052 if i in [0,5] else .033,.061,h+.04,bronze)
    for i in range(10):stripe(x,y-.21,z+h*i/9,w,.053,.036 if i%3 else .055,bronze)
    for j in [-1,1]:
        a=x+j*(w/2+.142);stripe(a,y-.1,z+h*.5,.16,.195,h+.32,stone)
        stripe(a-j*.06,y-.302,z+h*.5,.043,.035,h+.27,gold)
        for k in [0,.96]:stripe(a,y-.17,z+k*h+.042,.25,.19,.22,lite)
    edge(x,y-.03,z-.091,w+.39,.58)
    stripe(x,y-.055,z+h+.105,w+.5,.284,.184,lite)
    zz=z+h+.19
    if kind==0:return
    if kind==1:
        for a,r,m in [(1.12,.105,stone),(1.009,.042,gold),(.90,.065,lite)]:arc(x,y-.236,zz,a,.94*a,r,m,0,pi)
        fan(x,y-.26,zz,.77,.78,stone)
        for j in [-1,1]:curl(x+.91*j,y-.31,zz,.22,.205,.06,lite,j)
    elif kind==2:
        frieze([(x-1.06,zz),(x+1.06,zz),(x,zz+.66)],y-.17,.19,deep)
        for j in [-1,1]:
            rod((x,y-.335,zz+.7),(x+j*1.23,y-.335,zz+.012),.112,lite)
            rod((x,y-.34,zz+.53),(x+j*.99,y-.34,zz-.03),.038,gold)
            curl(x+.86*j,y-.34,zz-.12,.19,.19,.046,lite,j)
        flower(x,y-.334,zz+.235,.282)
    else:
        p=[(x+1.03*cos(i*pi/24),y-.298,zz+.63*sin(i*pi/24)) for i in range(25)]
        line(p,.104,lite)
        fan(x,y-.25,zz-.022,.77,.528,lite)
        for j in [-1,1]:
            curl(x+.94*j,y-.32,zz-.14,.25,.31,.068,stone,j)
            flower(x+.89*j,y-.309,zz-.56,.118)
def balustrade(x,y,z,width):
    stripe(x,y,z+.068,width,.24,.136,stone);stripe(x,y,z+.77,width,.245,.125,stone)
    stripe(x,y,z+.862,width+.025,.28,.052,lite)
    n=round(width/.376)
    for i in range(n):
        a=x+width*((i+.5)/n-.5)
        lathe(a,y-.118,z+.115,[(0,.113),(.073,.112),(.106,.064),(.21,.105),(.27,.11),(.43,.048),(.487,.056),(.532,.092),(.598,.113)],stone,12)
    for a in [x-width/2,x,x+width/2]:
        stripe(a,y+.03,z+.424,.31,.32,.846,stone);stripe(a,y+.042,z+.872,.399,.399,.122,lite)
def main_door():
    x=0;y=-1.11;z=5.20
    stripe(0,y,z+1.85,2.87,.18,3.77,shadow)
    for side in [-1,1]:
        a=side*.588;stripe(a,y-.2,z+1.77,1.16,.1,3.55,bronze)
        for xx in [a-.51,a+.51]:stripe(xx,y-.29,z+1.76,.067,.077,3.5,gold)
        for h in [.58,1.76,2.94]:
            stripe(a,y-.285,z+h,.86,.073,1.016,dark)
            stripe(a,y-.361,z+h,.739,.029,.914,bronze)
            arc(a,y-.418,z+h,.31,.409,.031,gold)
            flower(a,y-.44,z+h,.246,gold)
        for l in range(11):orb(side*.119,y-.414,z+.15+l*.318,.043,.039,.043,gold,8,5)
        stripe(side*1.352,y-.1,z+1.87,.244,.31,3.74,stone)
        ax=side*1.89;ay=y-.444
        lathe(ax,ay,z,[(0,.515),(.28,.515),(.345,.41),(.41,.445),(.534,.372),(.59,.332),(4.02,.291),(4.12,.341),(4.23,.325),(4.46,.459),(4.54,.485)],lite,40)
        for ang in range(16):
            a=tau*ang/16;rod((ax+.327*cos(a),ay+.327*sin(a),z+.60),(ax+.288*cos(a),ay+.288*sin(a),z+4.02),.0155,stone,6)
        for h,r in [(.39,.456),(.57,.39),(4.04,.348),(4.17,.36),(4.48,.481)]:cyl(ax,ay,z+h,r,.045,gold)
        for j in [-1,1]:curl(ax+j*.292,ay-.382,z+4.36,.221,.213,.063,lite,j)
        flower(ax,ay-.425,z+4.32,.195)
        cube(ax,ay,z+4.657,1.01,.984,.238,stone)
        edge(ax,ay+.45,z+4.99,1.046,.84)
    edge(0,y-.02,z+3.73,2.727,.71)
    for j in [-1,1]:
        curl(j*.565,-1.72,9.576,.407,.375,.088,lite,j)
        line([(j*1.16,-1.63,9.17),(j*.82,-1.67,9.54),(j*.45,-1.67,9.89),(0,-1.67,10.23)],.087,stone)
    flower(0,-1.76,9.68,.318)
