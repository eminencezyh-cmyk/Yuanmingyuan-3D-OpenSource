"""Animated hydraulic system. All motion survives save/reload without Python handlers.
Clock time is separate from particle time. The photographically visible portion of each
stream is the moving interval between the front released at valve opening and the tail
released at closing. Values carried on points are in physical seconds and metres.
"""
import bpy,math,random,json
import numpy as np
from math import sin,cos,pi,tau,sqrt,atan2
from mathutils import Vector as V
import common as g
from common import POOL_Z,BASIN,ZODIAC,HOURS
import lookdev
G=9.80665
prng=random.Random(17839);U=prng.uniform
files=[]
flight=[]
clock=None
def driver(fcurve,formula,bind=False):
    d=fcurve.driver;d.type='SCRIPTED'
    if bind:
        for key,dest in [('m','manual_seconds'),('b','start_seconds'),('r','clock_rate'),('w','noon_seconds')]:
            v=d.variables.new();v.name=key;v.type='SINGLE_PROP'
            v.targets[0].id=clock;v.targets[0].data_path='["'+dest+'"]'
    d.expression=formula
    if not d.is_simple_expression:raise RuntimeError('Unsafe/unportable expression '+formula)
    return d
def ctrl():
    global clock
    g.group('W00　水力钟 · 总控与十二时辰')
    o=bpy.data.objects.new('水力钟 · 读取此处自定义属性',None)
    g.col.objects.link(o);o.empty_display_type='CIRCLE';o.empty_display_size=.54;o.location=(0,-24,.43);o.show_name=False
    for key,value,lo,hi,desc in (
        ('start_seconds',43150.0,0.,86399.999,'首帧时刻，单位为本地午夜后秒数。默认 11:59:10，正午在第 1201 帧'),
        ('clock_rate',1.0,0.,3600.,'时钟速度。1 为实秒，1440 表示一分钟演示一昼夜'),
        ('manual_seconds',-1.,-1.,86399.999,'-1 随时间轴。手动预览输入当地午夜后的秒数，如 43203 齐喷，0 鼠，3601 牛，21600 兔'),
        ('noon_seconds',60.,1.,3599.,'正午齐喷的演示时长，持续秒数按观赏设定，史料未给出精确值')):
        o[key]=value;o.id_properties_ui(key).update(min=lo,max=hi,default=value,description=desc)
    o['单位']='m, s, 24 fps'
    o['对照']='、'.join(h+n for h,n in zip(HOURS,ZODIAC))
    clock=o
    return o
def set_gate(ob,tree,i):
    mod=ob.modifiers.new('时辰阀 · 喷流前锋与断流尾端','NODES');mod.node_group=tree
    keys=[sk.identifier for sk in tree.interface.items_tree if sk.item_type=='SOCKET' and sk.in_out=='INPUT']
    # For 23:00-01:00 Zi spans the midnight wrap. Extra noon window overrides only non-duty jets.
    now='(m if m>=0 else b+(frame-1)*r/24)'
    age=f'fmod({now}+{90000-i*7200},86400)'
    burst=f'fmod({now}+43200,86400)'
    for sk,expression in zip(keys[1:3],(f'{age} if {age}<7202 else {burst}',f'{age}-7200 if {age}<7202 else {burst}-w')):
        dest=getattr(mod.properties.inputs,sk)
        dest.value=0.0
        driver(dest.driver_add('value'),expression,True)
    ob['生肖']=ZODIAC[i];ob['地支']=HOURS[i];ob['日常起时']=(23+i*2)%24
    return mod
def attr(me,name,values,vec=False):
    data=np.ascontiguousarray(values,dtype=np.float32)
    v=me.attributes.new(name,'FLOAT_VECTOR' if vec else 'FLOAT','POINT')
    v.data.foreach_set('vector' if vec else 'value',data.reshape(-1))
def objmesh(name,pos,faces,ma=None,smooth=True,center=(0,0,0)):
    me=bpy.data.meshes.new(name)
    xyz=np.ascontiguousarray(pos,dtype='f')
    xyz=xyz-np.array(center,dtype='f')
    me.vertices.add(len(xyz));me.vertices.foreach_set('co',xyz.reshape(-1))
    if len(faces):
        sizes=np.fromiter((len(f) for f in faces),dtype=np.int32,count=len(faces))
        loops=np.fromiter((v for f in faces for v in f),dtype=np.int32,count=int(sizes.sum()))
        me.loops.add(len(loops));me.loops.foreach_set('vertex_index',loops)
        me.polygons.add(len(sizes));me.polygons.foreach_set('loop_start',np.cumsum(sizes,dtype=np.int32)-sizes)
        me.polygons.foreach_set('use_smooth',np.full(len(sizes),smooth,dtype=bool))
    if ma is not None:me.materials.append(g.mats[ma])
    me.update();ob=bpy.data.objects.new(name,me);g.col.objects.link(ob);ob.location=center
    return ob
