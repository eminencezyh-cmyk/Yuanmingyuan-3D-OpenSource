"""Animated waterwork for the close stair view, clock mouths and receiving bowls.
All liquid motion is baked as editable shape bases or evaluated with Blender geometry nodes.
Draped sheets accelerate over a free edge. Small droplets use their individual release velocities.
"""
import math,bpy,bmesh,numpy as np,random,json
from pathlib import Path
from math import pi,tau,sin,cos,exp,sqrt,atan2
from mathutils import Vector as V
from rainlib import Graph,Shape,basic,ma,mesh
RNG=random.Random(180176);U=RNG.uniform;G=9.80665
def unit(v):
    a=np.asarray(v,dtype=np.float64)
    return a/np.maximum(1.e-8,np.linalg.norm(a,axis=-1,keepdims=True))
def prop(o,delta,name,omega,cosine):
    if not o.data.shape_keys:o.shape_key_add(name='平衡面',from_mix=False)
    k=o.shape_key_add(name=name,from_mix=False)
    origin=np.empty(len(o.data.vertices)*3,dtype=np.float32);o.data.vertices.foreach_get('co',origin)
    k.data.foreach_set('co',origin+np.asarray(delta,dtype=np.float32).ravel());k.slider_min=-1.;k.slider_max=1.
    v=k.driver_add('value').driver
    v.expression=('cos' if cosine else 'sin')+'((frame-1)*%.10f)'%(omega/60.)
    assert v.is_simple_expression
def assign(me,name,values,vec=False):
    a=me.attributes.new(name,'FLOAT_VECTOR' if vec else 'FLOAT','POINT')
    a.data.foreach_set('vector'if vec else'value',np.ascontiguousarray(values,dtype='f').ravel())
class Mist:
    def __init__(self):self.path=[]
    def drop(self,p,v,life,r,stretch=1.2,g=G):
        if life<.005:return
        self.path.append([tuple(p),life,np.array(v)*life,(r,r,r*stretch),0.,RNG.random(),(0,0,-.5*g*life**2)])
    def impact(self,c,total=32,foot=.063,h=.074,r=.0028,wide=.58):
        x,y,z=c
        for i in range(total):
            u=U(0,tau);t=U(.17,1.05);d=wide*t
            p=(x+foot*t*cos(u),y+foot*t*sin(u),z+U(.001,.0075))
            av=sqrt(2*G*h*(.081+.92*RNG.random()**2.21));life=2.*av/G*U(.95,1.034)
            self.drop(p,(d*cos(u),d*sin(u),av),life,r*(.171+1.27*RNG.random()**1.83),U(1.06,1.93))
    def emit(self,col,name):
        pts,dur,vel,rad,base,seed,gravity=zip(*self.path)
        me=bpy.data.meshes.new(name);me.vertices.add(len(pts));me.vertices.foreach_set('co',np.asarray(pts,dtype='f').ravel())
        for name0,values,vec in [('寿命',dur,0),('线速项',vel,1),('粒径',rad,1),('离口时差',base,0),('重力项',gravity,1),('偏移',seed,0)]:
            assign(me,name0,values,vec)
        me.update();o=bpy.data.objects.new(name,me);col.objects.link(o)
        mod=o.modifiers.new('小水花 · 依实秒运动','NODES')
        mod.node_group=next(t for t in bpy.data.node_groups if t.name.startswith('常流 · 水珠抛射'))
        o['粒子数']=len(pts);o.visible_shadow=False
        return o
