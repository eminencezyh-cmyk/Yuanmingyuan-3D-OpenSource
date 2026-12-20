# Haiyantang, western elevation and water clock. Independent interpretive model.
# blender -b --factory-startup -t 8 -P haiyantang.py -- preview 0
import bpy, sys, os, math, random, json, time
from pathlib import Path
from math import sin,cos,atan2,pi,tau,sqrt,radians,exp
from mathutils import Vector as V
from collections import defaultdict
assert bpy.app.background
ROOT=Path(__file__).resolve().parent
W=ROOT/'work'; W.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['preview','0']
bpy.ops.wm.read_factory_settings(use_empty=True)
s=bpy.context.scene
s.name='长春园  ·  海晏堂西面'
s.unit_settings.system='METRIC'
rng=random.Random(1759); U=rng.uniform
def lerp(a,b,t):return a+(b-a)*t
def rgb(h):return tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 for i in (0,2,4))
mats=[]
def material(n,h,r=.56,metal=0,grain=0,emit=0):
    m=bpy.data.materials.new(n); m.diffuse_color=(*rgb(h),1)
    if not m.node_tree:m.use_nodes=True
    nd=m.node_tree.nodes;lk=m.node_tree.links
    p=nd.get('Principled BSDF');p.inputs['Base Color'].default_value=m.diffuse_color
    p.inputs['Roughness'].default_value=r;p.inputs['Metallic'].default_value=metal
    if emit:
        p.inputs['Emission Color'].default_value=m.diffuse_color;p.inputs['Emission Strength'].default_value=emit
    if grain:
        geom=nd.new('ShaderNodeNewGeometry');geom.location=(-1050,100)
        def noise(scale,det,x,y):
            a=nd.new('ShaderNodeTexNoise');a.location=(x,y);a.inputs['Scale'].default_value=scale;a.inputs['Detail'].default_value=det
            lk.new(geom.outputs['Position'],a.inputs['Vector']);return a.outputs[0]
        a=noise(.95 if grain!=3 else 3.5,5,-800,380)
        c=nd.new('ShaderNodeValToRGB');c.location=(-510,370)
        for e,t,k in zip(c.color_ramp.elements,[.24,.75],[.59 if grain!=3 else .28,1.15]):
            e.position=t;e.color=(*(min(1,v*k) for v in rgb(h)),1)
        lk.new(a,c.inputs[0]);lk.new(c.outputs[0],p.inputs['Base Color'])
        bump=nd.new('ShaderNodeBump');bump.location=(-330,-235)
        bump.inputs['Strength'].default_value=.25 if grain!=2 else .43;bump.inputs['Distance'].default_value=.014 if grain!=2 else .085
        lk.new(noise(32 if grain!=2 else 4,4,-800,-180),bump.inputs['Height']);lk.new(bump.outputs[0],p.inputs['Normal'])
    mats.append(m);return len(mats)-1
stone=material('汉白玉 · 暖白','E7DDC8',.52,0,1);lite=material('石刻高光','F4EAD5',.47,0,1)
deep=material('石刻阴面','B4A58F',.66,0,1);grey=material('石座 · 青灰','988F81',.69,0,1)
wall=material('灰泥 · 粉杏','E1C7AA',.68,0,1);inset=material('雕饰底板 · 青白','A9B6AC',.59,0,1)
teal=material('孔雀绿釉','11766C',.24,.2,1);jade=material('翠釉反光','29937C',.26,.23,1)
roof=material('琉璃底瓦','0B3849',.36,.18,1);tile=material('蓝釉筒瓦','195377',.28,.21,1)
tile2=material('蓝绿釉筒瓦','146279',.27,.16,1)
gold=material('鎏金嵌线','CB9444',.29,.69,1);bronze=material('合金铜 · 茶褐','76513D',.42,.68,1)
oxide=material('铜雕衣褶','594237',.44,.57,1);patina=material('铜绿','417062',.43,.55,1)
dark=material('门框铜棕','472E23',.31,.54,1);shadow=material('窗内','19222A',.5)
glass=material('窗玻璃','466275',.18,.48);pane=material('天光反射','708992',.2,.43)
eye=material('点睛','161615',.18,.28);rock=material('湖石','78766C',.83,0,3)
water=material('碧池 · 微澜','257985',.165,.36,2)
jet=material('水束 · 透亮','D9F0F2',.075,.09,0,.09)
foam=material('飞溅高光','E0F7FA',.21,.12,0,.31)
for k,t in [(water,.14),(jet,.73),(foam,.28)]:
    p=mats[k].node_tree.nodes.get('Principled BSDF');p.inputs['Transmission Weight'].default_value=t;p.inputs['IOR'].default_value=1.333;p.inputs['Coat Weight'].default_value=.33
paves=[material('庭院铺石 %02d'%i,x,.72,0,1) for i,x in enumerate(['B2A994','C1B8A4','C9BFAA','B9B29F','C0B29A'])]
bark=material('树皮','493F2B',.82,0,3)
leaves=[material('叶色 %02d'%i,x,.8,0,3) for i,x in enumerate(['263D27','3A5524','547732','738C39','81973E','B2AE4F'])]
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


# West front, organised in 2+2+3+2+2 bays.
def tiled_roof(x,y,w,d,z,h,hip):
    a=w/2;b=d/2;cut=min(b*.88,a-.87) if hip else 0
    def pos(u,v):
        t=max(abs(v)/b,(abs(u)-(a-cut))/cut if cut else 0)
        return (x+u,y+v,z+h*(1-t)**1.38+.19*(abs(u)/a)**6*t**2)
    for side in (-1,1):
        rows=[]
        for j in range(10):
            t=j/9
            rows.append([pos((a-cut*t)*(2*i/32-1),side*(1-t)*b) for i in range(33)])
        skin(rows,roof,False,False,True,side>0)
        for i in range(int(w/.148)+1):
            u=lerp(-a+.035,a-.035,i/int(w/.148));ratio=min(1,(a-abs(u))/cut) if hip else 1
            line([pos(u,side*b*(1-ratio*j/8)) for j in range(9)],.056,rng.choice([tile,tile,tile2]),7)
            u0,v0,z0=pos(u,side*b);orb(u0,v0,z0,.067,.061,.079,teal,8,4)
        if hip:
            rows=[[pos(side*(a-cut*j/9),b*(1-j/9)*(2*i/16-1)) for i in range(17)] for j in range(10)]
            skin(rows,roof,False,False,True,side<0)
            for i in range(int(d/.15)):
                v=lerp(-b+.04,b-.04,i/(int(d/.15)-1))
                line([pos(side*(a-cut*(1-abs(v)/b)*j/8),v) for j in range(9)],.057,tile,7)
            for sign in [-1,1]:
                line([V(pos(side*(a-cut*i/16),sign*b*(1-i/16)))+V((0,0,.09)) for i in range(17)],.131,teal,12)
                px,py,pz=pos(side*a,sign*b)
                curl(px-.26*side,py,pz+.244,.276,.234,.097,jade,side)
                orb(px-.272*side,py,pz+.174,.245,.121,.144,teal,14,7,-side*.22)
            urn(x+side*(a-cut),y,z+h+.067,.643,teal)
    rod((x-a+cut-.13,y,z+h+.063),(x+a-cut+.13,y,z+h+.063),.16,teal,12)
    rod((x-a+cut,y,z+h+.231),(x+a-cut,y,z+h+.231),.066,jade,10)
    if hip:
        for j in (-1,1):curl(x+j*.39,y,z+h+.325,.355,.264,.081,jade,j)
        fan(x,y-.06,z+h+.22,.51,.68,jade)