def mode(o,name,delta,formula):
    if o.data.shape_keys is None:o.shape_key_add(name='平衡',from_mix=False)
    key=o.shape_key_add(name=name,from_mix=False)
    orig=np.empty(3*len(o.data.vertices),dtype='f')
    o.data.vertices.foreach_get('co',orig)
    key.data.foreach_set('co',orig+np.ascontiguousarray(delta,dtype='f').reshape(-1))
    key.slider_min=-1.;key.slider_max=1.
    driver(key.driver_add('value'),formula)
    return key
class Geo:
    def __init__(self,nm,gated):
        tr=bpy.data.node_groups.new(nm,'GeometryNodeTree');self.tr=tr;tr.is_modifier=True
        tr.interface.new_socket(name='几何',in_out='INPUT',socket_type='NodeSocketGeometry')
        if gated:
            for n in ('前锋已行秒数','尾端已行秒数'):
                t=tr.interface.new_socket(name=n,in_out='INPUT',socket_type='NodeSocketFloat')
                t.min_value=-100000.;t.max_value=100000.;t.default_value=0
        tr.interface.new_socket(name='几何',in_out='OUTPUT',socket_type='NodeSocketGeometry')
        self.new=tr.nodes.new; self.link=tr.links.new
        self.input=self.nd('NodeGroupInput',-1260,680);self.out=self.nd('NodeGroupOutput',1320,540)
    def nd(self,n,x,y,**kwargs):
        k=self.new(n);k.location=(x,y)
        for j,v in kwargs.items():setattr(k,j,v)
        return k
    def put(self,v,s):
        if hasattr(v,'node'):self.link(v,s)
        else:s.default_value=v
    def read(self,name,x,y,typ='FLOAT'):
        k=self.nd('GeometryNodeInputNamedAttribute',x,y,data_type=typ);k.inputs['Name'].default_value=name
        return k.outputs[0]
    def fn(self,op,a,b,x,y):
        k=self.nd('ShaderNodeMath',x,y,operation=op)
        self.put(a,k.inputs[0]);self.put(b,k.inputs[1]);return k.outputs[0]
    def vv(self,op,a,b,x,y):
        k=self.nd('ShaderNodeVectorMath',x,y,operation=op)
        self.put(a,k.inputs[0]);self.put(b,k.inputs['Scale'] if op=='SCALE' else k.inputs[1]);return k.outputs[0]
    def cut(self,src,age,x,y):
        h=self.fn('GREATER_THAN',age,self.input.outputs[1],x,y)
        t=self.fn('LESS_THAN',age,self.input.outputs[2],x,y-203)
        pred=self.fn('MAXIMUM',h,t,x+188,y-61)
        d=self.nd('GeometryNodeDeleteGeometry',x+384,y+106,domain='POINT')
        self.link(src,d.inputs[0]);self.link(pred,d.inputs[1])
        return d.outputs[0]
def setup_jet_mask():
    N=Geo('水钟阀 · 按实时时差放行水束',True)
    p=N.read('飞行秒',-913,333)
    cut=N.cut(N.input.outputs[0],p,-627,381);N.link(cut,N.out.inputs[0])
    N.out.location=(76,511)
    return N.tr
