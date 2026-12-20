import bpy,numpy as np,math,random
from math import sin,cos,tau,pi
from mathutils import Vector as V
class Graph:
    def __init__(self,t,x=-1200,y=700):
        self.t=t;self.x=x;self.y=y;self.i=0
    def node(self,n,label=''):
        nd=self.t.nodes.new(n if n.startswith(('Compositor','NodeGroup'))else 'ShaderNode'+n)
        nd.location=(self.x+202*(self.i%6),self.y-315*(self.i//6));self.i+=1;nd.label=label
        return nd
    def set(self,n,v):
        for link in list(n.links):self.t.links.remove(link)
        if hasattr(v,'bl_idname'):self.t.links.new(v,n)
        else:n.default_value=v
    def get(self,sk):
        return sk.links[0].from_socket if sk.is_linked else sk.default_value[:] if sk.type in ('RGBA','VECTOR') else sk.default_value
    def math(self,op,v,b=0,c=0,clamp=False):
        m=self.node('Math');m.operation=op
        for j,f in enumerate((v,b,c)):self.set(m.inputs[j],f)
        m.use_clamp=clamp;return m.outputs[0]
    def vec(self,op,v,b):
        z=self.node('VectorMath');z.operation=op
        self.set(z.inputs[0],v);self.set(z.inputs[1],b)
        return z.outputs[1 if op in ('DISTANCE','DOT_PRODUCT') else 0]
    def mix(self,a,b,f,mode='MIX',label=''):
        m=self.node('Mix',label);m.data_type='RGBA';m.blend_type=mode
        for j,v in [(0,f),(6,a),(7,b)]:self.set(m.inputs[j],v)
        return m.outputs[2]
    def times(self,a,b):return self.math('MULTIPLY',a,b)
    def plus(self,a,b):return self.math('ADD',a,b)
    def invlerp(self,v,lo,hi):return self.math('MULTIPLY_ADD',v,1/(hi-lo),-lo/(hi-lo),True)
    def noise(self,v,scale,detail=4,dist=.13):
        n=self.node('TexNoise');self.set(n.inputs['Vector'],v);n.inputs['Scale'].default_value=scale
        n.inputs['Detail'].default_value=detail;n.inputs['Roughness'].default_value=.636;n.inputs['Distortion'].default_value=dist
        return n.outputs[0]
    def pos(self):return self.node('NewGeometry').outputs['Position']
    def bump(self,sk,h,d,k,l=''):
        n=self.node('Bump',l);self.set(n.inputs['Height'],h)
        n.inputs['Distance'].default_value=d;n.inputs['Strength'].default_value=k
        if sk.is_linked:self.set(n.inputs['Normal'],self.get(sk))
        self.set(sk,n.outputs[0])
def ma(prefix):
    return next(m for m in bpy.data.materials if m.name.startswith(prefix))
def basic(name,col,rough=.32,metal=0.,emit=0.,trans=0.,ior=1.333):
    m=bpy.data.materials.new(name)
    if not m.node_tree:m.use_nodes=True
    m.diffuse_color=(*col,1)
    b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for k,v in [('Base Color',(*col,1)),('Roughness',rough),('Metallic',metal),('Transmission Weight',trans),('IOR',ior),('Emission Color',(*col,1)),('Emission Strength',emit)]:
        b.inputs[k].default_value=v
    return m
def mesh(col,name,verts,faces,m,smooth=True,offset=(0,0,0)):
    me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update()
    if isinstance(m,list):
        for mat in m:me.materials.append(mat)
    else:me.materials.append(m)
    if smooth:me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),dtype=np.bool_))
    o=bpy.data.objects.new(name,me);col.objects.link(o);o.location=offset
    return o
class Shape:
    def __init__(self):
        self.v=[];self.f=[];self.mi=[];self.mats=[]
    def add(self,rows,m,cyclic=True,caps=False,rev=False):
        n=len(rows[0]);l=len(rows);idx=len(self.v)
        self.v.extend(p for r in rows for p in r);f=[]
        for j in range(l-1):
            for i in range(n if cyclic else n-1):
                a=idx+j*n+i;b=idx+j*n+(i+1)%n
                f.append((a,b,b+n,a+n))
        if caps:
            f.append(tuple(idx+i for i in range(n-1,-1,-1)))
            f.append(tuple(idx+n*(l-1)+i for i in range(n)))
        if m not in self.mats:self.mats.append(m)
        self.mi.extend([self.mats.index(m)]*len(f))
        self.f.extend((t[::-1]for t in f)if rev else f)
    def lathe(self,C,zr,m,n=24,angle=0):
        self.add([[V(C)+V((r*cos(tau*i/n+angle),r*sin(tau*i/n+angle),z))for i in range(n)]for z,r in zr],m,True,True)
    def sphere(self,P,D,m,n=10,k=6,normal=(0,0,1)):
        axis=V(normal).normalized();u=axis.orthogonal().normalized();v=axis.cross(u)
        self.add([[V(P)+D[0]*cos(tau*i/n)*cos(a)*u+D[1]*sin(tau*i/n)*cos(a)*v+D[2]*sin(a)*axis for i in range(n)]
            for a in [(j/k-.5)*(pi-.051) for j in range(k+1)]],m,True,True)
    def cord(self,path,r,m,n=7):
        path=[V(p)for p in path]
        axis=(path[1]-path[0]).normalized();u=axis.orthogonal().normalized()
        rows=[]
        for j,q in enumerate(path):
            axis=(path[min(j+1,len(path)-1)]-path[max(0,j-1)]).normalized()
            u=(u-axis.dot(u)*axis).normalized();v=axis.cross(u)
            a=r[j] if type(r)in (list,tuple)else r
            rows.append([q+a*(cos(tau*t/n)*u+sin(tau*t/n)*v)for t in range(n)])
        self.add(rows,m,True,True)
    def flush(self,col,name,offset=(0,0,0),smooth=True):
        ob=mesh(col,name,self.v,self.f,self.mats,smooth,offset)
        ob.data.polygons.foreach_set('material_index',np.asarray(self.mi,dtype='i'))
        return ob
