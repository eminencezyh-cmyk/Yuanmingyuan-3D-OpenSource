"""Aggregate independent construction pieces without merging adjacent decorations.
The tagged meshes were created as contiguous index islands. A split is allowed only if
there is no edge crossing it. Use source mesh data only. Keep transforms and origins intact.
"""
import numpy as np, bpy, bmesh
from mathutils import Vector as V
def field(data,key,n=1,dtype='i4'):
    a=np.empty(len(data)*n,dtype=dtype)
    if len(a):data.foreach_get(key,a)
    return a if n==1 else a.reshape(-1,n)
class Blocks:
    def __init__(self,me):
        self.me=me;v=self.v=field(me.vertices,'co',3,'f')
        n=len(v);self.edge=e=field(me.edges,'vertices',2);a=e.min(1);b=e.max(1)
        boundary=np.bincount(a,minlength=n)-np.bincount(b,minlength=n)
        self.end=1+np.flatnonzero(np.cumsum(boundary)==0)
        self.start=s=np.r_[0,self.end[:-1]]
        self.length=self.end-s;self.id=np.repeat(np.arange(len(s)),self.length)
        self.mat=field(me.polygons,'material_index')
        self.sides=field(me.polygons,'loop_total');self.smooth=field(me.polygons,'use_smooth',1,np.bool_)
        self.lo=np.minimum.reduceat(v,s,axis=0);self.hi=np.maximum.reduceat(v,s,axis=0)
        self.size=self.hi-self.lo;self.centers=.5*(self.hi+self.lo)
        self.lp=field(me.loops,'vertex_index');self.ls=field(me.polygons,'loop_start')
        self.faces=self.id[self.lp[self.ls]]
        self.count=np.bincount(self.faces,minlength=len(s))
        self.slot=slot=np.full(len(s),-1,dtype='i4');slot[self.faces]=self.mat
        self.codes=[''if j<0 or j>=len(me.materials)or not me.materials[j]else me.materials[j].name[:3] for j in slot]
        self.edgeuse=np.bincount(field(me.loops,'edge_index'),minlength=len(e))
        self.open=np.bincount(self.id[a[self.edgeuse==1]],minlength=len(s))
        self.shading=np.bincount(self.faces,weights=self.smooth,minlength=len(s)).astype('i4')
        self.caps=np.zeros(len(s),dtype='i4')
        np.maximum.at(self.caps,self.faces,self.sides)
    def erase(self,mask):
        mask=np.asarray(mask,dtype=bool);count=int(mask.sum())
        if count:
            assert not self.me.shape_keys
            b=bmesh.new();b.from_mesh(self.me);b.verts.ensure_lookup_table()
            cut=[b.verts[i]for i in np.flatnonzero(mask[self.id])]
            bmesh.ops.delete(b,geom=cut,context='VERTS')
            b.to_mesh(self.me);self.me.update();b.free()
        return count
    def points(self,k):return self.v[self.start[k]:self.end[k]]
    def info(self,k):
        return [k,self.codes[k],int(self.length[k]),int(self.count[k]),int(self.caps[k]),int(self.open[k]),int(self.shading[k]),self.centers[k].round(4).tolist(),self.size[k].round(4).tolist()]