def spray_network(gated,m):
    N=Geo(('分时' if gated else '常流')+' · 水珠抛射与落点飞沫 '+str(m),gated)
    tm=N.nd('GeometryNodeInputSceneTime',-1728,-74).outputs['Seconds']
    dur=N.read('寿命',-1728,-279)
    seed=N.read('偏移',-1707,-471)
    p=N.fn('DIVIDE',tm,dur,-1420,-65);p=N.fn('ADD',p,seed,-1234,-98)
    p=N.fn('FRACT',p,0,-1041,-116)
    pp=N.fn('MULTIPLY',p,p,-820,-381)
    V1=N.read('线速项',-1090,-639,'FLOAT_VECTOR')
    V2=N.read('重力项',-1097,-916,'FLOAT_VECTOR')
    a=N.vv('SCALE',V1,p,-566,-349);b=N.vv('SCALE',V2,pp,-548,-531)
    off=N.vv('ADD',a,b,-319,-292)
    # instance scale is stored per particle. Path id is fixed while positions change.
    rad=N.read('粒径',-869,-1075,'FLOAT_VECTOR')
    p0=N.fn('MULTIPLY',p,math.pi,-525,-868)
    rad=N.vv('SCALE',rad,N.fn('POWER',N.fn('SINE',p0,0,-277,-774),.341,-76,-774),178,-648)
    geo=N.input.outputs[0]
    if gated:
        t0=N.read('离口时差',-1100,229)
        age=N.fn('ADD',N.fn('MULTIPLY',p,dur,-870,143),t0,-659,214)
        geo=N.cut(geo,age,-442,389)
    move=N.nd('GeometryNodeSetPosition',193,539)
    N.link(geo,move.inputs[0]);N.link(off,move.inputs['Offset'])
    sphere=N.nd('GeometryNodeMeshIcoSphere',103,106);sphere.inputs['Radius'].default_value=1.;sphere.inputs['Subdivisions'].default_value=1
    smooth=N.nd('GeometryNodeSetShadeSmooth',322,133);N.link(sphere.outputs[0],smooth.inputs[0])
    mat=N.nd('GeometryNodeSetMaterial',532,146);mat.inputs['Material'].default_value=g.mats[m];N.link(smooth.outputs[0],mat.inputs[0])
    slope=N.vv('ADD',V1,N.vv('SCALE',V2,N.fn('MULTIPLY',p,2.,-317,-1185),-71,-1105),202,-1039)
    align=N.nd('FunctionNodeAlignRotationToVector',558,-379,axis='Z');N.link(slope,align.inputs['Vector'])
    inst=N.nd('GeometryNodeInstanceOnPoints',867,536)
    N.link(move.outputs[0],inst.inputs['Points']);N.link(mat.outputs[0],inst.inputs['Instance'])
    N.link(align.outputs[0],inst.inputs['Rotation']);N.link(rad,inst.inputs['Scale'])
    N.link(inst.outputs[0],N.out.inputs[0])
    return N.tr
class Drops:
    def __init__(self):self.p=[];self.d=[];self.v=[];self.r=[];self.a=[];self.phase=[];self.gravity=[]
    def add(self,x,v,life,r,stretch=1.71,age=0.,gravity=G):
        self.p.append(x);self.d.append(life);self.v.append(V(v)*life);self.r.append((r,r,r*stretch))
        self.a.append(age);self.phase.append(prng.random());self.gravity.append((0.,0.,-.5*gravity*life*life))
    def splash(self,x,n,spread=1,h=.26,r=.009,age=0.,foot=0.):
        for i in range(n):
            a=U(0,tau);d=U(.017,spread);w=U(0,1)**1.82
            z=sqrt(2.*G*h*(.018+.982*w));v=V((d*cos(a),d*sin(a),z))
            p=V(x)+V((U(-foot,foot),U(-foot,foot),U(.0,.028)))
            self.add(p,v,z*2/G*U(.891,1.091),r*U(.364,1.39),U(1.2,2.41),age)
    def emit(self,n,ng,gate=None):
        if not self.p:return None
        center=tuple(self.p[0])
        o=objmesh(n,self.p,[],center=center);me=o.data
        for key,values,vector in [('寿命',self.d,False),('线速项',self.v,True),('粒径',self.r,True),('离口时差',self.a,False),('重力项',self.gravity,True),('偏移',self.phase,False)]:
            attr(me,key,values,vector)
        if gate is None:
            mod=o.modifiers.new('弹道水珠','NODES');mod.node_group=ng
        else:set_gate(o,ng,gate)
        o['粒子数']=len(self.p)
        return o