def spray_detail(s):
    # Original distant spray used 20 triangles per particle. Smooth the true silhouettes, then
    # bias toward a smaller diameter. Material Fresnel, rather than constant emission, gives the glints.
    counts={};changed=0
    for t in bpy.data.node_groups:
        if '水珠抛射' not in t.name:continue
        for n in t.nodes:
            if n.bl_idname=='GeometryNodeMeshIcoSphere':
                n.inputs['Subdivisions'].default_value=3;changed+=1
            if n.bl_idname=='GeometryNodeSetShadeSmooth':
                n.inputs['Shade Smooth'].default_value=True
    assert changed==2
    for o in list(s.objects):
        if o.type!='MESH' or '粒径' not in o.data.attributes:continue
        me=o.data;attr=me.attributes['粒径']
        v=np.zeros(len(me.vertices)*3,'f');attr.data.foreach_get('vector',v);v.shape=(-1,3)
        size=np.linalg.norm(v[:,:2],axis=1)/1.4142
        steady=('落点' in o.name or '细珠'in o.name)
        v[:,:2]*=np.minimum(.888,np.maximum(.372,.00332/size))[:,None] if not steady else .673
        v[:,2]=np.minimum(v[:,2]*(.74 if not steady else .576),v[:,0]*(2.98 if not steady else 1.972))
        attr.data.foreach_set('vector',v.reshape(-1));o.visible_shadow=False
        counts[o.name]=len(v)
    # Subdivision is upstream of the millimetric displacement, and downstream of the clock gate.
    for ob in list(s.objects):
        if '飞行时间 s'in ob or ob.name.startswith(('壶式铜盂 ·','蚌缘 ·','水眼 ·')):
            sub=ob.modifiers.new('流面圆转 · 细分','SUBSURF')
            sub.subdivision_type='CATMULL_CLARK';sub.levels=1;sub.render_levels=1
            if '飞行时间 s' in ob:
                prior=next(i for i,m in enumerate(ob.modifiers)if m.type=='DISPLACE')
                ob.modifiers.move(len(ob.modifiers)-1,prior)
                md=next(m for m in ob.modifiers if m.type=='DISPLACE');md.strength=.00387
            ob.visible_shadow=False
    for code in ['06b','06f','06g','06e']:
        m=ma(code);p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        g=Graph(m.node_tree,-3240,-2221);pos=g.pos()
        # The polygonal crystalline edge came from flat, nearly opaque lace beside the water core.
        if code=='06f':
            for key,value in [('IOR',1.333),('Roughness',.022),('Transmission Weight',.982),('Emission Strength',.021)]:
                g.set(p.inputs[key],value)
            for n in g.t.nodes:
                if n.type=='BUMP':n.inputs['Strength'].default_value*=.224
            g.set(p.inputs['Base Color'],(.923,.985,.998,1))
        elif code in ['06g','06e']:
            g.set(p.inputs['Transmission Weight'],.943 if code=='06g' else .976)
            g.set(p.inputs['Roughness'],.061 if code=='06g' else .043)
            g.set(p.inputs['Emission Strength'],.017 if code=='06g'else .012)
            g.set(p.inputs['Base Color'],(.938,.981,.996,1))
        else:
            g.set(p.inputs['Transmission Weight'],.979)
            for n in g.t.nodes:
                if n.type=='BUMP':n.inputs['Strength'].default_value*=.698
    return sum(counts.values())
def liquid(name,thickness=.0021,rough=.039,foam=.03):
    m=basic(name,(.952,.987,.996),rough,0.,0.,.982,1.333)
    g=Graph(m.node_tree,-1848,590);p=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED');out=next(n for n in g.t.nodes if n.type=='OUTPUT_MATERIAL')
    pos=g.pos()
    wave=g.node('TexNoise','水下气穴');wave.noise_dimensions='4D'
    # Carry the fine texture downward with the moving liquid. Background cups use the same
    # response under identical illumination. Disturbances within a pool do not slide downwards.
    vector=pos
    if '跌水' in name or '卷水' in name:
        shift=g.node('CombineXYZ','重力方向的条纹')
        dh=shift.inputs[2].driver_add('default_value').driver;dh.expression='frame*.02273'
        vector=g.vec('ADD',g.vec('MULTIPLY',pos,(1.24,1.24,.428)),shift.outputs[0])
    g.set(wave.inputs['Vector'],vector)
    wave.inputs['Scale'].default_value=55.4;wave.inputs['Detail'].default_value=3.12;wave.inputs['Roughness'].default_value=.637
    d=wave.inputs['W'].driver_add('default_value').driver;d.expression='frame*.029263'
    salt=g.invlerp(wave.outputs['Fac'],.568,.696)
    g.set(p.inputs['Transmission Weight'],g.plus(.999,g.times(-foam*1.765,salt)))
    g.set(p.inputs['Roughness'],g.plus(rough,g.times(.079,salt)))
    g.bump(p.inputs['Normal'],wave.outputs['Fac'],thickness,.431,'流动的反光碎面')
    g.set(p.inputs['Emission Color'],(.712,.854,.931,1));g.set(p.inputs['Emission Strength'],g.times(.29*foam,salt))
    ray=g.node('LightPath');trans=g.node('BsdfTransparent')
    mx=g.node('MixShader');g.set(mx.inputs[0],ray.outputs['Is Shadow Ray']);g.set(mx.inputs[1],p.outputs[0]);g.set(mx.inputs[2],trans.outputs[0])
    g.set(out.inputs[0],mx.outputs[0]);return m