group('01    正楼  |  西立面')
for side in [-1,1]:
    for idx,x,w,y in [(1,9.1,6.1,.62),(2,16.54,8.82,-.27)]:
        x*=side; y0=y if idx==1 else -2.12
        cube(x,(y0+6)/2,2.486,w,6-y0,4.972,wall)
        cube(x,(y+6)/2,7.661,w,6-y,5.38,wall)
        edge(x,y0,4.971,w,.926);edge(x,y,10.35,w)
        for zz,hh,dep,ma in [(.24,.49,.326,grey),(.57,.156,.38,stone),(.773,.25,.21,deep),(4.31,.129,.24,inset),(5.41,.153,.15,stone),(9.72,.138,.16,deep)]:
            stripe(x,y0 if zz<5 else y,zz,w,dep,hh,ma)
        for a in [-1,1]:
            pos=x+a*(w/2-.335)
            for j in ([0,.49] if idx==2 else [0]):
                pillar(pos-a*j,y,5.18,4.965,.422)
                pillar(pos-a*j,y0,.62,3.99,.439)
        for off in [-1,1]:
            xx=x+off*(1.281 if idx==1 else 1.735)
            window(xx,y,5.896 if idx==1 else 5.27,1.53 if idx==1 else 1.80,2.759 if idx==1 else 3.403,1 if idx==1 else 2)
            window(xx,y0,.828,1.654,3.063,0)
            if idx==2:
                for t in [-1,1]:
                    stripe(xx+t*.935,y0-.051,2.385,.186,.285,3.676,stone)
                    curl(x+off*.343,y-.28,8.76,.371,.404,.09,lite,off)
                flower(xx,y-.358,8.982,.217)
        if idx==2:
            balustrade(x,-2.25,5.106,8.56)
            for k in [-1,1]:
                frame(x+k*4.28,-1.28,0,pi/2);balustrade(0,0,5.106,1.956);frame()
            for i in range(5):
                h=.807-i*.158
                cube(x,-2.424-i*.26,h/2,6.506,.525,h,stone)
                cube(x,-2.446-i*.26,h-.035,6.602,.541,.073,lite)

            frame(side*20.93,2.81,0,side*pi/2)
            for z0 in [.85,5.76]:
                for i in [-1,1]:window(i*1.46,0,z0,1.42,2.86,1 if z0>5 else 0)
            for i in [-1,1]:
                pillar(i*2.74,0,.64,4.1,.38);pillar(i*2.74,0,5.145,4.98,.38)
            edge(0,0,10.35,6.5);edge(0,0,4.97,6.5,.93);frame()
            flower(x,y-.42,8.16,.304,lite)
            for j in [-1,1]:
                line([(x+j*.57,y-.268,9.24),(x+j*.19,y-.285,8.6),(x+j*.37,y-.36,8.12),(x+j*.18,y-.359,7.77)],.079,stone)
        sideName='南' if side>0 else '北'
        flush(sideName+('翼 · 阳台与山花窗' if idx==2 else '次间 · 双券石窗'),.016,(x,y,0))
    tiled_roof(side*16.54,2.807,9.505,7.166,10.57,2.075,True)
    flush(sideName+'翼 · 四坡琉璃瓦',0,(side*16.54,2.81,10.57))
cube(0,2.491,5.18,12.19,7.21,10.36,wall)
edge(0,-1.108,10.35,12.25)
edge(0,-1.108,4.982,12.22)
for zz,hh,dep,ma in [(.24,.49,.326,grey),(.57,.156,.38,stone),(.773,.25,.21,deep),(4.31,.129,.24,inset)]:stripe(0,-1.114,zz,12.22,dep,hh,ma)
for side in [-1,1]:
    window(side*3.655,-1.11,5.91,1.635,2.926,3)
    window(side*3.655,-1.11,.83,1.68,2.92,0)
    for xx in [5.183,5.767]:
        pillar(side*xx,-1.115,5.1,5.03,.478)
        pillar(side*xx,-1.115,.47,4.197,.492)
    for i in range(11):
        stripe(side*(2.57+i*.291),-1.192,9.946,.146,.265,.169,lite)
main_door()
flush('明三间 · 西洋铜门与双圆柱',.014)
tiled_roof(0,2.959,24.52,5.87,10.56,1.491,False)
flush('中部 · 蓝釉两坡顶')
group('02    中央女儿墙  |  葫芦与卷草')
stripe(0,-.961,11.12,11.752,.42,1.135,stone)
stripe(0,-1.253,11.668,11.7,.209,.174,lite)
for side in [-1,1]:
    for xx in [2.07,5.52]:
        x=side*xx
        stripe(x,-1.14,11.153,.701,.464,1.158,stone)
        stripe(x,-1.606,11.13,.516,.072,.783,inset)
        flower(x,-1.702,11.12,.221)
        edge(x,-1.25,11.766,.697,.51)
        urn(x,-1.418,11.911,.818)
    a=side*3.785
    stripe(a,-1.405,11.101,2.62,.058,.83,inset)
    for j in [-1,1]:
        stripe(a+j*.887,-1.485,11.11,.393,.112,.69,lite)
        curl(a+j*.75,-1.612,11.765,.583,.322,.101,stone,j)
        arc(a+j*.74,-1.625,11.155,.26,.354,.039,gold)
    arc(a,-1.582,11.187,.547,.589,.113,lite)
    flower(a,-1.65,11.164,.339,stone)
    stripe(a,-1.256,11.868,.236,.331,.417,stone)
    flower(a,-1.556,12.075,.205,gold)
    for j in range(3):
        curl(side*(1.15+j*.271),-1.652,11.43+j*.099,.281,.263,.074,lite,side)
profile=[(0,9.63),(.345,9.98),(.31,10.245),(.85,10.712),(1.02,11.043),(.89,11.502),(.512,11.807),(.294,12.225),(0,12.288)]
for k,ma,rad in [(1.16,stone,.166),(1,lite,.105),(.885,gold,.035)]:
    p=[(u*k,11.054+(v-11.054)*k) for u,v in profile]
    if k>1:frieze(p+[(-u,v) for u,v in p[-2:0:-1]],-1.615,.448,inset)
    for side in [-1,1]:
        line([(side*u,-1.807-(1.16-k)*.373,v) for u,v in p],rad,ma,10)
fan(0,-1.972,10.491,.743,1.271,lite)
for side in [-1,1]:
    curl(side*.239,-2.025,10.366,.281,.213,.066,stone,side)
    line([(side*.55,-1.727,12.13),(side*1.086,-1.729,11.825),(side*1.526,-1.729,11.843),(side*1.821,-1.729,12.024)],.10,lite)
flower(0,-2.017,10.035,.236,gold)
urn(0,-1.58,12.443,.56,teal)
flush('山花 · 贝纹冠饰与宝瓶',.008)


# Two winding flights, stepped water vessels on the inner and outer edges.
group('03    抱厦石阶  |  叠水槽')
for i in range(10):
    cube(0,-4.545-i*.315,(5.20-i*.137)/2,8.9,.337,5.20-i*.137,stone)
cube(0,-2.573,2.597,9,3.765,5.194,stone)
cube(0,-8.425,1.916,9.25,2.45,3.832,stone)
edge(0,-9.632,3.778,9.26,.77)
flush('中轴 · 上层石阶与前平台',.025)
def stair(t,off,side):
    a=t*pi*.5
    return (side*(4.41+(6.25+off)*sin(a)),-17.39+(9.31+off)*cos(a))
def basin(x,y,z,ra,ang=0):
    lathe(x,y,z,[(h*ra,r*ra) for h,r in [(0,.76),(.208,.77),(.351,.52),(.51,.596),(.65,.94),(.777,1),(.864,1.02),(.92,.877),(.821,.779),(.68,.556)]],stone,20,1,.069)
    cyl(x,y,z+ra*.813,.784*ra,.024,water,20)
    for i in [-1,1]:
        orb(x+i*ra*cos(ang)*.904,y+i*ra*sin(ang)*.904,z+.681*ra,.108,.098,.108,lite,9,5)