class Threads:
    """Watertight variable-section streams. Pairs of phase quadratures advect the
    irregular cross-section along the trajectory, without translating or panning a texture."""
    def __init__(self):
        self.pos=[];self.faces=[];self.mods=[[],[],[],[]];self.materials=[];self.age=[];self.k=0
    def add(self,path,rad,ma,n=8,tt=None,fluct=.5,flat=1.,guide=(0,0,1),wave=4.):
        P=np.asarray(path,dtype=np.float32);L=len(P)
        t=np.linspace(0.,1.,L,dtype=np.float32)[:,None]
        r=np.broadcast_to(np.array(rad,dtype=np.float32).reshape(-1,1),(L,1))
        S=np.gradient(P,axis=0)
        S/=np.maximum(1e-7,np.linalg.norm(S,axis=1,keepdims=True))
        normal=np.array(guide,dtype=np.float32)
        if abs(np.dot(S[0],normal))>.968:normal=np.array((1,0,0),dtype='f')
        E=np.cross(normal,S);E/=np.maximum(np.linalg.norm(E,axis=1,keepdims=True),1e-7)
        F=np.cross(S,E)
        angles=np.arange(n)[None,:,None]*tau/n
        a=np.cos(angles);b=np.sin(angles)
        u=U(-pi,pi);v=U(-pi,pi)
        q1=t*tau*wave+u;q2=t*tau*wave*2.12+v
        cross=(a*E[:,None,:]*flat+b*F[:,None,:])*r[:,None,:]
        loss=fluct*(.14+.86*t)
        shape=1.+(.084*np.cos(3*angles+q1[:,None,:])+.115*np.sin(2*angles-q2[:,None,:]))*loss[:,None,:]
        raw=P[:,None,:]+shape*cross
        self.pos.append(raw.reshape(-1,3))
        for j in range(4):
            ph=q1 if j<2 else q2
            if j%2:ph=ph+pi*.5
            amp=loss*(.47 if j<2 else .277)
            # No oscillation at mouth. The pressure wave is phase-shifted down the stream.
            amp*=np.minimum(1,t*18)
            shift=(r*amp)*(E*np.cos(ph)*.846+F*np.sin(ph)*.613)
            pulsate=amp[:,None,:]*cross*np.sin(ph[:,None,:]+angles*2)*.738
            delta=(shift[:,None,:]+pulsate)
            self.mods[j].append(delta.reshape(-1,3))
        if tt is not None:self.age.extend(np.repeat(tt,n).tolist())
        k=self.k;start=len(self.faces)
        for i in range(L-1):
            row=k+i*n
            for j in range(n):
                a=row+j;b=row+(j+1)%n;self.faces.append((a,b,b+n,a+n))
        self.faces.append(tuple(range(k+n-1,k-1,-1)))
        self.faces.append(tuple(range(k+n*(L-1),k+n*L)))
        self.materials.extend([ma]*(len(self.faces)-start))
        self.k+=L*n
    def finish(self,nm,center=None,ng=None,gate=None,speed=1.):
        if not self.pos:return None
        if center is None:center=tuple(self.pos[0][0])
        geo=objmesh(nm,np.concatenate(self.pos),self.faces,None,True,center)
        tab={}
        for j,m in enumerate(sorted(set(self.materials))):geo.data.materials.append(g.mats[m]);tab[m]=j
        geo.data.polygons.foreach_set('material_index',np.array([tab[x] for x in self.materials],dtype='i'))
        omega=U(.726,1.083)*speed
        for j in range(4):
            formula=('sin' if j%2 else 'cos')+'(-frame*%.8f)'%(omega*(1 if j<2 else 2.12237))
            mode(geo,['行波甲 · 余弦','行波甲 · 正弦','破纹乙 · 余弦','破纹乙 · 正弦'][j],np.concatenate(self.mods[j]),formula)
        if self.age:attr(geo.data,'飞行秒',self.age)
        if gate is not None:set_gate(geo,ng,gate)
        return geo
def arcpath(a,b,h,t):return V(a).lerp(V(b),t)+V((0,0,4*h*t*(1-t)))
def zodiac(mouths,gate,sprayng):
    for z in g.seats:
        name=z['name'];i=z['idx'];j=z['place'];side=z['side']
        g.group('W%02d　%s%s · 射流与飞沫'%(i+1,HOURS[i],name))
        a=V(mouths[name]);b=V(BASIN)
        b+=V((side*(.115+.068*j),.379-j*.145,-.006))
        d=b-a;w=V((d.x,d.y,0));D=w.length;H=w.normalized();E=V((-H.y,H.x,0));K=V((0,0,1))
        life=1.024+.037*(D-9.66)+.017*sin(i*2.72)+.011*j
        h=G*life*life/8.
        v=d/life+K*(G*life/2)
        r=U(.0142,.0158)
        flight.append({'name':name,'index':i,'p':tuple(a),'q':tuple(b),'duration':life,'speed':v.length,'launch':tuple(v),'head':v.length_squared/(2*G),'bore':2*r,'range':D})
        ob=Threads();drops=Drops()
        # A core, shorter parent, and braiding outer threads. Their trajectories separate gradually.
        def centre(s):
            return a+d*s+K*(4*h*s*(1-s))
        def wob(s):
            return E*(.011*sin(34*s+i)+.006*cos(93*s-.68*i))*s+K*.009*s*sin(s*38-i)
        last=None
        for strand in range(10):
            if strand==0:
                v0=0.;v1=1.002;radius=r;steps=201
            elif strand<3:
                v0=U(.132,.34);v1=U(.67,1.001);radius=r*U(.197,.367);steps=101
            else:
                v0=U(.28,.84);v1=min(1.,v0+U(.052,.289));radius=U(.0012,.0046);steps=48
            as1=U(0,tau);as2=U(-pi,pi);dr=U(-.079,.079)*(.78 if strand<3 else 1.25)
            samples=np.linspace(v0,v1,steps)
            P=[];rad=[]
            for l,t in enumerate(samples):
                t=float(t);u=(t-v0)/(v1-v0)
                pos=centre(t)+wob(t)
                fac=1+(.067*sin(t*198+i*1.32)+.048*sin(t*324+as2))*(.263+1.663*t)
                if strand:
                    pos+=(E*(.011*sin(t*73+as1)+dr*(t-v0))+K*(dr*sin(pi*u)+.014*cos(as1+t*38)))*min(u*10,1)
                    fac*=max(.131,sin(pi*u)**.617)
                else:
                    fac*=.97-.293*t**2
                P.append(pos);rad.append(radius*fac)
            ob.add(P,rad,g.jet if strand<4 else g.lace,11 if strand==0 else 5,samples*life,1.51 if not strand else 1.9,wave=4.68 if strand==0 else 3.741)
        for k in range(372):
            t=U(.173,.941);v1=v-K*(G*t*life);r0=U(.00217,.00835)
            p0=centre(t)+wob(t)+E*U(-.011,.011)
            vv=v1+E*U(-.684,.684)*t+K*U(-.992,.563)*t
            dur=min((1-t)*life,U(.061,.342))
            drops.add(p0,vv,dur,r0,U(1.188,3.927),t*life)
        drops.splash(b,125,1.423,.337,.0107,life,.142)
        drops.splash(b+V((0,0,.028)),51,.729,.084,.0083,life,.103)
        nm='%s%s'%(HOURS[i],name)
        geo=ob.finish(nm+' · 口内至承水盂',a,gate,i,1.188)
        geo['出口速度 m/s']=round(v.length,4);geo['飞行时间 s']=life
        geo['水头 m']=v.length_squared/(2*G);geo['起点']=list(a);geo['落点']=list(b)
        drops.emit(nm+' · 断丝与落水珠',sprayng,i)