Z=np.array([0.,0.,1.])
def layout():
    walks=[]
    for side in (-1,1):
        walks.append([(side*4.808,-6.169-1.008*i,5.2+(3.807-5.2)*(2*i+1)/13+.523,.443)for i in range(7)])
    for side in (-1,1):
        for j in (-1,1):
            a=[]
            for t in [.052,.143,.235,.326,.404,.516,.602,.684,.768,.852,.944]:
                x=side*(5.32+(8.114+j*2.114)*sin(t*pi/2))
                y=-26.966+(11.816+j*2.114)*cos(t*pi/2)
                h=3.807*max(0,1-(11*t/.402 if t<.402 else 11+15*max(0,t-.532)/.468)/26)
                a.append((x,y,h+.6,.449 if j<0 else .488))
            walks.append(a)
    return walks
def clear_basins(s,walks):
    src=np.array([p for line in walks for p in line])
    mats=[];surfaces=0
    for o in list(s.objects):
        if not ('莲瓣承水钵与槛墙卷草'in o.name or '石台踏跺与波纹侧槽'in o.name):continue
        b=bmesh.new();b.from_mesh(o.data);b.verts.ensure_lookup_table();seen=set();kill=[]
        for v in b.verts:
            if v.index in seen:continue
            boundary=[v];seen.add(v.index);part=[]
            while boundary:
                q=boundary.pop();part.append(q)
                for ed in q.link_edges:
                    w=ed.other_vert(q)
                    if w.index not in seen:seen.add(w.index);boundary.append(w)
            if len(part)not in (684,64):continue
            mat=o.data.materials[next(iter(v.link_faces)).material_index]
            pts=np.asarray([o.matrix_world@j.co for j in part])
            center=(pts.max(0)+pts.min(0))*.5
            if np.linalg.norm(src[:,:2]-center[:2],axis=-1).min()>.002:continue
            if len(part)==684:mats.append(mat)
            elif mat.name.startswith('06a'):surfaces+=1
            else:continue
            kill+=part
        bmesh.ops.delete(b,geom=kill,context='VERTS');b.to_mesh(o.data);o.data.update();b.free()
    print('BASINS',len(mats),surfaces,sorted({m.name for m in mats}),flush=True)
    assert len(mats)==surfaces==len(src)
    return mats[0]
def section(ctrl,n):
    pts=np.asarray([ctrl[0]]+ctrl+[ctrl[-1]])
    seq=[]
    for i in range(1,len(pts)-2):
        a,b,c,d=pts[i-1:i+3]
        for t in np.arange(n)/n:
            seq.append(b+.5*t*((c-a)+t*((2*a-5*b+4*c-d)+(3*(b-c)+d-a)*t)))
    return seq+[pts[-1]]