def curve_wall(side,off,w,dh,depth,m):
    rows=[]
    for i in range(49):
        t=i/48;z=3.832*(1-t)+dh
        p,q=stair(t,off-w/2,side),stair(t,off+w/2,side)
        rows.append([(*p,z),(*q,z),(*q,z-depth if depth else -.12),(*p,z-depth if depth else -.12)])
    skin(rows,m,True,True,False,side<0)
for side in [-1,1]:
    n='南' if side>0 else '北'
    for i in range(25):
        t=i/25;u=(i+1)/25
        poly=[stair(t,-1.50,side),stair(t,1.50,side),stair(u,1.50,side),stair(u,-1.50,side)]
        h=3.832*(1-t)
        prism(poly,-.142,h,stone)
        prism([poly[0],poly[1],stair(u,1.5,side),stair(u,-1.5,side)],h-.061,h+.009,lite)
    for j in [-1,1]:
        off=j*1.619
        for w,d,h,m in [(.52,.52,0,stone),(.62,.534,.072,deep),(.68,.614,.109,lite),(.573,.126,.108,deep),(.606,.187,.046,lite)]:curve_wall(side,off,w,d,h,m)
        curve_wall(side,j*1.223,.307,.182,.16,water)
        for k in range(68):
            t=k/68;z=3.832*(1-t)
            line([(*stair(t+.005*sin(a*pi/4),j*(1.074+.285*a/8),side),z+.204-.019*sin(a*pi/4)) for a in range(9)],.021,lite,6)
        for i in range(12):
            t=(i+.5)/12
            x,y=stair(t,off,side)
            basin(x,y,3.832*(1-t)+.563,.401 if j==-1 else .464,-side*t*pi/2)
        for t in [0,1]:
            x,y=stair(t,off,side);z=3.832*(1-t)
            cube(x,y,z+.57,.703,.734,1.14,stone)
            cube(x,y,z+1.149,.876,.886,.121,lite)
            urn(x,y,z+1.233,.606)
    for i in range(6):
        y=-4.493-i*.588;z=5.21-i*.249
        cube(side*4.242,y,z+.236,.481,.594,.51,stone)
        basin(side*4.242,y,z+.49,.315)
    balustrade(side*4.737,-1.963,5.195,1.678)
    # Side fascia and the lower scrolls of the coping
    for j in [-1,1]:
        for dz,d in [(.238,.067),(.378,.048)]:
            line([(*stair(t/92,j*1.913,side),3.832*(1-t/92)+dz) for t in range(93)],d,lite,8)
        for i in range(12):
            t=(i+.5)/12
            x,y=stair(t,j*1.619,side)
            z=3.832*(1-t)+.579
            loop(x,y,z+.115,.296,.296,.028,lite)
        x,y=stair(1,j*1.619,side)
        edge(x,y-.322,1.21,.631,.515)
        stripe(x,y-.363,.574,.572,.051,.798,deep)
        stripe(x,y-.415,.574,.483,.046,.717,lite)
        arc(x,y-.47,.575,.179,.258,.031,stone)
        flower(x,y-.502,.588,.164,lite,6)
    flush(n+' · 弧形跑梯与水钵',.009,(side*7,-12,0))
    for i in range(12):
        t=(i+.5)/12
        for j in [-1,1]:
            a=stair(t,j*1.619,side);z=3.832*(1-t)+.911
            line([(a[0]+.025*sin(pi*u/7),a[1]-.03*u/7,z+.257*u/7) for u in range(8)],[.038-.0036*u for u in range(8)],jet,7)
            for k in range(5):orb(a[0]+U(-.071,.071),a[1]+U(-.076,.076),z+U(.096,.31),.017,.017,.028,foam,6,3)
            if i<11:
                line([(*stair(t+h/12,j*1.619,side),z-.319*h*h) for h in [.24,.4,.53,.675,.83]],.032,jet)
    flush(n+' · 叠水细流')
group('04    蕃花石蚌  |  双鱼水法')
# shaped central screen
profile=[(-2.30,3.57),(-2.30,4.511),(-1.874,4.576),(-1.634,4.872),(-1.549,5.293),(-1.15,5.294),(-.70,5.414),(0,5.736)]
prof=profile+[(-x,z) for x,z in profile[-2::-1]]
frieze([(-2.3,.13)]+prof+[(2.3,.13)],-9.727,.52,stone)
for x in [-2.21,2.21]:
    stripe(x,-9.984,2.162,.417,.187,4.226,lite)
    edge(x,-9.984,4.379,.462,.497)
for dz,r,m in [(0,.122,lite),(-.227,.056,deep),(-.325,.047,lite)]:
    line([(x,-9.994,z+dz) for x,z in prof],r,m)
for side in [-1,1]:
    curl(side*1.404,-10.068,4.658,.468,.526,.095,lite,side)
    curl(side*1.825,-10.082,4.206,.263,.333,.074,stone,-side)
    for i in range(5):
        a=i*.29
        orb(side*(.732+.522*sin(a)),-10.16,4.442-.37*cos(a),.087,.10,.227,lite,10,6,side*(a+.19))
    # Twin fish, raised gill covers, fins and overlapping scales
    for i in range(7):
        u=.282+.085*i
        for v in range(-2,3):
            z=5.628-.155*(u-.61)+v*.051
            for j in [0]:
                y=-10.032-.185*sqrt(max(.001,1-((u-.61)/.575)**2-(v*.051/.207)**2))
                arc(side*(u+.023*(v%2)),y-.004,z,.052,.039,.011,stone,.5*pi if side>0 else -.5*pi,1.5*pi if side>0 else .5*pi,8)
    for i in range(8):
        x=.455+i*.049
        line([(side*x,-10.086,5.75),(side*(x-.18),-10.036,5.866+.072*sin(pi*i/7))],[.06,.014],stone,8)
    for i in range(5):
        line([(side*.723,-10.21,5.562),(side*(.499+i*.038),-10.186,5.367-.038*cos(i*.61))],[.041,.018],lite,7)
    arc(side*.964,-10.198,5.541,.162,.155,.024,lite,pi*.62 if side>0 else -.38*pi,1.38*pi if side>0 else pi*.38,16)
    orb(side*1.009,-10.289,5.585,.022,.012,.027,grey,10,6)
    arc(side*1.009,-10.269,5.585,.058,.048,.013,lite)
    for j in range(7):
        u=j/6
        line([(side*.275,-10.126,5.66),(side*.148,-10.114,5.821),(side*(.064+.397*u),-10.109,5.908+.186*u**2)],[.031,.061,.016],lite,9)
    # Two outward heads
    orb(side*.61,-10.038,5.628,.562,.179,.186,lite,20,9,-side*.166)
    orb(side*.982,-10.074,5.526,.223,.218,.164,stone,14,7)
    orb(side*1.009,-10.266,5.585,.044,.024,.045,deep,10,6)
    arc(side*1.171,-10.066,5.472,.087,.065,.033,deep)
    for u in [-1,1]:
        line([(side*.23,-10.037,5.664),(side*.11,-10.049,5.845),(side*u*.312,-10.057,6.025)],[.052,.131,.017],stone)
fan(0,-10.032,4.715,.712,.823,lite)
flower(0,-10.153,4.115,.475,stone,10)
arc(0,-10.257,4.115,.188,.188,.066,deep)
orb(0,-10.26,4.112,.13,.087,.139,shadow)
lathe(0,-10.327,3.108,[(0,.221),(.19,.282),(.341,.54),(.381,.645),(.433,.698),(.5,.668),(.44,.594)],lite,40,.81,.042)
cyl(0,-10.398,3.546,.532,.024,water)
flush('卷草花板 · 翻尾石鱼与滴水口',.013)
# Sinuous fluted concave giant clam, doubled shell lip and fan relief.
def clam(a,t):
    k=.138+.892*t**.69
    r=1+.036*cos(a*24)*(.5+t*.5)
    return (1.758*r*k*sin(a),-10.853+.902*r*k*cos(a),1.879+t**2*(1.086+.509*cos(a))+.07*cos(a*24)*t**5)