def surface(f):
    g.group('W14　池水 · 叠加行波与实心水体')
    # Closed basin follows each bend of the stone curb. Graded density is greatest near the two impacts.
    right=f.poolplan()+[(9.812,-23.46),(2.52,-18.95),(2.514,-17.79)]
    X=216;Y=175
    y=np.linspace(right[0][1]+.003,right[-1][1]-.009,Y);x=np.linspace(-1.,1.,X)
    width=np.interp(y,[pt[1] for pt in right],[pt[0] for pt in right])+.014
    xx=width[:,None]*x[None,:];yy=y[:,None]*np.ones_like(xx)
    dist=np.hypot(xx,yy-BASIN[1]);shell=np.sqrt((xx*.71)**2+(yy+20.76)**2)
    z0=POOL_Z+.0025*np.cos(7.31*xx+1.163*yy)
    layer=np.stack((xx,yy,z0),axis=-1).reshape(-1,3)
    fs=[];n=Y*X
    for j in range(Y-1):
        for i in range(X-1):
            k=j*X+i;fs.append((k,k+1,k+X+1,k+X))
    rim=list(range(X))+[i*X+X-1 for i in range(1,Y)]+list(range(n-2,n-X-1,-1))+list(range(n-2*X,0,-X))
    lower=layer[rim,:].copy();lower[:,2]=-.485
    for i,q in enumerate(rim):
        k=(i+1)%len(rim);fs.append((q,n+i,n+k,rim[k]))
    fs.append(tuple(range(n+len(rim)-1,n-1,-1)))
    o=objmesh('池体 · 真实水深与双落点波场',np.concatenate([layer,lower]),fs,g.pond,True,(0,-24,.13))
    o['水位 m']=POOL_Z;o['石底 m']=-.355
    for i,(ps,w,amp) in enumerate([
       (dist*11.01+.276*np.cos(1.57*xx+2.16*yy),.432,.0248*np.exp(-.397*dist)),
       (shell*11.43+.5*np.sin(1.22*xx-.814*yy),.497,.0347*np.exp(-.508*shell)),
       (xx*3.9+yy*4.789+.743*np.cos(yy),.235,.0041),
       (xx*5.921-yy*3.31+.625*np.sin(xx*1.652),.329,.00381),
       (dist*15.77+.741*np.cos(5.18*xx),.566,.00881*np.exp(-.77*dist))]):
        for j in range(2):
            d=np.zeros((n+len(rim),3),dtype='f')
            d[:n,2]=(amp*np.cos(ps-j*pi*.5)).ravel()
            mode(o,'波纹%02d · '%(i+1)+('余弦' if j==0 else '正弦'),d,('cos' if j==0 else 'sin')+'(frame*%.6f)'%w)
    return o