def bowl(shape,mat,q,theta,main):
    # Hand-cut scalloping. Lower one fluted edge to give the overspill a continuous path.
    x,y,z,r=q;ph=U(0,tau)
    edge=[(-.236,.578),(-.061,.665),(0,.665),(.052,.714),(.16,.674),(.21,.524),(.265,.483),(.323,.544),(.4,.682),(.477,.845),
        (.549,.945),(.607,1.02),(.677,1),(.706,.957),(.696,.885),(.615,.846),(.5,.721),(.34,.523),(.319,.355)]
    ang=np.arange(156 if main else 84)*tau/(156 if main else 84)
    u,v=np.cos(ang),np.sin(ang);lip=np.exp(-2*(1-np.cos(ang-theta))/.049)
    lathe=[]
    for h,b in section(edge,3 if main else 2):
        fluting=1.+.054*np.cos(12*ang)+.0032*np.sin(ang*9+ph)+.0028*np.cos(ang*21-ph+h*2)
        dist=r*b*fluting
        elev=z+r*(h-min(1,max(0,(h-.505)/.147))*.065*lip+.0024*np.sin(13*ang+ph)*np.cos(4*ang+h*8))
        lathe.append(np.stack([x+dist*u,y+dist*v,elev],-1))
    shape.add(np.array(lathe).tolist(),mat,caps=True)
