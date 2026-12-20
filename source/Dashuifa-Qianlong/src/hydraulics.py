"""Native shape waves and scene-time droplets. No callbacks or autorun.
Lengths are in metres. Point attributes describe the physical trajectory, in seconds.
"""
import bpy,math,random
import numpy as np
from math import sin,cos,pi,tau,sqrt
from mathutils import Vector as V
import common as g
G=9.80665
prng=random.Random(1786);U=prng.uniform
def driver(fcurve,formula):
    d=fcurve.driver;d.type='SCRIPTED';d.expression=formula
    if not d.is_simple_expression:raise RuntimeError(formula)
    return d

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
    def __init__(self,nm):
        tr=bpy.data.node_groups.new(nm,'GeometryNodeTree');self.tr=tr;tr.is_modifier=True
        tr.interface.new_socket(name='几何',in_out='INPUT',socket_type='NodeSocketGeometry')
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
def spray_network(m):
    N=Geo('大水法 · 水珠抛射与落点飞沫 '+str(m))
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
    def emit(self,n,ng):
        if not self.p:return None
        center=tuple(self.p[0])
        o=objmesh(n,self.p,[],center=center);me=o.data
        for key,values,vector in [('寿命',self.d,False),('线速项',self.v,True),('粒径',self.r,True),('离口时差',self.a,False),('重力项',self.gravity,True),('偏移',self.phase,False)]:
            attr(me,key,values,vector)
        mod=o.modifiers.new('弹道水珠','NODES');mod.node_group=ng
        o['粒子数']=len(self.p)
        return o

class Threads:
    """Watertight variable-section streams. Pairs of phase quadratures advect the
    irregular cross-section along the trajectory, without translating or panning a texture."""
    def __init__(self):
        self.pos=[];self.faces=[];self.mods=[[],[],[],[]];self.materials=[];self.age=[];self.k=0
    def add(self,path,rad,ma,n=8,tt=None,fluct=.5,flat=1.,guide=(0,0,1),wave=4.,surface=False):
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
        if surface:
            # Start with a clean mouth. Develop a corrugated envelope, then
            # allow the faster shoulder stream to pull short filaments loose.
            env=np.minimum(1.,t*4.4)**.83*(.464+.536*t)
            qi=2.*pi*t*(3.59*wave)+.68*np.cos(21.7*t+v)+u
            ridges=.078*np.sin(angles*4+qi[:,None,:])+.087*np.cos(angles*3-qi[:,None,:]*1.551)
            shape=shape+env[:,None,:]*ridges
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
            if surface and j>=2:
                wavelet=qi+j%2*pi*.5
                twist=.142*E*np.sin(wavelet)+.124*F*np.cos(wavelet)
                ripple=.178*np.sin(angles+wavelet[:,None,:])+.096*np.sin(wavelet[:,None,:]-angles*3.)
                delta+=env[:,None,:]*((r*twist)[:,None,:]+ripple*cross)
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
    def finish(self,nm,center=None,speed=1.):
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
        return geo
def arcpath(a,b,h,t):return V(a).lerp(V(b),t)+V((0,0,4*h*t*(1-t)))