def filling_dish():
    """Moving free surface in the bronze collector, normals matched to the lower lip."""
    x,y,z=BASIN
    n=96;steps=24;verts=[(x,y,1.247)];faces=[]
    for j in range(1,steps+1):
        rad=.841*j/steps
        for k in range(n):
            a=tau*k/n
            p=1.249+(.0019*sin(13*a)+.0015*cos(21*a))*(j/steps)**2
            verts.append((x+rad*cos(a),y+rad*sin(a),p))
        b=1+n*(j-1)
        for k in range(n):
            q=(k+1)%n
            if j==1:faces.append((0,b+k,b+q))
            else:faces.append((b+k-n,b+k,b+q,b+q-n))
    b=len(verts)
    for k in range(n):
        a=tau*k/n
        verts.append((x+.589*cos(a),y+.589*sin(a),1.044))
        q=(k+1)%n
        faces.append((b+k,b+q,b-n+q,b-n+k))
    faces.append(tuple(range(b+n-1,b-1,-1)))
    p=np.asarray(verts,dtype='f')
    o=objmesh('铜盂内水 · 涌泉与邻域行波',p,faces,g.water,True,(x,y,1.245))
    r0=np.hypot(p[:b,0]-x,p[:b,1]-y)
    amp=(.0191*np.exp(-1.153*r0))*(1-.428*r0**2)
    for j,(dx,dy,w,spd) in enumerate([(.131,.106,29.,.848),(-.189,-.254,34.,.783),(.239,-.081,55.,1.247)]):
        d=np.hypot(p[:b,0]-x-dx,p[:b,1]-y-dy)
        for k in range(2):
            t=np.zeros_like(p)
            t[:b,2]=amp*np.cos(d*w+k*pi/2)*(.91-.151*j)
            mode(o,'盂内扰动 %d-%d'%(j+1,k),t,('cos' if not k else 'sin')+'(-frame*%.7f)'%spd)
    return o
def lace_curtain(p,th):
    """Weir flow from the upper bowl. Adjacent narrow teeth merge upstream, scatter after falling."""
    rng=random.Random(18801)
    for j in range(59):
        a=pi+U(-1.487,1.487)
        along=V((cos(a),-sin(a),0))
        A=V((.751*sin(a),-18.45+.665*cos(a),3.604))
        B=V((1.087*sin(a),-18.731+.828*cos(a),2.12))
        H=U(.365,.433);life=sqrt(8*H/G)
        L=U(.174,.891);rr=U(.0031,.0152)
        q=[];rad=[]
        for n in range(23):
            v=n/22;t=L*(1-(1-v)**1.17)
            P=arcpath(A,B,H,t)+along*t*U(-.009,.009)
            q.append(P)
            pinch=max(.042,1-v**5.5)**.824
            rad.append(rr*(1.21-.823*v)*(.986+.23*cos(t*51+j)+.169*sin(t*73-j))*pinch)
        th.add(q,rad,g.film,7,fluct=1.943,flat=U(1.83,2.817),guide=(0,1,0),wave=2.879)
        # Beads continue from each thinning perimeter rather than ending at an unbroken circular section.
        saved=prng.getstate()
        for k in range(13):
            t=L*rng.uniform(.913,1)
            pt=arcpath(A,B,H,t)+along*rng.uniform(-.008,.008)
            vel=(B-A+V((0,0,4*H*(1-2*t))))/life
            vel+=V((rng.uniform(-.074,.074),rng.uniform(-.068,.068),rng.uniform(-.083,.079)))
            p.add(pt,vel,life*(1-t),min(.0071,rr*rng.uniform(.421,.939)),rng.uniform(1.963,4.815))
        prng.setstate(saved)
        for l in range(16):
            t=U(.052,.923)
            seed=arcpath(A,B,H,t)+along*U(-.019,.019)
            vel=(B-A+V((0,0,4*H*(1-2*t))))/life
            vel+=V((U(-.377,.291),U(-.292,.217),U(-.081,.119)))
            p.add(seed,vel,life*(1-t),U(.0018,.0089),U(1.413,3.741))