rings=[[clam(tau*i/192,j/19) for i in range(192)] for j in range(20)]
skin(rings,stone,True,False,True,True)
for row in [rings[-1]]:
    line(row+row[:1],.067,lite,8)
rings2=[[(x*1.032,y+(y+10.85)*.062,z-.105) for x,y,z in row] for row in rings]
skin(rings2,stone,True,False,True,False)
for i in range(24):
    a=tau*i/24
    line([clam(a,t/20) for t in range(2,21)],.033,lite,7)
    for j in range(4):
        x,y,z=clam(a,.7+j*.077)
        orb(x,y-.022,z,.049,.045,.053,lite,8,4)
lathe(0,-10.805,1.456,[(0,1.41),(.066,1.49),(.112,1.491),(.158,1.36),(.217,1.35),(.256,1.398),(.298,1.404),(.414,1.324),(.473,1.255),(.512,1.019)],stone,48,.691)
for i in range(-6,7):
    a=i*.233
    line([(0,-11.843,2.392),(.44*sin(a),-11.86,2.427-.36*cos(a)),(.618*sin(a),-11.82,2.469-.537*cos(a))],[.061,.137,.083],lite)
    orb(.53*sin(a),-11.988,2.47-.42*cos(a),.048,.043,.048,stone,8,5)
arc(0,-11.968,2.484,.418,.292,.044,lite,pi,tau)
for j in range(3):
    for i in range(25):
        a=(i-12)*.109
        ln=.61-j*.155; yy=-12.014-j*.062
        line([(.07*sin(a),yy,2.493-.054*cos(a)),(ln*.697*sin(a),yy-.038,2.493-ln*.61*cos(a)),(ln*sin(a),yy,2.493-ln*.881*cos(a))],[.018,.034,.043],lite if j!=1 else stone,8)
    arc(0,yy-.039,2.496,ln,ln*.881,.022,stone,pi+.216,tau-.216,42)
for i in range(24):
    a=tau*(i+.5)/24
    line([(1.065*x,y+(y+10.85)*.071,z-.099) for x,y,z in [clam(a,t/20) for t in range(3,21)]],.039,stone)
# irregular tufa boulders
for j in range(127):
    a=U(0,pi);t=U(.09,1)
    x=2.112*t*cos(a);y=-10.625-1.987*t*sin(a)
    z=1.701-.91*t**1.627;rr=U(.208,.471)
    rock_start=len(pts)
    orb(x,y,z-rr*.8,rr,rr*.837,rr*1.22,rock,11,7,U(-.56,.56))
    for k in range(rock_start,len(pts)):
        px,py,pz=pts[k]
        v=U(.832,1.189)
        pts[k]=(x+(px-x)*v,y+(py-y)*v,z-rr*.8+(pz-z+rr*.8)*v)
flush('石蚌 · 24 道放射壳瓣与湖石',0,(0,-10.85,1.8))


# Clock pool. Thick coping around a three-lobed front. Splayed plinths at the back.
group('05    水池  |  曲边池岸与集水花盆')
right=[(0,-22.16)]
for a in [i*pi/56 for i in range(1,29)]:right.append((4.1*sin(a),-19.965-2.195*cos(a)))
right.extend([(4.58,-19.965),(5.53,-19.884),(6.38,-19.671),(7.154,-19.24),(7.872,-18.694),(8.271,-18.182),(8.49,-17.633),(8.52,-16.924),(8.52,-15.43),(2.045,-9.947)])
outline=right+[(-x,y) for x,y in right[::-1]];outline=outline[:-1]
prism(outline,.012,.274,water)
flush('池水 · 铜镜波',0)
rim=right[:-1];rim=[(-x,y) for x,y in rim[:0:-1]]+rim
for j in range(len(rim)-1):
    a=V((*rim[j],0));b=V((*rim[j+1],0));p=(a+b)/2;ang=atan2(b.y-a.y,b.x-a.x);w=(a-b).length
    for z,d,h,m in [(.2,.47,.389,grey),(.386,.53,.084,deep),(.464,.562,.1,stone),(.535,.479,.067,lite)]:
        cube(p.x,p.y,z,w+.058,d,h,m,ang)
    if j%4==0:
        frame(p.x,p.y,.536,ang)
        for side in [-1,1]:curl(side*.369,0,.077,.312,.222,.069,stone,-side)
        fan(0,-.08,.016,.267,.306,lite)
        frame()
flush('曲线抱沿 · 卷草番花',.012)
lathe(0,-19.377,.21,[(0,.708),(.11,.804),(.203,.85),(.246,.709),(.31,.685),(.356,.586),(.43,.49),(.661,.419),(.694,.532),(.729,.524),(.889,.45),(.96,.614),(1.044,.73),(1.127,.818),(1.182,.764),(1.172,.672),(1.046,.51)],stone,64,1,.035)
for z,r,m in [(.504,.695,lite),(.94,.526,deep),(1.286,.814,lite),(1.36,.792,deep)]:loop(0,-19.377,z,r,r,.042,m)
cyl(0,-19.377,1.345,.683,.045,water)
for i in range(18):
    frame(.479*sin(tau*i/18),-19.377-.479*cos(tau*i/18),0,tau*i/18)
    orb(0,0,.776,.077,.062,.188,lite)
    orb(0,-.262,1.249,.069,.067,.069,lite,9,5)
frame();flush('花盆式集水盂')
def zodiac_block(side):
    start=V((2.05*side,-10.473,0));end=V((8.647*side,-15.754,0));p=(start+end)/2
    angle=-side*atan2(5.281,6.597);length=(end-start).length
    frame(p.x,p.y,0,angle)
    for z,h,d,j,m in [(.208,.412,1.351,.136,grey),(.43,.11,1.425,.196,stone),(.54,.136,1.241,.082,deep),(.859,.664,1.164,0,stone),(1.211,.077,1.267,.127,deep),(1.298,.122,1.406,.168,lite),(1.381,.05,1.338,.13,stone)]:
        cube(0,0,z,length+j,d,h,m)
    for i in range(6):
        xx=side*((i+.5)/6-.5)*length
        stripe(xx,-.576,.86,1.126,.061,.55,deep)
        stripe(xx,-.643,.86,1.024,.043,.49,stone)
        for k in [-1,1]:
            for j in [-1,1]:curl(xx+k*.37,-.718,.866+j*.116,.148,.088,.028,lite,k)
        arc(xx,-.706,.857,.316,.191,.036,lite)
        flower(xx,-.744,.855,.188,lite)
        for j in [-1,1]:
            stripe(xx+j*.606,-.57,.88,.068,.087,.627,lite)
        cube(xx,0,1.443,1.021,.909,.079,deep)
        cube(xx,0,1.493,.972,.867,.065,stone)
    frame()
    flush(('南' if side>0 else '北')+' · 六联须弥座',.013,p)
    return [start.lerp(end,(i+.5)/6) for i in range(6)]
