"""Close-up work for the west doors, glazed mullions and bronze portraits.
The finial, cast frame and paired pull positions follow the existing reconstruction.
Decorative chasing and small signs of weathering are interpretive.
"""
import bpy,bmesh,random,math
import numpy as np
from math import sin,cos,sqrt,pi,tau
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
from rainlib import Graph,Shape,ma,basic
from lenses import linear
rng=random.Random(17151786)
U=rng.uniform
def shape_group(name,o,clear=False):
    bb=bmesh.new();bb.from_mesh(o.data);bb.verts.ensure_lookup_table()
    regions=[];seen=set()
    for start in bb.verts:
        if start.index in seen:continue
        fringe=[start];seen.add(start.index);part=[]
        while fringe:
            q=fringe.pop();part.append(q)
            for e in q.link_edges:
                z=e.other_vert(q)
                if z.index not in seen:seen.add(z.index);fringe.append(z)
        mat=o.data.materials[next(iter(start.link_faces)).material_index].name[:3]
        if name=='door'and mat not in ['04a','04g']:continue
        if name=='glass'and not mat.startswith('05'):continue
        vs=[o.matrix_world@q.co for q in part]
        lo=V(min(pt)for pt in zip(*vs));hi=V(max(pt)for pt in zip(*vs));centre=(lo+hi)*.5
        if name=='door'and (not .017<=abs(centre.x)<.28 or lo.y> -1.137 or hi.z<5.33 or lo.z>8.86):continue
        if name=='door'and len(part)not in [35,84,184]:continue
        regions.append((mat,lo,hi,part))
    data=[(m,L,H,len(p))for m,L,H,p in regions]
    if clear:
        bmesh.ops.delete(bb,geom=[v for _,_,_,p in regions for v in p],context='VERTS')
        bb.to_mesh(o.data);o.data.update()
    bb.free();return data
def facet(o,w):
    m=o.modifiers.new('手工倒棱 · 迎光边','BEVEL');m.width=w;m.segments=3;m.limit_method='ANGLE';m.angle_limit=.72;m.harden_normals=True
    n=o.modifiers.new('大面保平','WEIGHTED_NORMAL');n.keep_sharp=True;n.weight=29
def lamp(collection,name,P,T,col,pwr,width,height,gloss=True,spread=132):
    light=bpy.data.lights.new(name,'AREA');light.energy=pwr;light.size=width;light.shape='ELLIPSE';light.size_y=height
    light.color=col;light.spread=math.radians(spread)
    o=bpy.data.objects.new(name,light);collection.objects.link(o);o.location=P
    o.rotation_euler=(V(T)-V(P)).to_track_quat('-Z','Y').to_euler()
    o.visible_glossy=gloss;o.visible_transmission=False
    return o
def metal(name,albedo,wear,rough):
    m=basic(name,albedo,rough,.93);g=Graph(m.node_tree,-1966,50);p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    at=g.pos();ox=g.noise(g.vec('MULTIPLY',at,(1.3,1.,.65)),36.,5.1,.195)
    marks=g.noise(at,451.,4.34,.137);micro=g.noise(at,1563.,2.2,.207)
    scratch=g.noise(g.vec('MULTIPLY',at,(11.,2.,1.)),187.,2.68,.26)
    blot=g.invlerp(g.plus(g.times(ox,.83),g.times(marks,.45)),.691,.926)
    c=g.mix((*albedo,1),(*wear,1),g.times(.85,blot));c=g.mix(c,(.017,.046,.038,1),g.times(.72,g.invlerp(ox,.646,.756)))
    g.set(p.inputs['Base Color'],g.mix(c,(.45,.362,.22,1),g.times(.268,g.invlerp(scratch,.608,.746))))
    g.set(p.inputs['Roughness'],g.plus(rough-.105,g.plus(g.times(.147,blot),g.times(.165,micro))))
    g.bump(p.inputs['Normal'],marks,.00031,.474,'铸面')
    g.bump(p.inputs['Normal'],scratch,.000072,.362,'细擦痕')
    g.bump(p.inputs['Normal'],micro,.000040,.31,'铜胎孔隙')
    g.set(p.inputs['Coat Weight'],.286);g.set(p.inputs['Coat IOR'],1.333);g.set(p.inputs['Coat Roughness'],.093)
    g.set(p.inputs['Coat Normal'],g.get(p.inputs['Normal']))
    return m
def bind(ob,parent):
    ob.parent=parent;ob.matrix_parent_inverse=parent.matrix_world.inverted()