def catch(f,spray):
    # Mirror of water held inside the shell. Numerically intersect the level plane with every lobe.
    g.group('W15　双鱼跌水 · 出水、接钵、蚌池')
    rings=[[],[],[]];count=198;level=2.127
    for i in range(count):
        a=tau*i/count;low=0.;high=1.
        for k in range(18):
            t=(low+high)*.5
            if f.clam(a,t)[2]>level:high=t
            else:low=t
        x,y,z=f.clam(a,low)
        rings[0].append((x*.4,f.SY+(y-f.SY)*.4,f.SZ+.013))
        rings[1].append((x,y,z-.025))
        rings[2].append((x,y,z+.011))
    g.skin(rings,g.water,True,True,False,True)
    g.flush('石蚌腹水',0,(0,f.SY,1.75))
    th=Threads();p=Drops();fine=Drops()
    # Feeder jet from the ringed throat. Keep the start slightly inside the aperture.
    a=V((0,-18.389,4.294));b=V((0,-18.685,3.579))
    for j in range(4):
        pts=[arcpath(a,b,.163,float(t))+V((j*.017*sin(11*t),j*.017*cos(t*7),0)) for t in np.linspace(0,1,31)]
        th.add(pts,.062 if j==0 else .027,g.film,10,fluct=.812,wave=1.33)
    p.splash(b,109,.806,.119,.009,foot=.094)
    # Momentum of the short feeder produces a crown between its outlet and the bowl lip.
    state=prng.getstate();prng.seed(36137)
    for j in range(27):
        a=U(-pi,pi);r=U(.157,.508);t0=U(.064,.13)
        A=V((cos(a)*t0,-18.663+sin(a)*t0,3.608))
        B=V((cos(a)*r,-18.609+sin(a)*r,3.594))
        h=U(.021,.118)
        pts=[arcpath(A,B,h,t) for t in np.linspace(0,1,19)]
        rr=U(.004,.0125);th.add(pts,rr*np.linspace(1.25,.532,19),g.lace,5,fluct=1.836,wave=1.828)
    p.splash(V((0,-18.646,3.617)),221,1.23,.154,.007,foot=.146)
    prng.setstate(state)
    lace_curtain(p,th)
    for j in range(33):
        a=pi+U(-1.437,1.437)
        P=V((.766*sin(a),-18.453+.661*cos(a),3.589))
        Q=V((.989*sin(a),-18.759+.787*cos(a),2.117))
        steps=29
        rad=U(.0041,.0196)
        pts=[arcpath(P,Q,.423,float(t))+V((sin(13*t+j)*.015*t,0,0)) for t in np.linspace(0,1,steps)]
        th.add(pts,[rad*(1.23-.784*t)*(1.+.147*sin(58*t+j)+.074*sin(37*t-j)) for t in np.linspace(0,1,steps)],g.film if j%5 else g.jet,8,fluct=1.938,flat=U(1.19,2.53),guide=(0,1,0),wave=3.614)
        p.splash(Q,8,.452,.089,.0068,foot=.028)
    th.finish('水眼 · 上钵溢水',speed=1.212)
    fall=Threads()
    for j in range(68):
        # Sheet rolls over the lower scallops; it narrows under acceleration.
        a=pi+U(-.506,.506)
        lip=V(f.clam(a,1.))
        A=lip.copy();A.z=max(2.141,A.z+.017);A.y+=.137
        B=V((A.x*1.281+U(-.185,.174),-21.33+U(-.405,.313),POOL_Z-.018))
        r=U(.0087,.03101)
        path=[];rad=[]
        for t in np.linspace(0,1,39):
            z=arcpath(A,B,.571,float(t))
            z.y+=.054*sin(9*t+j)*t
            z.x+=.047*sin(11*t+j)*t
            path.append(z)
            rad.append(r*(1.237-.734*t)*(.914+.254*sin(28*t+j)+.081*cos(61*t-j)))
        fall.add(path,rad,g.film if j%8 else g.lace,6,fluct=1.73,flat=U(1.063,2.121),guide=(0,1,0),wave=2.871)
        p.splash(B+V((0,0,.024)),13,1.263,.239,.0126,foot=.107)
        for k in range(13):
            t=U(.105,.869)
            v=(B-A+V((0,0,.571*4*(1.-2*t))))/sqrt(8*.571/G)
            v+=V((U(-.431,.46),U(-.434,.421),.314))
            p.add(arcpath(A,B,.571,t),v,.6*(1.-t),U(.004,.015),U(1.864,3.453))
    fall.finish('蚌缘 · 珠帘与破碎跌水',speed=1.38)
    x,y,z=BASIN
    filling_dish()
    bowl=Threads()
    for i in range(91):
        a=U(0,tau);r=U(.902,1.108)
        A=V((.808*cos(a),y+.808*sin(a),1.244))
        B=V((r*cos(a),y+r*sin(a),POOL_Z-.019))
        pts=[arcpath(A,B,.343,float(t))+V((.041*t*sin(t*8+i),.016*cos(t*7+i),0)) for t in np.linspace(0.,1.,24)]
        rr=U(.0034,.0121)
        bowl.add(pts,[rr*(1.45-.831*k/23) for k in range(24)],g.jet,6,fluct=1.66,flat=1.312,wave=2.451)
        p.splash(B+V((0,0,.029)),7,.822,.146,.009,foot=.058)
    for j in range(16):
        a=U(0,tau);r=U(.251,.746)
        A=V((.223*cos(a),y+.223*sin(a),1.243));B=V((r*cos(a),y+r*sin(a),1.225))
        h=U(.034,.128)
        pts=[arcpath(A,B,h,float(t)) for t in np.linspace(0.,1.,15)]
        bowl.add(pts,U(.0021,.0071),g.jet,5,fluct=1.988,wave=2.076)
    bowl.finish('壶式铜盂 · 溢落的液丝与溅水',speed=1.472)
    p.splash(V(BASIN),318,1.392,.379,.0101,foot=.443)
    p.splash(V((.0,-28.74,1.257)),273,1.046,.079,.00897,foot=.529)
    p.emit('跌水与承露盂 · 珠沫',spray)
    # Coarse mist is real geometry. Soft haze is a second, locally confined scattering medium.
    for pos,h,r in [(V(BASIN),.817,.43),(V((0,-21.208,.27)),.934,.72)]:
        for j in range(237):
            q=pos+V((U(-r,r),U(-.41,.41),U(.04,.494)))
            fine.add(q,(U(-.41,.73),U(-.45,.21),U(-.14,.55)),U(.554,1.174),U(.0016,.0063),1.11,gravity=1.306)
    fine.emit('落点 · 微细水雾',spray)
    mist()