zodiac={1:zodiac_block(1),-1:zodiac_block(-1)}
def person(name,idx):
    # human figure kneeling in a cross-collared robe, animal features in local -Y
    lathe(0,0,0,[(0,.375),(.042,.401),(.105,.388),(.206,.331),(.32,.266),(.48,.264),(.618,.324),(.68,.286),(.751,.158),(.81,.121)],oxide,40,.778,.048)
    for j in [-1,1]:
        orb(.233*j,-.165,.135,.196,.235,.153,bronze,16,8,j*.18)
        orb(.245*j,-.053,.527,.134,.169,.231,bronze,16,9,-j*.295)
        hand=(j*(.094 if idx%3 else .159),-.337,.383+(.078 if idx%4==2 and j>0 else 0))
        v=V((.302*j,-.12,.421));w=V(hand)
        line([v,v.lerp(w,.33)+V((0,-.04,-.063)),v.lerp(w,.71),w],[.146,.161,.119,.089],bronze,16)
        line([v.lerp(w,.73),v.lerp(w,.805)],[.126,.116],gold,16)
        orb(*hand,.087,.081,.078,bronze,12,7)
        for a in range(3):orb(hand[0]+(a-1)*.031,hand[1]-.054,hand[2]-.01,.021,.028,.039,oxide,8,5)
        line([(j*.132,-.07,.724),(j*.177,-.184,.678),(-j*.062,-.243,.474),(-j*.151,-.18,.359)],.023,gold if idx%2 else patina)
        for l in range(3):
            line([(j*(.073+l*.051),-.206,.332),(j*(.127+l*.078),-.344,.23),(j*(.176+l*.076),-.381,.094)],.012,oxide,6)
        for i in range(3):
            a=i*.032
            line([(j*(.245-a),-.104,.704-a*.58),(j*(.303-a),-.182,.654-a*.88),(j*(.334-a),-.205,.551-a*.64),(j*(.326-.67*a),-.205,.499)],[.001,.009,.011,.002],oxide,6)
        for a in [.0,.04,.08]:
            line([(j*(.141+a),-.249,.307),(j*(.182+a),-.355,.223),(j*(.21+a),-.405,.132),(j*(.249+a),-.379,.078)],[.003,.012,.014,.002],oxide,6)
    loop(0,-.031,.329,.281,.198,.025,gold)
    for j in [-1,1]:
        line([(j*.096,-.155,.752),(j*.178,-.175,.68),(-j*.03,-.251,.501),(-j*.193,-.198,.346)],[.045,.041,.033,.021],oxide,10)
        for i in range(4):
            z=.321-i*.048
            line([(j*.061,-.244,z),(j*.122,-.293,z-.051),(j*.214,-.347,z-.154),(j*.306,-.319,z-.202)],[.004,.013,.014,.003],bronze,7)
    loop(0,0,.748,.173,.177,.019,oxide)
    orb(0,-.248,.328,.064,.032,.056,bronze,12,7)
    orb(0,-.276,.329,.032,.018,.031,gold,10,6)
    lathe(0,-.004,.695,[(0,.181),(.044,.198),(.088,.187),(.175,.17)],bronze,24)
    # Individually modelled silhouettes
    horse=name=='马';dragon=name=='龙';snake=name=='蛇';bird=name=='鸡'
    k=.91 if name in '鼠兔蛇' else 1.12 if name in '牛虎龙马' else 1
    z=.936
    orb(0,-.039,z,.233*k,.217*k,.235*k,bronze,24,13)
    if name in '鼠兔狗猪牛羊马龙虎猴':
        for j in [-1,1]:
            if name in '鼠猴':
                orb(j*.218,-.051,z+(.124 if name=='鼠' else .016),.109,.061,.117,bronze,18,10,j*.275)
                orb(j*.223,-.097,z+(.124 if name=='鼠' else .016),.074,.023,.079,oxide,14,8)
            elif name=='兔':
                orb(j*.112,-.042,z+.316,.079,.075,.253,bronze,16,9,j*.206)
                orb(j*.117,-.105,z+.332,.044,.019,.182,oxide,13,8,j*.21)
            elif name in '牛羊猪':
                orb(j*.239,-.058,z+.073,.076,.058,.144,bronze,14,7,j*1.213)
                orb(j*.271,-.111,z+.079,.035,.025,.093,oxide,10,6,j*1.26)
            elif name=='狗':
                orb(j*.192,-.024,z+.029,.084,.124,.179,oxide,14,7,-j*.37)
            elif name=='虎':
                orb(j*.174,-.014,z+.17,.095,.071,.089,bronze,14,7)
                orb(j*.176,-.082,z+.174,.066,.023,.051,oxide,12,6)
            else:
                line([(j*.124,-.047,z+.121),(j*.144,-.022,z+.236),(j*.194,.026,z+.36)],[.087,.072,.006],bronze,12)
    if name in '牛龙羊':
        for j in [-1,1]:
            if name=='牛':
                line([(j*.166,0,1.071),(j*.293,.024,1.126),(j*.393,.059,1.237),(j*.381,.135,1.344)],[.081,.076,.043,.005],bronze,12)
            elif name=='龙':
                line([(j*.114,.028,1.073),(j*.176,.082,1.201),(j*.256,.149,1.328),(j*.315,.181,1.447)],[.057,.051,.034,.007],bronze,12)
                line([(j*.21,.101,1.269),(j*.293,.027,1.312),(j*.359,.012,1.393)],[.038,.027,.006],bronze,10)
                curl(j*.304,-.228,.923,.144,.115,.014,gold,j)
                for i in range(4):orb(j*(.218+i*.015),.019,1.093-.083*i,.057,.121,.127,oxide,10,5,j*.596)
            else:
                path=[(j*(.11+.182*sin(i/16*pi)),.022+.167*sin(tau*i/16),1.002+.224*cos(tau*i/16)) for i in range(17)]
                line(path,[.072-.0034*i for i in range(17)],bronze,10)
                line([(0,-.201,.843),(0,-.25,.768),(0,-.217,.668)],[.089,.061,.008],bronze,10)
    if horse or dragon:
        for j in range(7):orb(0,.053+j*.029,1.175-j*.045,.073,.121,.092,oxide,12,6)
    if bird:
        for i in range(5):orb(0,-.108+i*.065,1.141+.045*sin(i*pi/4),.057,.055,.111,bronze,12,8)
        for j in [-1,1]:
            orb(j*.067,-.213,.814,.038,.044,.106,bronze)
        line([(0,-.152,.935),(0,-.282,.933),(0,-.381,.891)],[.114,.081,.015],gold,14)
    if snake:
        orb(0,-.112,.944,.252,.192,.134,bronze,18,9)
        for i in range(4):arc(0,-.091,.837+i*.047,.204,.081,.017,oxide,pi,2*pi,14)
    if name in '牛马猪狗龙虎鼠猴兔羊':
        width={'牛':.182,'马':.152,'猪':.141,'虎':.159,'龙':.154,'兔':.082,'鼠':.074}.get(name,.132)
        length=.258 if horse or name in '龙鼠' else .177 if name in '牛狗羊猪' else .125
        orb(0,-.188,.904,width,length,.117 if not horse else .154,bronze,20,10)
        front=-.166-length
        orb(0,front,.911,width*.857,.065,.072 if name!='猪' else .096,bronze if name in '猪马牛龙' else oxide,16,8)
        for j in [-1,1]:
            orb(j*width*.348,front-.057,.927,.021,.013,.018,eye,8,5)
            if name in '虎龙':
                orb(j*.084,-.274,.873,.077,.055,.063,bronze)
            if name=='猴':orb(j*.105,-.186,.991,.106,.063,.112,bronze)
        if name=='虎':
            for i in range(3):line([(-.117+i*.018,-.214,1.053+i*.039),(0,-.246+i*.017,1.03+i*.038),(.117-i*.018,-.213,1.053+i*.039)],.012,oxide)
    else:front=-.314
    if name in '马龙':front=-.404
    for j in [-1,1]:
        x=j*.121*k;y=-.219*k if not snake else -.274;zz=1.006 if not snake else .971
        orb(x,y,zz,.052,.031,.041,oxide,14,7)
        orb(x,y-.022,zz,.024,.022,.025,eye,10,6)
        orb(x-.006,y-.041,zz+.009,.007,.005,.006,gold,7,4)
        line([(x-j*.068,y-.019,zz+.026),(x,y-.017,zz+.067),(x+j*.067,y+.022,zz+.053)],[.016,.027,.008],bronze)
    if snake:
        for i in range(5):
            arc(0,-.257,1.018+.021*i,.108-.009*i,.026,.009,oxide,0,pi,10)
        for j in [-1,1]:orb(.052*j,-.303,.935,.014,.009,.011,eye,11,6)
    if name in '虎龙猴狗':
        for j in [-1,1]:
            for i in range(7):
                a=i*.153
                line([(j*.163,-.183,1.006-.125*a),(j*(.209+.026*cos(a)),-.139,1.023-a*.179),(j*(.271-.062*a),-.088,1.073-.281*a)],[.024,.043,.004],bronze if i%2 else oxide,7)
    if name in '牛马':
        for i in range(15):
            a=(i-7)*.021
            line([(a,-.021,1.194),(a*.801,-.139,1.163),(a*.776,-.231,1.089+abs(a)*.357)],[.018,.023,.004],oxide,7)
        for j in [-1,1]:
            line([(j*.105,-.155,1.066),(j*.076,-.293,1.03),(j*.082,front,.966)],[.053,.046,.008],bronze,7)
    if name=='猪':
        for j in [-1,1]:
            orb(.057*j,front-.062,.925,.024,.015,.031,eye,12,7)
            line([(j*.123,-.246,.864),(j*.153,-.314,.889),(j*.161,-.335,.924)],[.022,.018,.002],bronze)
    if name=='虎':
        for j in [-1,1]:
            for i in range(3):
                line([(j*.153,-.194,1.02-i*.05),(j*.218,-.176,1.053-i*.067),(j*.243,-.068,1.074-i*.093)],[.002,.022,.004],dark)
        line([(0,-.278,1.032),(0,-.235,1.116),(0,-.169,1.153)],.013,dark,7)
    if name=='猴':
        for j in [-1,1]:
            arc(j*.087,-.235,.99,.089,.089,.016,bronze,-.27,pi+.23,16)
    if name in '龙鼠兔虎':
        for j in [-1,1]:
            for i in range(3):
                line([(j*.047,front-.031,.892),(j*.132,front-.063,.878-i*.013),(j*(.214+.015*i),front-.07,.916-i*.052)],[.004,.005,.002],oxide,5)
    if name in '龙马鼠牛':front-=.024
    orb(0,front-.022,.851,.081,.038,.043,eye,14,7)
    arc(0,front-.048,.853,.066,.039,.011,bronze)
    return (0,front-.056,.852)