def make_bvh(o):
    vs=[o.matrix_world@v.co for v in o.data.vertices];faces=[tuple(p.vertices)for p in o.data.polygons]
    return BVHTree.FromPolygons(vs,faces)
def door(col,wet):
    red=metal('门钹 · 熟铜',(.346,.15,.063),(.074,.06,.038),.31)
    gold=metal('门钹 · 包浆磨亮',(.578,.311,.113),(.197,.097,.028),.259)
    black=metal('门钹 · 錾刻暗槽',(.083,.041,.019),(.017,.042,.036),.436)
    total=0
    for side in [-1,1]:
        panel=bpy.data.objects['西面正中 · '+('左扇' if side<0 else '右扇')]
        ob=panel;parts=shape_group('door',ob,True)
        assert len([p for p in parts if p[3]==184])==1 and len([p for p in parts if p[3]==84])==1
        # Eliminate the polygonal rings and low-sided bosses on the original low-detail casting.
        facet(ob,.00245)
        kit=Shape();beads=Shape()
        for _,L,H,num in parts:
            c=(L+H)*.5
            if num==35:
                kit.sphere(c,(.0208,.0208,.01824),red,28,13,(0,-1,0))
                if abs(c.z-6.566)<1.14:
                    kit.cord([c+V((.0171*cos(tau*j/42),-.0061,.0171*sin(tau*j/42)))for j in range(43)],.00168,gold,8)
                    kit.sphere(c+V((0,-.0185,0)),(.00402,.00398,.00166),gold,14,6,(0,-1,0))
        x=.137*side;z=6.629
        def disk(radius,dep,number=72,lobes=0,depth=.0):
            return [(x+radius*(1+depth*cos(lobes*tau*j/number))*cos(tau*j/number),-dep,
                     z+radius*(1+depth*cos(lobes*tau*j/number))*sin(tau*j/number)) for j in range(number)]
        def rim(rad,d,tube,material,frequency=0,fac=.0):
            loop=disk(rad,d,104,frequency,fac);kit.cord(loop+[loop[0]],tube,material,9)
        kit.add([disk(radius,d,96,12,k)for d,radius,k in [(1.196,.055,.08),(1.207,.061,.082),(1.211,.057,.071),(1.214,.045,.064),(1.218,.038,.05),(1.242,.029,0)]],red,True,True)
        rim(.0556,1.212,.00167,gold,12,.071)
        rim(.0443,1.215,.00154,black,12,.057)
        rim(.0303,1.241,.00271,gold)
        for j in range(12):
            a=j*tau/12
            tip=V((cos(a),0,sin(a)));u=V((-sin(a),0,cos(a)));C=V((x,-1.216,z))
            kit.cord([C+tip*(.035+.017*k/10)+V((0,-.010*(1-k/10),0))for k in range(11)],
                     [.00071+.00282*sin(pi*k/10)**.74 for k in range(11)],gold,8)
        # A socket, a flower-cut stud, the freely suspended oval bail and two chased shoulders.
        kit.add([disk(r,d,96,10,k)for d,r,k in[(1.234,.027,0),(1.246,.038,.02),(1.257,.043,.022),(1.275,.043,.018),(1.284,.038,.019),(1.292,.027,.02),(1.297,.022,.013),(1.299,.006,.003)]],red,True,True)
        rim(.0391,1.282,.00197,gold,10,.019);rim(.0355,1.288,.00173,black,10,.018)
        rim(.0234,1.296,.00146,gold,10,.018);rim(.0151,1.299,.00122,black)
        for k in range(11):
            a=tau*k/11
            kit.sphere((x+.02951*cos(a),-1.2939,z+.02951*sin(a)),(.00321,.00321,.00318),gold,10,6,(0,-1,0))
        kit.sphere((x,-1.298,z),(.0123,.0123,.00631),gold,23,11,(0,-1,0))

        def section(t,radadd=0,steps=28):
            k=t+side*.036;h=sin(k)
            pt=V((x+.0887*cos(k),-1.262+.03213*h,6.537+.108*h))
            tangent=V((-.0887*sin(k),.03213*cos(k),.108*cos(k))).normalized()
            front=V((0,-.961,.286))
            n=tangent.cross(front).normalized();w=n.cross(tangent).normalized()
            rr=.01526-.00119*h+.000337*cos(3*k+side*.32)+.00111*cos(2*k)
            return [pt+(n*cos(tau*j/steps)+w*sin(tau*j/steps))*((radadd+rr)*(1+.018*cos(4*tau*j/steps+2.4*t)))for j in range(steps)]
        kit.add([section(tau*i/160)for i in range(161)],gold,True,False,True)
        for central in [.186*pi,.814*pi,1.312*pi,1.688*pi]:
            for off,rise,mat in [(-.057,.00083,red),(-.026,.00051,black),(0,.00153,gold),(.028,.00056,black),(.057,.00083,red)]:
                kit.add([section(central+off+.0137*t,.00011+rise*cos(t*pi*.5))for t in (-1,-.66,0,.66,1)],mat,True,False,True)
        for j in (-1,1):
            for k in (-1,1):
                px=x+j*.0499;py=-1.2001;pz=6.605+k*.1002
                kit.sphere((px,py,pz),(.0058,.0058,.00403),gold,18,9,(0,-1,0))
                kit.cord([(px-.0021,-1.2037,pz-.0017),(px+.0021,-1.2037,pz+.0017)],.00051,black,6)
        obj=kit.flush(col,('左'if side<0 else'右')+' · 莲纹铜铺首、嵌钉与錾线提环')
        bind(obj,panel)
        # Tiny beads adhere to the actual surfaces of both the metalware and the door.
        bpy.context.view_layer.update()
        trees=[make_bvh(obj),make_bvh(panel)]
        for k in range(1292):
            px=side*U(.011,.441);pz=U(6.02,7.259);p0=V((px,-1.49,pz))
            hits=[t.ray_cast(p0,(0,1,0),.42) for t in trees];hits=[(p,n,d)for p,n,i,d in hits if p is not None]
            if not hits:continue
            q,n,d=min(hits,key=lambda h:h[-1]);n=-n if n.y>0 else n
            if n.z<-.62 and rng.random()<.61:continue
            radius=.00044+.00257*rng.random()**4
            if n.z>.38:radius*=1.207
            beads.sphere(q-n*radius*.119,(radius,radius*U(.9,1.22),radius*U(.447,.867)),wet,7 if radius<.00136 else 10,5,n)
            total+=1
        for j in range(6):
            t=pi*(1.421+j*.027)+.014*side
            q=min(section(t),key=lambda p:p.z)
            d=.00377 if j==3 else U(.00051,.00184)
            beads.sphere(q-V((0,0,d*.43)),(d,d*.946,d*1.461),wet,14,8)
        ob=beads.flush(col,('北'if side<0 else'南')+'扇 · 凝露与挂珠');ob.visible_shadow=False;bind(ob,panel)
    return total
