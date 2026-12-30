"""Geometry primitives for Yangquelong (adapted from our Xianfashan tools). Object-space X across, +Y into the axial view, Z up.
A set of material slots and shared mesh prototypes are local to this project.
"""
from pathlib import Path
from math import *
from mathutils import Vector,Matrix
import bpy,math,random,time,sys,json,os
import numpy as np
from layout import ROOT,DATA
SC=bpy.context.scene
QUALITY=1
PACK={}
LAYER={}
LOG=[]
MODE='final'
CLOCK=time.monotonic()
def step(message,**info):
    rec=dict(seconds=round(time.monotonic()-CLOCK,3),event=message,**info)
    LOG.append(rec);print('YQL',json.dumps(rec,ensure_ascii=False),flush=True)
def setup(mode):
    global QUALITY,MODE
    MODE=mode;QUALITY={'sketch':.34,'study':.63,'final':1.0,'detail':1.26}[mode]
    SC.name='养雀笼 · 晨光过廊'
    SC.unit_settings.system='METRIC';SC.unit_settings.scale_length=1.
    SC.unit_settings.length_unit='METERS'
    SC.unit_settings.system_rotation='DEGREES'
    for o in list(SC.objects):bpy.data.objects.remove(o,do_unlink=True)
    for coll in list(bpy.data.collections):bpy.data.collections.remove(coll)
    for group in (bpy.data.meshes,bpy.data.cameras,bpy.data.lights,bpy.data.materials):
        for obj in list(group):
            if obj.users==0:group.remove(obj)
    step('Initialize',mode=mode)
def layer(name,parent=''):
    if isinstance(name,bpy.types.Collection):return name
    if name not in LAYER:
        c=bpy.data.collections.new(name)
        if parent:layer(parent).children.link(c)
        else:SC.collection.children.link(c)
        LAYER[name]=c
    return LAYER[name]
def place(o,p=(0.,0.,0.),rot=0,sz=1):
    o.location=p
    if isinstance(rot,(float,int)):o.rotation_euler[2]=rot
    else:o.rotation_euler=rot
    if isinstance(sz,(float,int)):o.scale=(sz,)*3
    else:o.scale=sz
    return o
def copy(o,layername,name=None,p=(0.,0.,0.),rot=0,sz=1):
    c=o.copy();c.name=name or o.name;layer(layername).objects.link(c)
    return place(c,p,rot,sz)
def mat(key):
    if isinstance(key,str):return PACK[key]
    return key
def res(n,minimum=6):return max(minimum,int(round(n*QUALITY)))
def circle(x,y,z,r,n,phase=0,ry=None):
    if ry is None:ry=r
    return [(x+r*cos(i*tau/n+phase),y+ry*sin(i*tau/n+phase),z)for i in range(n)]
def ellipse(x,y,z,rx,rz,n,phase=0,tilt=0):
    return [(x+rx*cos(i*tau/n+phase)*cos(tilt)-rz*sin(i*tau/n+phase)*sin(tilt),y,
             z+rx*cos(i*tau/n+phase)*sin(tilt)+rz*sin(i*tau/n+phase)*cos(tilt))for i in range(n)]
def curve(points,n=24):
    """Evaluate a piecewise cubic Bezier chain with 3*n+1 controls."""
    assert (len(points)-1)%3==0
    out=[]
    for i in range(0,len(points)-1,3):
        a,b,c,d=points[i:i+4]
        for j in range(n):
            t=j/n;u=1-t
            out.append(tuple(u*u*u*p+3*t*u*u*q+3*t*t*u*r+t*t*t*s for p,q,r,s in zip(a,b,c,d)))
    return out+[points[-1]]
def rr(x,y,h,w,d,r=0.,k=2):
    a=w*.5;b=d*.5
    if r<=0:return [(x-a,y-b,h),(x+a,y-b,h),(x+a,y+b,h),(x-a,y+b,h)]
    r=min(r,a*.97,b*.97)
    return [(x+(a-r)*sx+r*cos((i+j/k)*pi*.5),y+(b-r)*sy+r*sin((i+j/k)*pi*.5),h)
        for i,(sx,sy)in enumerate([(1,1),(-1,1),(-1,-1),(1,-1)])for j in range(k+1)]