group('06    水力钟  |  十二生肖坐像')
origins=[]
for side,names in [(1,'鼠虎龙马猴狗'),(-1,'牛兔蛇羊鸡猪')]:
    for i,(c,name) in enumerate(zip(zodiac[side],names)):
        angle=atan2(-c.x,19.377+c.y)
        frame(c.x,c.y,1.524,angle)
        idx='鼠牛虎兔龙蛇马羊猴鸡狗猪'.index(name)
        pos=world(person(name,idx));origins.append((pos,name,idx))
        obj=flush('%02d  '%(idx+1)+'子丑寅卯辰巳午未申酉戌亥'[idx]+name+'  ·  兽首人身',0,(c.x,c.y,1.524))
        obj['推拟']='铜色袍服、五官与坐姿为示意造型';obj['生肖']=name
        frame()
group('07    正午齐喷  |  可单独隐藏')
def stream(a,b,h,r,m,detail=True):
    a=V(a);b=V(b)
    def at(t):return a.lerp(b,t)+V((0,0,h*4*t*(1-t)))
    line([at(i/40) for i in range(41)],[r*(1+.136*sin(i*1.63)-.22*i/40) for i in range(41)],m,8)
    if detail:
        for k in range(2):
            line([at(i/32)+V(((k-.5)*r*1.49,.0,r*.46*sin(i*.97))) for i in range(33)],r*.195,foam,5)
        for j in range(74):
            t=U(.19,1);q=at(t);dr=r*(.389+2.671*t);rr=U(.004,.014)
            orb(q.x+U(-dr,dr),q.y+U(-dr,dr),q.z+U(-dr*1.249,dr),rr,rr,rr*1.367,foam,5,3)