class Water(Shape):
    def __init__(self):
        super().__init__();self.bands=[[] for _ in range(4)];self.rates=[tau*3.17,tau*6.713]
    def wave(self,surf,mat,amps,delay):
        self.add(surf.tolist(),mat,caps=True)
        for i,(omega,(amp,phase))in enumerate(zip(self.rates,amps)):
            phase=np.asarray(phase)-delay*omega
            for j,fn in enumerate([np.cos,np.sin]):
                self.bands[2*i+j].append((amp*fn(phase)[...,None]).reshape(-1,3))
    def finish(self,col,name):
        ob=self.flush(col,name)
        for i,b in enumerate(self.bands):
            prop(ob,np.vstack(b),('长波' if i<2 else '细波')+(' · 横向'if i%2 else' · 纵向'),self.rates[i//2],bool(i%2))
        ob.visible_shadow=False
        return ob
    def basin(self,q,mat,ip,main):
        x,y,z,r=q;ph=U(0,tau)
        seg=96 if main else 48
        ang=np.arange(seg)[None,:]*tau/seg
        fraction=np.array([.33,.52,.72,.806]+np.linspace(.875,.019,26 if main else 10).tolist())[:,None]
        rr=r*fraction*(1.+.038*np.cos(12*ang)*fraction**3)
        ax=x+rr*np.cos(ang);ay=y+rr*np.sin(ang);wx=np.hypot(ip[0]-ax,ip[1]-ay)
        level=z+r*.685
        wz=np.full_like(rr,level)
        wz[:4,:]=z+r*np.array([.343,.396,.53,.605])[:,None]
        k=np.clip((.914-fraction)*6,0,1)*np.exp(-wx*3.14);k[:4]=0.
        wz+=k*(.041*np.exp(-(wx/.084)**2)+.0046*np.cos(41*wx+ph)*np.sin(36*ay+3*ax))+.000969*np.cos(44*ax+ph)*np.sin(38*ay)
        surf=np.stack([ax,ay,wz],-1)
        self.wave(surf,mat,[(Z*(k*.0177)[...,None],ph+.32*np.sin(17*ax)),(Z*(k*.0089)[...,None],-ph+.74*np.cos(23*ay))],wx/1.18)
        if main:
            # Sparse entrained air only at the point of impact. Local wave displacements match the water surface.
            bubble=bpy.data.materials.get('H60 · 碎泡')
            for j in range(89):
                a=U(-pi,pi);rad=U(.018,.132)
                cx=ip[0]+rad*cos(a);cy=ip[1]+rad*sin(a);ww=exp(-rad*3.14)
                base=level+ww*(.041*exp(-(rad/.084)**2)+.0046*cos(41*rad+ph)*sin(36*cy+3*cx))
                r0=.00074+.00307*RNG.random()**1.69
                al=np.arange(8)[None,:]*tau/8;build=np.linspace(-1.2,1.49,5)[:,None]
                ax=r0*np.cos(build)*np.cos(al)+cx;ay=r0*np.cos(build)*np.sin(al)+cy
                hh=base+.0004+r0*np.sin(build)*.827+np.zeros_like(ax)
                p=np.stack((ax,ay,hh),axis=-1)
                self.wave(p,bubble,[(Z*(np.ones_like(ax)*ww*.0177)[...,None],ph+.32*np.sin(17*cx)),(Z*(np.ones_like(ax)*ww*.0089)[...,None],-ph+.74*np.cos(23*cy))],rad/1.18)
    def cascade(self,start,end,width,thick,mat,mist,main=False,jet=False,fine=False):
        a=np.asarray(start);b=np.asarray(end)
        rise=a[2]-b[2];distance=np.linalg.norm((b-a)[:2]);assert rise>0
        side=unit(np.cross(Z,b-a));n=unit(np.cross(side,Z))
        # Pressure at the lion nozzle, low inflow across the lip, acceleration in free fall.
        vz=-.28 if jet else .17 if rise>.08 else .39
        life=(vz+sqrt(vz*vz+2.*G*rise))/G
        v=n*distance/life+vz*Z
        nz=(76 if jet else 48)if main else 23
        nu=(28 if not jet else 20)if main else 14
        if fine:nz=max(17,nz//2);nu=8 if main else 6
        u=np.linspace(0.,1.,nz)[:,None];ang=np.arange(nu)[None,:]*tau/nu
        ca=np.cos(ang);sa=np.sin(ang);t=life*u
        ctr=a+v*t-.5*G*Z*t**2
        tan=unit(v-G*Z*t);vup=np.cross(tan,side)[:,None,:]
        phase=U(0,tau);ph=U(0,tau);slim=np.sqrt(np.linalg.norm(v)/np.linalg.norm(v-G*Z*t,axis=-1))[:,None]
        # Slight compression and lobe formation along the sheet. The dimensions follow the water speed.
        flank=ca*(.74+.26*np.abs(ca))
        ww=width*(slim**(.81 if jet else .43))*(1.+.088*np.sin(9.*u+phase)+.086*u*np.cos(13*u+ph-.45*ca))
        hh=thick*slim**(1.12 if jet else 1.46)*(1.+.18*np.cos(14*u+ph+3.58*ca)+.204*u*np.sin(23*u+6.53*ca+phase))
        h=ww*(ca if jet else flank);w=hh*sa*(1 if jet else 1.+.328*ca**4)
        flex=(.1+.9*u)*(.5 if fine else .79)
        h+=flex*width*.113*np.sin(13*ca+18*u+ph)
        w+=flex*thick*.402*np.sin(10*u+9*ca+phase)
        P=ctr[:,None,:]+side*h[...,None]+vup*w[...,None]
        sway=(.26+.74*u)*width*(.159 if not fine else .455)
        roll=(.25+.75*u)*thick*.396
        A=side*(sway*(.88+.24*ca))[...,None]+vup*(roll*(.71+sa))[...,None]
        B=side*(sway*(.23+.274*ca))[...,None]+vup*(roll*(1.16+.227*sa))[...,None]
        self.wave(P,mat,[(A,phase+1.4*ca+.413*np.sin(8*u)),(B,ph+6.8*ca+1.32*np.sin(9*u-3*ca))],t)
        if fine:return
        for j in range((125 if jet else 70)if main else 12):
            tf=U(.06,.866);ti=life*tf;e=RNG.choice([-1,1]);r=U(.00054,.00263)
            p=a+v*ti-Z*(.5*G*ti*ti)+side*width*U(.663,1.18)*e
            vl=v-G*Z*ti+side*e*U(-.047,.347)+n*U(-.22,.206)+Z*U(-.27,.221)
            mist.drop(p,vl,(life-ti)*U(.736,1.004),r,stretch=U(1.281,2.78))

def apply(s,new):
    group=new('R60 · 水法 / 莲钵漫溢与落珠')
    for o in list(s.objects):
        if o.name.startswith(('双阶 · 小喷泉','阶岸 · 细珠')):
            o.hide_render=True;o.hide_viewport=True
    changed=spray_detail(s)
    paths=layout();st=clear_basins(s,paths)
    hard=Shape();sheets=Water();faces=Water();mist=Mist()
    falling=liquid('H60 · 跌水 / 边缘挟气',.00312,.019,.089)
    foam=liquid('H60 · 浅水 / 冲击积沫',.000576,.017,.0189)
    basic('H60 · 碎泡',(.646,.763,.794),.137,.0,.021,.516,1.333)
    hits={};count=0;offshoots=0
    for j,walk in enumerate(paths):
        main=j in (0,5)
        for i,q in enumerate(walk):
            a=np.asarray(q[:3]);r=q[3];water=a+Z*.685*r
            if i==0 and j<2:
                side=-1 if j==0 else 1
                src=np.array((side*4.958+.427*sin(-side*.48),-5.405-.427*cos(-side*.48),6.902))
                target=water+np.array((-side*.052,.021,-.011))
                # The mouth stream rapidly narrows. The smaller ligaments peel away from its edges.
                sheets.cascade(src,target,.0448,.0336,falling,mist,main,True)
                for ex in [-1,1]:
                    p=src+np.array((.032*ex,.012,-.007))
                    b=target+np.array((ex*U(.045,.078),U(-.048,.03),-.002))
                    sheets.cascade(p,b,U(.00355,.0089),.0043,falling,mist,main,True,True)
                    offshoots+=1
                hits[j,i]=target
                count+=1
            if i==len(walk)-1:
                yaw=atan2(a[1]-walk[i-1][1],a[0]-walk[i-1][0])
            else:
                b=np.asarray(walk[i+1][:3]);rr=walk[i+1][3];vec=unit((b-a)*np.array([1.,1.,0.]))
                cross=np.cross(Z,vec);yaw=atan2(vec[1],vec[0])
                mid=b+Z*.685*rr
                start=water+vec*r*.815+Z*.0015
                end=mid-vec*rr*U(.343,.488)+cross*U(-.039,.063)-Z*.0094
                if abs(a[2]-b[2])<.03:
                    end=.52*water+.48*mid-Z*(.685*r-.275)
                else:hits[j,i+1]=end
                width=U(.046,.081) if j<2 else U(.057,.102)
                sheets.cascade(start,end,width,U(.0122,.0193),falling,mist,main)
                count+=1
                # Small side streams form where water catches an imperfect edge.
                for ex in [-1,1]:
                    if not main and RNG.random()<.58:continue
                    gap=width*ex
                    p=start+gap*cross*U(.814,1.04)-.0034*Z
                    t=end+cross*gap*U(1.02,1.794)+vec*U(-.107,-.033)
                    sheets.cascade(p,t,U(.005,.015),U(.0026,.0052),falling,mist,main,False,True)
                    offshoots+=1
                if abs(a[2]-b[2])<.03:mist.impact(end,12,.068,.07)
            bowl(hard,st,q,yaw,main)
            imp=hits.get((j,i),water)
            faces.basin(q,foam,imp,main)
            is_lion=j==0 and i==0
            mist.impact(imp+Z*.024,237 if is_lion else 137 if main else 17,.068,.181 if is_lion else .093,.0041 if main else .00374,.823)
    hard.flush(group,'海棠式莲钵 · 磨圆十二瓣与溢口')
    s1=sheets.finish(group,'澄流 · 束腰、分丝与自由跌落')
    s2=faces.finish(group,'积水 · 盆心卷气与交叠波纹')
    mist.emit(group,'阶水 · 边缘飞散与冲击水花')
    for ob in list(s.objects):
        if '吐水石狮'in ob.name:
            sub=ob.modifiers.new('雕塑圆转细分','SUBSURF')
            sub.levels=1;sub.render_levels=2 if '北'in ob.name else 1
            tex=bpy.data.textures.new('石质 · 敲修与风化 '+ob.name,'CLOUDS')
            tex.noise_scale=.0385;tex.noise_depth=2
            md=ob.modifiers.new('石质局部松动','DISPLACE');md.texture=tex;md.strength=.0054;md.texture_coords='GLOBAL'
    from finish60 import lamp
    strip=lamp(group,'阶钵 · 檐间的反光',(-5.9,-7.22,7.32),(-4.78,-7.5,5.12),(.797,.861,1.),33.,.51,2.3,True,104)
    strip.visible_diffuse=False;strip.visible_volume_scatter=False
    vessel=collector(s,group)
    return dict(collector=vessel,basins=sum(map(len,paths)),threads=count,frays=offshoots,stone_vertices=len(hard.v),
        sheets=len(s1.data.vertices),surfaces=len(s2.data.vertices),splash_particles=len(mist.path),
        other_particles=changed,method='Gravity-driven trajectories, moving cross sections and animated impact ripples. Art-directed reconstruction, no fluid cache required.')

def collector(s,col):
    """Catch cup. Thin partial sheets roll past the rounded bronze edge.
    Each added mouth drives a small crown at its own point and time of impact.
    Coordinates agree with the archived clock solver and mouth geometry.
    """
    for o in s.objects:
        if o.name.startswith('壶式铜盂 · 溢落'):
            o.hide_render=True;o.hide_viewport=True
        if o.name=='鎏铜花盆式集水盂':
            sub=o.modifiers.new('锤圆口沿与铜花','SUBSURF');sub.levels=1;sub.render_levels=1
    film=liquid('H60 · 铜沿卷水 / 透光薄层',.00284,.031,.068)
    bubbles=liquid('H60 · 承露盂 / 冲击气泡',.00513,.046,.211)
    overflow=Water();mist=Mist();steady=Water()
    centre=np.array((0.,-28.73,1.235))
    def over(az,radius,thk,spread,thinner=False,low=False):
        # A lip at 0.84 m and a bronze bead centred at 0.85 m. Extend just beyond its tangent.
        ob=steady if low else overflow
        L=27 if thinner else 59;N=8 if thinner else 20
        theta=(np.arange(N)*tau/N)[None,:];A=np.cos(theta);B=np.sin(theta)
        u=np.linspace(0,1,L)[:,None]
        v0=U(.254,.524)
        t=u*sqrt(2*1.073/G)
        r=.824+.057*(1.-np.exp(-t*28))+v0*t
        hh=-.015+4.903325*t*t-.0034*np.exp(-u*36)
        freq=U(0,tau);ph=U(0,tau)
        w0=radius*(.996-.41*u)*(1.+.158*np.sin(u*9+freq)+.115*np.cos(u*19.-ph))*np.maximum(.38,1.-u*.48)
        w0*=1.+np.minimum(.43,u*.526)*np.sin(49*u+ph)*np.cos(17*u+freq)
        h0=thk*np.sqrt(.69/(.695+G*t))
        r=r+u*(.0065*np.cos(u*15+ph)+.0046*np.sin(u*23.-freq))
        d=az+u*spread+u*.0153*np.sin(u*9.+ph)
        th=d+A*w0/r+u*.00338*np.sin(A*7.+ph+u*9.)
        er=np.stack([np.cos(th),np.sin(th),np.zeros_like(th)],-1);et=np.cross(Z,er)
        slope=unit(np.stack([G*t, .057*28*np.exp(-t*28)+v0],-1).reshape(L,2))
        norm=er*slope[:,None,0:1]+Z*slope[:,None,1:2]
        P=centre+r[...,None]*er-hh[...,None]*Z
        P+=norm*(B*h0*(1.+.216*np.sin(u*19+ph+6*A))+.0023*np.sin(9*A+ph+12*u))[...,None]
        mul=.17+.83*u
        long=mul[...,None]*(.00584*norm+et*(.00516+.119*A*w0)[...,None])
        short=mul[...,None]*(.00432*norm+et*(.00294+.084*A*w0)[...,None])
        ob.wave(P,film,[(long,ph+1.371*A+np.sin(u*4.37)),(short,freq+6.33*A+np.sin(u*11.47))],t)
        if not thinner:
            for j in range(18 if low else 38):
                k=RNG.randrange(9,L-5);i=RNG.choice((0,N//2));loc=P[k,i]
                vv=(P[k+1,i]-P[k-1,i])/(2.*float(t[1,0]))+U(-.283,.283)*er[k,i]+U(-.259,.259)*et[k,i]
                mist.drop(loc,vv,(t[-1,0]-t[k,0])*U(.71,1.02),U(.00113,.00327),U(1.491,3.42))
            mist.impact(P[-1,0]+.02*Z,13,.043,.067,.00286,.469)
    count=0
    for j in range(35):
        alpha=tau*(j+U(-.34,.38))/35.
        low=j in (3,8,12,15,19,24,27,29)
        wid=U(.0086,.076) if not low else U(.009,.017)
        thick=U(.004,.011) if not low else .00437
        drift=U(-.098,.098)
        over(alpha,wid,thick,drift,low=low);count+=1
        for side in (-1,1):
            if RNG.random()<.41:continue
            over(alpha+side*wid/.84*U(.84,1.067),U(.002,.007),U(.00237,.0051),drift+U(-.054,.054),True,low);count+=1
    # Remove excess water above the rim at low flow. The main surge arrives after travelling time.
    steady.finish(col,'承露盂 · 常流沿铜口挂落')
    high=overflow.finish(col,'承露盂 · 午正漫过铜口')
    def visibility(ob,frame):
        for at,off in [(1,True),(frame-1,True),(frame,False)]:
            ob.hide_render=off;ob.keyframe_insert('hide_render',frame=at)
            ob.hide_viewport=off;ob.keyframe_insert('hide_viewport',frame=at)
    # A very short gravity-fed transient displaces the rim from the contact line.
    visibility(high,2536)
    for ob in (high,):
        for at,amount in [(1,.001),(2536,.004),(2541,.049),(2548,.207),(2557,.615),(2563,1.)]:
            ob.scale.z=amount;ob.location.z=1.249*(1.-amount)
            ob.keyframe_insert('scale',frame=at);ob.keyframe_insert('location',frame=at)
    vis_mist=mist.emit(col,'承露盂 · 溢水断珠与落水花');visibility(vis_mist,2553)
    # Footprints around the twelve plunging jets. Form crowns from paired surfaces, trailing the impact.
    for jet in sorted([o for o in s.objects if '飞行时间 s'in o],key=lambda x:x.name):
        p=np.array(jet['落点']);p[2]=1.216
        n=unit((p-np.asarray(jet['起点']))*np.array([1.,1.,0.]))
        phi=atan2(n[1],n[0]);ph=U(0,tau)
        c=Water()
        az=np.arange(64)[None,:]*tau/64
        t=np.array([0,.156,.293,.475,.686,.838,.943,1.,.958,.857,.709,.509,.358,.165,.041])[:,None]
        m=np.array([0,0,0,0,0,0,0,.0025,.006,.008,.012,.016,.019,.026,.034])[:,None]
        ht=U(.062,.118)
        r=.031+.08*t**1.57-m+.011*np.sin(4.53*t+6*az+ph)*t
        az=az+.095*t*np.sin(3.*az+ph)
        er=np.stack([np.cos(az),np.sin(az),np.zeros_like(az)],-1)
        E=.746+.243*np.cos(az-phi)
        fingers=.175*np.sin(5*az+ph)+.481*(.5+.5*np.cos(9*az+ph+.47*np.sin(17*az)))**2
        h=t*ht*(.917+t**2*fingers)*E
        base=p+r[...,None]*er+h[...,None]*Z+.036*(t*t)[...,None]*n
        c.wave(base,bubbles,[(.029*(t**1.31)[...,None]*(Z+.548*er),ph+6*az+.351*np.sin(13*az)),
                 (.017*(t**1.6)[...,None]*(Z+.47*er),ph-9*az+.418*np.cos(4*az))],.087*t)
        obj=c.finish(col,jet['生肖']+' · 射流压入盂面的水冠')
        if '马'not in jet['生肖']:
            f=2461+round(float(jet['飞行时间 s'])*60)
            visibility(obj,f)
            for j,val in [(1,.016),(f,.031),(f+2,.662),(f+6,1.)]:
                obj.scale.z=val;obj.location.z=1.218*(1-val)
                obj.keyframe_insert('scale',frame=j);obj.keyframe_insert('location',frame=j)
    return dict(overflow_count=count,spill_drops=len(mist.path),impact_crowns=12)