def xzarea(points):return .5*sum(p[0]*q[1]-q[0]*p[1]for p,q in zip(points,points[1:]+points[:1]))
class Batch:
    """An editable mesh for one building part. Solids can share one object without booleans."""
    __slots__=('v','f','colors','smooth','keys','idx','active','default')
    def __init__(self,key='stone'):
        self.v=[];self.f=[];self.colors=[];self.smooth=[];self.keys=[];self.idx={};self.default=key
        self.active=-1
    def select(self,key=None):
        if key is None:key=self.default
        if key not in self.idx:
            self.idx[key]=len(self.keys);self.keys.append(key)
        self.active=self.idx[key]
    def face(self,items,s=0):
        self.f.append(items);self.colors.append(self.active);self.smooth.append(bool(s))
    def quad(self,p,q,r,s,key=None,smooth=False):
        self.select(key);a=len(self.v);self.v.extend((p,q,r,s));self.face((a,a+1,a+2,a+3),smooth)
    def skin(self,rows,key=None,sm=True,ends=True,loop=False,wrap=True,flip=False,bands=None):
        """CCW sections in the direction of advance. End caps remain flat."""
        self.select(key);m=len(rows);n=len(rows[0]);o=len(self.v)
        assert m>=2 and n>=2 and(not loop or m>=3)
        for row in rows:
            assert len(row)==n
            self.v.extend(row)
        for t in range(m if loop else m-1):
            if bands:self.select(bands[t])
            a=o+n*t;b=o+n*((t+1)%m)
            for i in range(n if wrap else n-1):
                j=(i+1)%n
                self.face((a+i,b+i,b+j,a+j)if flip else(a+i,a+j,b+j,b+i),sm)
        if ends and not loop:
            assert wrap and n>=3
            self.select(key)
            a=tuple(range(o,o+n));b=tuple(range(o+(m-1)*n,o+m*n))
            self.face(a if flip else a[::-1]);self.face(b[::-1]if flip else b)
    def box(self,x,y,z,w,d,h,key=None,r=0.,k=2):
        """Centred box with optional rounded plan corners."""
        if min(w,d,h)<.000001:raise ValueError((w,d,h))
        self.skin([rr(x,y,z-h*.5,w,d,r,k),rr(x,y,z+h*.5,w,d,r,k)],key,False)
    def block(self,x,y,z,w,d,h,key=None):self.box(x,y,z+h*.5,w,d,h,key)
    def square_profile(self,x,y,profile,key=None,r=.012,k=2,bands=None):
        self.skin([rr(x,y,z,w,d,r,k)for z,w,d in profile],key,False,bands=bands)
    def turn(self,x,y,profile,key=None,n=32,phase=0,sm=True,ys=1.,bands=None,annulus=False):
        n=res(n,10)if sm else n
        self.skin([circle(x,y,z,r,n,phase,r*ys)for z,r in profile],key,sm,not annulus,annulus,bands=bands)
    def post(self,x,y,z,r,h,key=None,rt=None,n=32,sm=True):
        self.turn(x,y,[(z,r),(z+h,rt if rt is not None else r)],key,n,sm=sm)
    def bead(self,x,y,z,rx,key=None,ry=None,rz=None,n=16,m=8,tilt=0):
        if ry is None:ry=rx
        if rz is None:rz=rx
        nx=res(n,7);nz=res(m,4)
        self.select(key)
        # Two proper poles, all other rings smoothly connected.
        k=len(self.v);c,s=cos(tilt),sin(tilt)
        self.v.append((x+s*rz,y,z-c*rz))
        for j in range(1,nz):
            a=-pi*.5+j*pi/nz;r=cos(a);h=rz*sin(a)
            for i in range(nx):
                t=tau*i/nx;u=rx*r*cos(t)
                self.v.append((x+c*u-s*h,y+ry*r*sin(t),z+s*u+c*h))
        end=len(self.v);self.v.append((x-s*rz,y,z+c*rz))
        for i in range(nx):
            j=(i+1)%nx
            self.face((k,k+1+j,k+1+i),True)
            self.face((end-nx+i,end-nx+j,end),True)
        for b in range(nz-2):
            a=k+1+b*nx
            for i in range(nx):
                j=(i+1)%nx
                self.face((a+i,a+j,a+nx+j,a+nx+i),True)
    def front(self,outline,y,d,key=None):
        """Extrude a closed XZ polygon. Front at y, back at y+d."""
        q=list(outline)
        if xzarea(q)<0:q=q[::-1]
        self.skin([[(x,b,z)for x,z in q]for b in (y+d,y)],key,False)
    def plan(self,outline,z,h,key=None):
        q=list(outline)
        if xzarea(q)<0:q=q[::-1]
        self.skin([[(x,y,b)for x,y in q]for b in (z,z+h)],key,False)
    def pipe(self,pts,r,key=None,n=10,loop=False,sm=True):
        """Parallel transport for stems, scrolls and mouldings. Closed rings use a plane normal when possible."""
        p=[Vector(v)for v in pts];m=len(p);k=res(n,5)
        if m<2:return
        if loop and (p[0]-p[-1]).length<1.e-6:p.pop();m-=1
        radii=[r]*m if isinstance(r,(float,int))else r
        assert len(radii)>=m
        tan=[]
        for i in range(m):
            t=(p[(i+1)%m]if loop or i<m-1 else p[i])-(p[i-1]if loop or i>0 else p[i])
            if t.length<1e-7:raise ValueError(('tube tangent',p[i],i))
            tan.append(t.normalized())
        u=tan[0].orthogonal().normalized()
        rows=[]
        for i,pos in enumerate(p):
            t=tan[i]
            if i:u=tan[i-1].rotation_difference(t)@u
            u=(u-t*u.dot(t)).normalized();v=t.cross(u)
            rows.append([tuple(pos+radii[i]*(u*cos(j*tau/k)+v*sin(j*tau/k)))for j in range(k)])
        self.skin(rows,key,sm,not loop,loop)
    def ring(self,x,y,z,r,t,key=None,n=48,k=9):
        self.pipe(circle(x,y,z,r,res(n,12)),t,key,k,True)
    def xy_transform(self,start,theta,cx=0.,cy=0.,x=0.,y=0.,z=0.):
        c,s=cos(theta),sin(theta)
        for i in range(start,len(self.v)):
            a,b,h=self.v[i];a-=cx;b-=cy
            self.v[i]=(cx+x+c*a-s*b,cy+y+s*a+c*b,h+z)
    def flush(self,name,group,p=(0,0,0),rot=0,sz=1,bevel=0.,segments=3,weighted=True,verify=True):
        assert self.f and len(self.f)==len(self.colors)==len(self.smooth)
        me=bpy.data.meshes.new(name)
        me.from_pydata(self.v,[],self.f,shade_flat=False)
        for key in self.keys:me.materials.append(mat(key))
        me.polygons.foreach_set('material_index',np.asarray(self.colors,dtype=np.int32))
        me.polygons.foreach_set('use_smooth',np.asarray(self.smooth,dtype=bool))
        if verify and me.validate(verbose=False,clean_customdata=False):raise ValueError('invalid faces '+name)
        me.update()
        o=bpy.data.objects.new(name,me);layer(group).objects.link(o);place(o,p,rot,sz)
        if bevel:
            b=o.modifiers.new('石作收棱','BEVEL');b.width=bevel;b.segments=res(segments,2)
            b.limit_method='ANGLE';b.angle_limit=radians(31);b.use_clamp_overlap=True;b.harden_normals=True
            if weighted:
                b=o.modifiers.new('保留大面','WEIGHTED_NORMAL');b.keep_sharp=True
        return o