def window(col,wet):
    obj=bpy.data.objects['西面正中 · 楼上 · 正间窗'];obj.data=obj.data.copy()
    panes=shape_group('glass',obj)
    assert len(panes)>24
    # Each individually angled light has its own front plane. Ray tests keep liquid from floating above it.
    glass=make_bvh(obj)
    for m in obj.material_slots:
        if m.material.name[:2]not in ('05','07'):continue
        pre=m.material.name[:3];mm=m.material.copy();mm.name='正间窗 · '+mm.name;m.material=mm
        p=next(n for n in mm.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        g=Graph(mm.node_tree,-1857,-1884);at=g.pos()
        if pre[:2]=='05':
            cast=g.noise(g.vec('MULTIPLY',at,(.91,1.,.627)),12.44,4.2,.211)
            trail=g.noise(g.vec('MULTIPLY',at,(1.417,1,.117)),43.,3.1,.481)
            stain=g.invlerp(g.plus(g.times(cast,.42),g.times(trail,.61)),.388,.633)
            g.bump(p.inputs['Normal'],cast,.00117,.43,'旧玻璃不平度');g.bump(p.inputs['Normal'],trail,.000064,.36,'雨水纵迹')
            g.set(p.inputs['Roughness'],g.plus(.054,g.times(.203,stain)))
            g.set(p.inputs['Emission Strength'],g.times(g.get(p.inputs['Emission Strength']),g.plus(.095,g.times(.199,stain))))
            g.set(p.inputs['Coat Weight'],.37);g.set(p.inputs['Coat Roughness'],.074);g.set(p.inputs['Transmission Weight'],.806)
            g.set(p.inputs['Coat Normal'],g.get(p.inputs['Normal']))
        else:
            fine=g.noise(g.vec('MULTIPLY',at,(5.41,.89,.23)),154.,3.77,.326)
            grain=g.noise(g.vec('MULTIPLY',at,(7.44,1.221,.413)),17.372,4.6,.299)
            g.set(p.inputs['Base Color'],g.mix(g.get(p.inputs['Base Color']),(.091,.039,.016,1.),g.times(.79,grain)))
            g.bump(p.inputs['Normal'],grain,.00058,.617,'漆下木丝');g.bump(p.inputs['Normal'],fine,.000142,.628,'细纤维')
            g.set(p.inputs['Coat Normal'],g.get(p.inputs['Normal']));g.set(p.inputs['Coat Weight'],.39)
    facet(obj,.00136)
    # Joinery at shooting distance. A pair of bronze weather strips and small cross-pins
    # on the original six-by-ten frame. Leave the transparent panes unobstructed.
    jo=Shape();dark=ma('04c');copper=ma('04b');glints=ma('04g')
    for u in range(1,6):
        x=-4.04+(u-3)*1.579/6
        wid=.061 if u==3 else .023
        for sign in (-1,1):
            px=x+sign*wid*.326
            jo.cord([(px,-1.0111,6.04),(px,-1.0111,9.113)],.00129,copper,9)
        for zz in range(1,10):
            z=6.04+(3.255-.086-.088)*zz/10
            # Small quatrefoil escutcheon at the meeting rail, half-round bronze pegs elsewhere.
            R=.0193 if zz==5 else .0126 if u==3 else .00998
            jo.sphere((x,-1.021,z),(R,R,R*.32),dark,20,7,(0,-1,0))
            for jj in range(4):
                t=jj*pi/2
                jo.sphere((x+R*.843*cos(t),-1.0215,z+R*.843*sin(t)),(.544*R,.53*R,.23*R),copper,14,6,(0,-1,0))
            loop=[]
            for k in range(45):
                t=k*tau/44;r=R*(1.11+.205*cos(t*4))
                loop.append((x+r*cos(t),-1.0236,z+r*sin(t)))
            jo.cord(loop,.00113,glints,7)
            jo.sphere((x,-1.024,z),(.488*R,.488*R,.319*R),glints,16,8,(0,-1,0))
            if zz==5:
                for side in [-1,1]:
                    path=[(x+side*.012,-1.0061,z),(x+side*.028,-1.0061,z),(x+side*.061,-1.0061,z),(x+side*.084,-1.0061,z)]
                    jo.cord(path,[.0047,.0064,.0027,.0007],copper,10)
    jo.flush(col,'正间北窗 · 铜压条与交点小钉')
    # The warm veil sits behind the panes. Real folds break up otherwise uniform emission.
    gauze=basic('灯影 · 帘纱',(.611,.329,.125),.78,0)
    g=Graph(gauze.node_tree,-1680,700);p=next(n for n in gauze.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    at=g.pos();fold=g.noise(g.vec('MULTIPLY',at,(5.148,.733,.31)),2.491,4,.291)
    thread=g.noise(g.vec('MULTIPLY',at,(1,.36,.562)),711.,2,.103)
    dist=g.vec('DISTANCE',at,(-4.614,-.716,6.153))
    bright=g.math('POWER',g.invlerp(dist,2.129,.019),2.04)
    power=g.times(g.times(g.plus(.17,g.times(1.39,fold)),g.plus(.61,g.times(.711,thread))),g.plus(.026,g.times(2.105,bright)))
    g.set(p.inputs['Emission Strength'],power);g.set(p.inputs['Emission Color'],(1.,.532,.221,1.))
    g.bump(p.inputs['Normal'],thread,.0007,.64,'经纬');g.set(p.inputs['Sheen Weight'],.764)
    g.set(p.inputs['Sheen Roughness'],.732)
    cloth=Shape()
    cloth.add([[(-5.011+1.944*j/175,-.735+.0369*sin(tau*9.21*j/175+.515*k/15)+.0147*cos(tau*16.145*j/175+1.21*k/15),5.951+3.432*k/15)for j in range(176)]for k in range(16)],gauze,False,False)
    curtain=cloth.flush(col,'窗后帘纱 · 光透经纬');curtain.visible_shadow=False
    beads=Shape();total=0;animated=0
    def hit(x,z):
        pt,n,i,t=glass.ray_cast(V((x,-1.33,z)),V((0,1,0)),.4)
        if pt is not None and -.961<pt.y<-.948:return pt
    for number,(mt,L,H,npts)in enumerate(panes):
        if H.z<5.99 or L.z>8.46:continue
        xx=(L.x+H.x)*.5
        count=51 if xx<-3.84 else 16
        for j in range(count):
            x=U(L.x+.011,H.x-.011);z=U(L.z+.013,H.z-.012)
            c=hit(x,z)
            if c is None:continue
            d=U(.00038,.00106)+.00435*rng.random()**4.4
            beads.sphere(c+V((0,d*.17,0)),(d*U(1.01,1.48),d,d*U(.559,.904)),wet,9 if d<.002 else 12,6,(0,-1,0))
            total+=1
            if d>.00363 and rng.random()<.30:
                rr=U(.02,.075)
                if z+rr<H.z-.017:
                    beads.cord([c+V((.00053*sin(t*.771),.00012,t*rr/13))for t in range(14)],[.00026+.00094*(1-t/14)for t in range(14)],wet,6)

        if -4.827<xx<-4.057 and 6.38<L.z<7.54:
            # A trickle sticks briefly, gathers speed and arrests at the sill of this pane.
            slide=Shape();x0=U(L.x+.047,H.x-.047);size=U(.00417,.00647);phase=U(-.29,.51)
            slide.sphere((0,.0001,0),(size*.817,size*.632,size*1.716),wet,14,8)
            slide.sphere((.00004,.00012,size*1.97),(size*.357,size*.308,size*.97),wet,11,6)
            tip=slide.flush(col,'玻璃挂流 · %02d'%number);tip.visible_shadow=False
            for frame in range(744,950,2):
                u=max(0,min(1,(frame-752)/192+.21*phase));f=u*u*(3.-2*u)
                dz=.0141*math.sin(u*12.961+phase*tau)*math.sin(pi*u)**2
                z=H.z-.052-f*(H.z-L.z-.092)+dz;x=x0+.0016*sin(16.78*u+phase)
                P=hit(x,z)
                if P is None:continue
                tip.location=P;tip.scale=(1+.14*sin(u*21),1,.837+.357*(1-cos(u*16.87))*.5)
                tip.keyframe_insert('location',frame=frame);tip.keyframe_insert('scale',frame=frame)
            linear(tip);animated+=1
    all_drops=beads.flush(col,'玻璃 · 附水与细流');all_drops.visible_shadow=False
    return len(panes),total,animated
def stage(s,new):
    c=new('雨 19　西门反光与铜像轮廓')
    cool=(.617,.857,1.);ink=(.465,.779,.892);amber=(1.,.59,.279);linen=(.991,.81,.618)
    # Broad sky, and warmer bounces kept near the two lanterns.
    lamp(c,'西门 · 云光',(-3.771,-4.935,9.383),(0,-1.45,7.351),cool,62.73,2.15,3.81)
    lamp(c,'铜环 · 冷侧光',(-1.027,-2.027,7.512),(.01,-1.174,6.506),cool,7.896,.249,1.38)
    lamp(c,'铜环 · 南灯掠光',(1.03,-1.752,6.211),(-.049,-1.208,6.537),amber,4.252,.218,.885)
    lamp(c,'门钉 · 天光反条',(.037,-2.655,7.767),(0,-1.221,6.638),(.66,.842,.941),4.087,1.167,.252)
    lamp(c,'窗槅 · 柔光',(-3.461,-2.244,7.92),(-4.24,-.947,6.865),cool,4.506,.326,1.14)
    lamp(c,'窗槅 · 西侧檐影',(-5.382,-1.633,6.231),(-4.481,-.954,6.911),linen,1.356,.087,.344)
    lamp(c,'冠饰 · 侧逆光',(4.147,-4.497,15.423),(.619,-1.981,12.022),(.719,.812,.93),128.03,3.121,1.013)
    lamp(c,'北岸 · 丑牛眼神光',(-2.355,-20.882,2.938),(-3.113,-19.521,2.283),(.99,.856,.766),9.447,1.684,.768)
    lamp(c,'北岸 · 牛角反光',(-4.079,-19.878,3.487),(-3.11,-19.55,2.407),ink,9.519,.506,.991)
    lamp(c,'南岸 · 午马天光',(5.624,-23.628,3.533),(6.607,-21.717,2.245),cool,7.62,1.324,.799)
    lamp(c,'铜盂 · 浪花冷光',(-1.834,-30.165,3.441),(.014,-28.737,1.226),cool,16.713,1.874,.755)
    lamp(c,'铜盂 · 铜瓣反光',(2.188,-30.519,1.861),(.12,-29.617,.998),linen,10.235,.491,1.411)
    lamp(c,'北梯 · 窗前反照',(-3.098,-8.55,8.713),(-4.873,-6.696,6.531),cool,53.87,1.631,2.188)
    return len(c.objects)
def apply(s,new):
    wet=ma('澄雨 ·')
    r={}
    r['door_beads']=door(new('雨 17　西正门 · 錾花铜环与凝露'),wet)
    print('DOOR',r,flush=True)
    panes,beads,trickles=window(new('雨 18　临窗 · 窗纱与雨滴'),wet)
    r.update(panes=panes,window_beads=beads,moving_trickles=trickles)
    r.update(reflected_lights=stage(s,new))
    print('DETAILS',r,flush=True)
    return r