def mist():
    mat=bpy.data.materials.new('06h　撞击水雾 · 局部输运')
    if not mat.node_tree:mat.use_nodes=True
    mat.diffuse_color=(.65,.79,.852,.065)
    mat.node_tree.nodes.clear();N=lookdev.Nodes(mat.node_tree)
    co=N.nd('TexCoord',-1080,200)
    p=N.vv(co.outputs['Generated'],(.5,.5,.5),-893,310,'SUBTRACT')
    length=N.nd('VectorMath',-641,391);length.operation='LENGTH';N.link(p,length.inputs[0])
    n=N.noise(co.outputs['Generated'],3.2,3,-604,-23,.61,.134,'frame*.0138')
    rad=N.mapped(length.outputs['Value'],1.,0.,-407,452,(.082,.499))
    D=N.fn('MULTIPLY',rad,n,-127,267);D=N.fn('MULTIPLY',D,.31,76,271)
    v=N.nd('VolumeScatter',296,295);N.link(D,v.inputs['Density']);v.inputs[0].default_value=(.811,.889,.968,1);v.inputs['Anisotropy'].default_value=.379
    o=N.nd('OutputMaterial',544,356);N.link(v.outputs[0],o.inputs['Volume'])
    g.mats.append(mat);k=len(g.mats)-1
    for i,(x,y,z,u,v,w) in enumerate(((0,-28.712,1.501,1.194,1.104,.864),(0,-21.042,.714,1.761,1.016,.947))):
        g.orb(x,y,z,u,v,w,k,20,12);obj=g.flush(('铜盂' if not i else '蚌下')+' · 局部散射空气',0,(x,y,z))
        obj.display_type='WIRE';obj.visible_shadow=False
def stairs(f,spray):
    g.group('W16　阶边叠水与承水钵')
    bowl=Threads();p=Drops()
    for j,(pos,r) in enumerate(f.sources):
        a=V(pos);b=a+V((U(-.091,.076),U(-.137,.06),0))
        h=U(.1935,.342)
        pts=[arcpath(a,b,h,float(t))+V((.013*sin(t*6+j),.009*cos(t*7+j),0)) for t in np.linspace(0,1,21)]
        bowl.add(pts,np.linspace(.021,.0096,21),g.jet,7,fluct=1.88,guide=(1,0,0),wave=2.391)
        p.splash(a+V((0,0,.026)),21,.791,.28,.0062,foot=.088)
    for (x,rx),(y,ry) in f.outlets:
        a=V(x);b=V(y)
        N=(b-a);N.z=0;N.normalize()
        a+=N*rx*.751;b-=N*ry*.327
        h=max(.045,(a.z-b.z)*.197)
        side=V((N.y,-N.x,0))
        for j in range(2):
            path=[arcpath(a,b,h,float(t))+side*((j-.5)*.019+.014*sin(t*9+j)) for t in np.linspace(0,1,16)]
            bowl.add(path,.0195 if j==0 else .009,g.jet,6,fluct=1.571,flat=1.147,wave=1.491)
        p.splash(b,12,.687,.084,.0065,foot=.063)
    bowl.finish('双阶 · 小喷泉与逐级跌水',speed=1.19)
    p.emit('阶岸 · 细珠',spray)
def build(g,f,mouths):
    flight.clear();g.frame();lookdev.new_water()
    g.s.render.fps=24;g.s.render.fps_base=1;g.s.frame_start=1;g.s.frame_end=g.LAST
    ctrl();spray=spray_network(False,g.drop);gate=setup_jet_mask();ptgate=spray_network(True,g.drop)
    zodiac(mouths,gate,ptgate)
    surface(f);catch(f,spray);stairs(f,spray)
    (g.W/'water'/'flight.json').write_text(json.dumps(flight,indent=2,ensure_ascii=False),encoding='utf-8')
    g.s.frame_set(1)
    return clock