for a,name,idx in origins:
    side=1 if a[0]>0 else -1
    stream(a,(side*(.097+.075*(idx//2)),-19.382+(idx//2-2.5)*.104,1.384),.65+.058*(idx//2),.022,jet)
    flush('%02d · '%(idx+1)+name+'首水柱',0,a)
for i in range(46):
    a=U(0,tau);r=U(.304,1.146)
    stream((.346*cos(a),-19.377+.346*sin(a),1.392),(cos(a)*r,-19.377+sin(a)*r,1.386 if r<.7 else .26),U(.101,.414),U(.007,.018),foam,False)
    for t in range(4):
        orb(.54*cos(a)+U(-.18,.18),-19.377+.53*sin(a)+U(-.18,.18),1.372+U(.046,.434),.018,.018,.03,foam,5,3)
for j in range(6):
    loop(0,-19.377,.28,.811+j*.178,.815+j*.132,.009 if j<3 else .006,jet)
stream((0,-10.34,4.112),(0,-10.8,3.582),.094,.059,jet)
for i in range(19):
    a=i*tau/19
    if cos(a)>.41:continue
    stream((.623*sin(a),-10.371+.448*cos(a),3.565),(.647*sin(a),-10.78+.697*cos(a),2.141),.172,.024,jet,False)
for i in range(35):
    a=pi+U(-.499,.499)
    p=clam(a,1.)
    stream(p,(p[0]*1.281,-13.147+U(-.39,.41),.293),.337,U(.009,.024),jet,False)
flush('石蚌跌水及水花')


# Court paving aligned to the central walk, a pair of stone jardinieres and fringes of the garden.
group('08    庭院  |  甬道与石鼎')
cube(0,0,-.192,180,170,.32,grey)
for i in range(62):
    y=-37+.683*i
    for j in range(-18,19):
        x=1.32*(j+.5*(i%2))
        if abs(x)<2.3 and y< -21.9:continue
        cube(x,y,-.056,1.303,.666,.104,rng.choice(paves))
for j in [-1,1]:
    cube(j*2.025,-28.32,-.045,.303,16.23,.137,grey)
    cube(j*1.845,-28.32,-.028,.076,16.23,.128,stone)
    for i in range(12):
        cube(j*2.542,-21.109-1.371*i,-.08,.781,1.353,.208,paves[0])
for i in range(14):cube(0,-21.637-1.05*i,-.04,3.606,1.034,.117,paves[2])
flush('庭院石铺地 · 中轴御路',.009)
for side in [-1,1]:
    for i in range(9):
        x=side*(8.38+i*.731)
        cube(x,-19.517,-.013,.701,1.006,.078,paves[i%4],side*.29)
    # Low enclosure frames the west front
    x=side*25.01
    cube(x,-2,1.422,.664,44,2.95,wall)
    for i in range(12):
        cube(x,-23+i*3.808,1.551,.942,.751,3.102,stone)
        cube(x,-23+i*3.808,3.201,1.074,.878,.227,deep)
    for z,w,h,m in [(.311,.847,.574,grey),(2.787,.88,.244,stone),(2.967,1.042,.148,teal),(3.121,.636,.191,roof),(3.25,.21,.118,teal)]:
        cube(x,-2,z,w,44,h,m)
    cube(side*23,7,1.47,5,.56,3,wall)
    flush('园墙 · '+str(side),.023)
    for x,y,k in [(side*10.287,-20.252,1.0),(side*21.621,-5,.683)]:
        frame(x,y)
        for z,w,h,d,m in [(.088,1.898,.176,1.898,grey),(.235,1.734,.129,1.734,stone),(.393,1.6,.214,1.6,deep),(.856,1.355,.834,1.355,stone),(1.309,1.51,.132,1.51,deep),(1.438,1.745,.169,1.745,lite)]:cube(0,0,z,w,d,h,m)
        for a in range(4):
            frame(x,y,0,a*pi/2)
            stripe(0,-.676,.864,1.161,.05,.657,deep);stripe(0,-.731,.858,1.052,.032,.578,stone)
            arc(0,-.779,.881,.367,.243,.036,lite)
            flower(0,-.805,.877,.237,lite)
            for j in [-1,1]:curl(j*.401,-.785,.934,.123,.143,.029,lite,j)
        frame(x,y)
        lathe(0,0,1.52,[(0,.55),(.1,.608),(.184,.422),(.274,.347),(.331,.433),(.412,.51),(.581,.634),(.76,.665),(.872,.527),(.934,.48),(.979,.607),(1.02,.618),(1.094,.566),(1.214,.341),(1.256,.231),(1.364,.131)],stone,40,1,.058)
        for z,r in [(1.651,.514),(2.237,.653),(2.522,.618),(2.762,.251)]:loop(0,0,z,r,r,.045,lite)
        urn(0,0,2.875,.61)
        for j in [-1,1]:
            curl(j*.627,0,2.341,.317,.291,.096,lite,j)
            line([(j*.71,0,2.447),(j*.946,0,2.203),(j*.854,0,1.979),(j*.398,0,1.847)],.073,stone)
        for a in range(12):
            frame(x,y,0,tau*a/12)
            orb(0,-.589,2.056,.11,.072,.186,lite,11,6)
        frame()
        o=flush('西洋式石鼎 · '+str(side),.012,(x,y,0));o.scale=(k,k,k)
    # Bellied wall tying monument sides to the inner stair base, water ledge beyond the seat.
    aa=V((side*2.05,-10.473));bb=V((side*8.647,-15.754))
    rim1=[stair(.076+.744*i/20,-1.83,side) for i in range(21)]
    prism([tuple(aa),tuple(bb)]+rim1[::-1],.004,1.103,deep)
    prism([tuple(aa),tuple(bb)]+rim1[::-1],1.103,1.177,stone)
    flush('内岸侧石 · '+str(side),.012)
    # Channels at the sides of the top terrace
    for i in [side]:
        for j in range(2):
            cube(i*4.257,-2.12-j*1.096,5.32,.409,1.055,.239,stone)
            basin(i*4.257,-2.12-j*1.096,5.42,.4)
    flush('石阶上端托钵')
# Fine friezes, paterae and acanthus below the window heads
group('09    雕饰  |  铜扉与檐下')
for side in [-1,1]:
    for xx,yy,w in [(3.73,-1.13,2.69),(9.06,.62,5.387),(16.512,-.271,6.319)]:
        x=side*xx
        for j in range(int(w/.239)):
            a=x-w/2+.115+j*.239
            cube(a,yy-.14,9.924,.109,.261,.181,lite)
            orb(a,yy-.205,9.776,.041,.043,.041,gold,7,4)
        for j in [-1,1]:
            u=side*xx+j*.376*w
            if xx!=3.73:
                line([(u,yy-.26,9.727),(u,yy-.373,9.587),(u,yy-.298,9.443)],.051,lite)
            if xx>12:
                curl(side*xx+j*.421,yy-.242,9.267,.403,.264,.087,lite,j)
    for x in (5.18,5.766,12.448,12.929,20.122,20.61):
        for j in range(4):
            flower(side*x,-1.44 if x<6 else -.607,5.963+j*.984,.134,stone,6)
    for i in range(3):
        z=5.78+1.18*i
        for j in [-1,1]:
            curl(side*.588+j*.247,-1.548,z+.31,.156,.123,.024,gold,j)
            curl(side*.588+j*.247,-1.548,z-.31,.156,.123,.024,gold,-j)
    for x in [1.873,3.659,5.519]:
        for j in [-1,1]:
            rod((side*x,-1.6,11.651),(side*x+j*.361,-1.585,11.841),.047,stone)
    for j in [-1,1]:
        a=side*3.789+j*.899
        flower(a,-1.66,11.177,.171,stone)
    rod((side*2.357,-1.56,11.803),(side*5.178,-1.56,11.803),.066,lite)
flush('女儿墙花饰 · 檐下齿饰与铜门角花')

# Linked broadleaf trees. Branch network and individual leaf blades, no image planes.
group('10    庭荫  |  枝叶与花丛')
frame()
def leaf_bunch(p,r,base,density=70):
    for i in range(density):
        phi=U(0,tau);th=U(-1,1);di=U(.03,1)**.38
        c=p+r*di*V((cos(phi)*sqrt(1-th**2),sin(phi)*sqrt(1-th**2),th*.84))
        tint=max(0,min(5,base+int(th*1.31)+rng.choice((-1,0,0,0,1))))
        a=U(0,tau);l=U(.081,.168);w=U(.043,.096)
        u=V((l*cos(a),l*sin(a),U(-.123,.136)))
        v=V((-w*sin(a),w*cos(a),U(-.056,.057)))
        add([c-u,c+v,c+u,c-v*.81],[(0,1,2,3)],leaves[tint])
def tree_make(variant):
    trunk=[V((0,0,-.07))]
    for i in range(1,9):
        trunk.append(trunk[-1]+V((U(-.273,.19),U(-.156,.249),U(.71,.931))))
    line(trunk,[.275,.219,.184,.172,.158,.127,.102,.076,.03],bark,11)
    for i in range(8):
        a=tau*i/8
        line([(0,0,.54),(.217*cos(a),.217*sin(a),.086),(.577*cos(a),.577*sin(a),-.015)],[.137,.128,.04],bark,7)
    for i in range(18):
        a=i*2.399+U(-.54,.54)
        level=2+int(i/2.825);b=trunk[level]
        r=U(1.06,2.001)*(1.28 if level<6 else .83)
        q=b+V((r*cos(a),r*sin(a),U(.91,2.319)))
        knot=b.lerp(q,.458)+V((U(-.238,.211),U(-.184,.192),U(-.27,.31)))
        line([b,knot,q],[.103,.067,.028],bark,8)
        for j in range(5):
            t=a+U(-2.003,2.003)
            c=q.lerp(knot,U(.0,.697))
            d=c+V((cos(t)*U(.556,1.236),sin(t)*U(.551,1.213),U(.357,1.392)))
            line([c,c.lerp(d,.571)+V((.114,-.062,-.11)),d],[.042,.024,.011],bark,7)
            k=rng.choice([1,2,2,3])+(1 if i>=10 else 0)+variant
            for h in range(4):
                t+=1.54
                g=d+V((cos(t)*U(.169,.735),sin(t)*U(.167,.721),U(-.385,.808)))
                line([d,g],[.016,.004],bark,5)
                leaf_bunch(g,U(.398,.741),k,99)
    return flush('槐荫 · 母株 %d'%variant)
trees=[tree_make(0),tree_make(1)]
for i in range(48):
    a=U(0,tau);r=U(.163,1.387)
    p=V((r*cos(a),r*sin(a),U(.277,.791)+.405*(1.397-r)))
    line([(0,0,0),p],[.021,.009],bark,5)
    leaf_bunch(p,.503,rng.choice((0,1,1,2,3,3)),86)
bush=flush('花木 · 母株')
def instance(src,x,y,k,name='庭荫',z=0):
    o=src.copy();col.objects.link(o);o.name=name
    o.location=(x,y,z);o.scale=(k,k,k*U(.892,1.137));o.rotation_euler[2]=U(0,tau)
for side in [-1,1]:
    for i,(x,y,k) in enumerate([(20.578,-6.125,1.157),(23.518,.57,1.391),(22.13,-10.414,.91),(22.401,9.447,1.24),(23.308,-16.302,.91),(22.67,-21.551,.851),(17.383,9.351,1.151),(14.776,-5.427,.678),(9.262,-4.568,.57),(13.038,-7.328,.514)]):
        instance(trees[(i+int(side<0))%2],x*side,y+U(-.489,.531),k*U(.92,1.1))
    for i in range(26):
        instance(bush,side*U(21.137,23.795),U(-20.78,4.536),U(.581,1.487),'园墙边 · 绿篱')
    for i in range(22):
        instance(bush,side*U(9.372,19.61),U(-7.543,-3.364),U(.436,1.071),'阶畔 · 灌丛')
    # Shallow garden beds with rusticated curbs
    for x,y,w,d in [(14.534,-5.431,12.29,4.861),(22.917,-8.282,3.116,26.39)]:
        cube(side*x,y,.127,w,d,.242,deep)
        cube(side*x,y,.235,w-.252,d-.23,.174,bark)
        for j in [-1,1]:
            cube(side*x,y+j*d*.5,.334,w,.166,.18,stone)
            cube(side*x+j*w*.5,y,.334,.214,d,.18,stone)
    flush('花台 · 青石边框',.025)
for o in trees+[bush]:bpy.data.objects.remove(o,do_unlink=True)


group('11    天光与相机')
def camera(n,loc,target,lens):
    data=bpy.data.cameras.new(n);data.lens=lens;data.clip_end=450
    obj=bpy.data.objects.new(n,data);col.objects.link(obj);obj.location=loc;obj.rotation_euler=(V(target)-V(loc)).to_track_quat('-Z','Y').to_euler()
    return obj
cams=[camera('01  西面全景  |  正午齐喷',(0,-46,5.82),(0,-3.4,4.43),30.8),
camera('02  石蚌与水力钟',(0,-30,4.26),(0,-10,3.51),27.6),
camera('03  正门与女儿墙',(2.1,-21.4,8.28),(.22,-1,8.84),44.2),
camera('04  南岸生肖',(1.05,-20.75,2.75),(5.474,-13.35,1.926),33.3),
camera('05  台阶与水池平面',(4.6,-39,23.5),(0,-13.5,2.72),32.8),
camera('06  北岸生肖',(-1.05,-20.75,2.75),(-5.474,-13.35,1.926),33.3),
camera('07  翻尾鱼与石蚌',(.55,-18.77,4.482),(.035,-10.611,3.346),26.15),
camera('08  叠水与西楼',(-14.475,-19.826,6.496),(-4.053,-6.18,5.982),26.9),
camera('09  西立面  |  正投影',(0,-67,6.55),(0,0,6.55),52)]
cams[8].data.type='ORTHO';cams[8].data.ortho_scale=46.1
s.camera=cams[0]
worlddata=bpy.data.worlds.new('盛夏  ·  西照');s.world=worlddata
if not worlddata.node_tree:worlddata.use_nodes=True
nd=worlddata.node_tree.nodes;lk=worlddata.node_tree.links
bg=nd.get('Background');bg.inputs[0].default_value=(.51,.69,1,1);bg.inputs[1].default_value=.64
coords=nd.new('ShaderNodeTexCoord');coords.location=(-1200,590)
sep=nd.new('ShaderNodeSeparateXYZ');sep.location=(-1020,610);lk.new(coords.outputs['Normal'],sep.inputs[0])
mr=nd.new('ShaderNodeMapRange');mr.location=(-840,620);mr.inputs['From Min'].default_value=.005;mr.inputs['From Max'].default_value=-.272;lk.new(sep.outputs[2],mr.inputs[0])
ramp=nd.new('ShaderNodeValToRGB');ramp.location=(-631,670);ramp.color_ramp.elements[0].color=(.77,.87,1,1);ramp.color_ramp.elements[1].color=(.115,.39,.772,1);lk.new(mr.outputs[0],ramp.inputs[0])
noise=nd.new('ShaderNodeTexNoise');noise.location=(-996,270);noise.inputs['Scale'].default_value=6.6;noise.inputs['Detail'].default_value=6
lk.new(coords.outputs['Normal'],noise.inputs['Vector'])
nR=nd.new('ShaderNodeValToRGB');nR.location=(-715,325);nR.color_ramp.elements[0].position=.476;nR.color_ramp.elements[1].position=.709;lk.new(noise.outputs[0],nR.inputs[0])
mix=nd.new('ShaderNodeMixRGB');mix.location=(-290,582);lk.new(nR.outputs[0],mix.inputs[0]);lk.new(ramp.outputs[0],mix.inputs[1]);mix.inputs[2].default_value=(1.235,1.26,1.35,1)
sky=nd.new('ShaderNodeBackground');sky.location=(-30,510);lk.new(mix.outputs[0],sky.inputs[0]);sky.inputs[1].default_value=1.09
lightpath=nd.new('ShaderNodeLightPath');lightpath.location=(-40,890)
mx=nd.new('ShaderNodeMixShader');mx.location=(247,303);lk.new(lightpath.outputs[0],mx.inputs[0]);lk.new(bg.outputs[0],mx.inputs[1]);lk.new(sky.outputs[0],mx.inputs[2]);o=nd.get('World Output');o.location=(490,330);lk.new(mx.outputs[0],o.inputs[0])
sunD=bpy.data.lights.new('日光 · 西南偏上','SUN');sunD.energy=4.25;sunD.angle=.09;sunD.color=(1,.842,.64)
sun=bpy.data.objects.new('日照',sunD);col.objects.link(sun);sun.rotation_euler=V((.648,.582,-.78)).to_track_quat('-Z','Y').to_euler()
s.render.engine='CYCLES';s.cycles.device='GPU';s.cycles.samples=48;s.cycles.max_bounces=5;s.cycles.use_denoising=True
p=bpy.context.preferences.addons['cycles'].preferences;p.compute_device_type='OPTIX'
for d in p.get_devices_for_type('OPTIX'):d.use=d.type=='OPTIX'
s.render.resolution_x=2400;s.render.resolution_y=1350;s.render.resolution_percentage=100
s.render.image_settings.file_format='PNG'
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast'
s.view_settings.exposure=-.12
s.render.filepath='//Render.png'
s['范围']='长春园西洋楼海晏堂西立面及水力钟。比例推拟，非考古测绘。'
s['视角']='西望东，正面图左为北。按相机编号选择全景、蚌壳、门楼与生肖近景。'
s['水景']='静态艺术示意。齐喷状态以曲线网格表达。'
for scr in bpy.data.screens:
    for area in scr.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active;sp.clip_end=450
            sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=22
            sp.overlay.show_overlays=False;sp.shading.color_type='MATERIAL';sp.shading.show_cavity=True
            sp.region_3d.view_distance=26;sp.region_3d.view_location=(0,-6,4)
s.frame_start=1;s.frame_end=len(cams)
s['看图方法']='时间轴帧号 1 至 9 切换静态视角。第 9 帧隐藏前景，只看主楼。'
# Bind nine still views to frame numbers for one-click inspection in Blender.
for num,cam in enumerate(cams,1):
    mark=s.timeline_markers.new('%02d'%num,frame=num);mark.camera=cam
for c in s.collection.children:
    ix=int(c.name[:2])
    if ix in [1,2,9,11]:continue
    for ob in c.objects:
        for num in ([1,4,5,6,8,9] if ix==7 else [1,9]):
            hide=(num==9 or (ix==7 and num in [4,6]))
            for prop in ['hide_render','hide_viewport']:
                setattr(ob,prop,hide);ob.keyframe_insert(data_path=prop,frame=num)
s.frame_set(1)
s.camera=cams[0]
print('STATS',len(s.objects),sum(len(mesh.polygons) for mesh in bpy.data.meshes),flush=True)
if 'save' in args:
    bpy.context.preferences.filepaths.save_version=0
    if (ROOT/'Notes.md').exists():
        note=bpy.data.texts.new('说明与参考资料 · Notes.md')
        note.write((ROOT/'Notes.md').read_text(encoding='utf-8-sig'))
        note.use_fake_user=True
    bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'Haiyantang.blend'),compress=True)
if 'preview' in args:
    s.cycles.samples=5;s.render.resolution_percentage=46
    for p in args:
        if not p.isdigit():continue
        s.frame_set(int(p)+1)
        s.camera=cams[int(p)]
        s.render.filepath=str(W/('preview'+p+'.png'))
        bpy.ops.render.render(write_still=True)
