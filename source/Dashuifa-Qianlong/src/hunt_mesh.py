"""Meshing tools for the thirteen cast animals.

Only numpy and the project's mesh collector are required.  Local axes are
forward, left, up and units are metres.  The spatially graded scalar field
puts the finest cells around the mouth and eyes without repeating a
high-resolution voxel grid across the entire body.
"""
from __future__ import annotations
from math import sin,cos,tau,pi
import numpy as np

X,Y,Z=np.eye(3)
def vec(p):
    return np.asarray(p,dtype=float)
def unit(p):
    return vec(p)/max(1.e-12,np.linalg.norm(p))
def lift(p):
    return p if isinstance(p,np.ndarray) else vec(p)
def arc(n):
    a=tau*np.arange(n)/n
    return np.cos(a),np.sin(a)
def spin(p,a):
    x,y,z=p
    return vec((x*cos(a)-y*sin(a),x*sin(a)+y*cos(a),z))
def angles(a=0.,b=0.):
    return np.array(((cos(a)*cos(b),cos(a)*sin(b),sin(a)),
                     (-sin(b),cos(b),0),(-sin(a)*cos(b),-sin(a)*sin(b),cos(a))))
def cinterp(points,q=3):
    p=vec(points)
    if q==1:return p.copy()
    t=np.arange(q*(len(p)-1)+1)/q
    i=np.minimum(t.astype(int),len(p)-2)
    f=(t-i).reshape((-1,)+(1,)*(p.ndim-1))
    p=np.concatenate(((2*p[0]-p[1])[None],p,(2*p[-1]-p[-2])[None]),axis=0)
    a,b,c,d=[p[i+j] for j in range(4)]
    return b+.5*f*((c-a)+f*((2*a-5*b+4*c-d)+f*(-a+3*b-3*c+d)))
def grade(stops):
    out=[]
    for (x,d),(y,_) in zip(stops,stops[1:]):
        out.extend(np.linspace(x,y,round((y-x)/d),endpoint=False))
    return np.array(out+[stops[-1][0]],dtype='f4')
def profile(p,table):
    """Slope-limited cubic interpolation for the main silhouette."""
    rows=np.asarray(table,dtype='f4')
    x,y=rows[:,0],rows[:,1:]
    span=np.diff(x)
    d=np.diff(y,axis=0)/span[:,None]
    m=np.zeros_like(y)
    m[0]=d[0];m[-1]=d[-1]
    prod=d[1:]*d[:-1]
    m[1:-1]=np.where(prod>0,2*prod/np.where(prod>0,d[1:]+d[:-1],1.),0.)
    q=np.clip(p,x[0],x[-1])
    i=np.clip(np.searchsorted(x,q)-1,0,len(x)-2)
    s=span[i];t=(q-x[i])/s
    u=t*t*(3-2*t);a=s*t*(1-t)**2;b=s*t*t*(t-1)
    return [(1-u)*y[i,k]+u*y[i+1,k]+a*m[i,k]+b*m[i+1,k] for k in range(y.shape[1])]
def soft(a,b,r):
    if r<=0:return np.minimum(a,b)
    return np.minimum(a,b)-np.maximum(r-np.abs(a-b),0.)**2*(.25/r)

def polygonise(field,axes):
    # Resolve the four-face ambiguity along a checkerboard lattice square
    # before generating vertex indices. Preserve the lumen of each spout.
    for rep in range(3):
        edits=0
        for axis in range(3):
            v=np.moveaxis(field,axis,0);sign=v<0.
            a=sign[:,:-1,:-1];b=sign[:,1:,:-1]
            c=sign[:,1:,1:];d=sign[:,:-1,1:]
            for i,j,k in zip(*np.where((a==c)&(b==d)&(a!=b))):
                pair=((i,j,k),(i,j+1,k+1)) if a[i,j,k] else ((i,j,k+1),(i,j+1,k))
                v[max(pair,key=lambda p:v[p])]=.00016
                edits+=1
        if not edits:break
    sign=field<0
    ext=np.array(field.shape)
    occ=np.zeros(tuple(ext-1),dtype=bool)
    for d in np.ndindex(2,2,2):
        if d==(0,0,0):continue
        occ|=sign[tuple(slice(k,None if k else -1) for k in d)]!=sign[:-1,:-1,:-1]
    cells=np.nonzero(occ)
    idx=np.full(occ.shape,-1,dtype='i4')
    idx[cells]=np.arange(len(cells[0]),dtype='i4')
    points=np.zeros((len(cells[0]),3),dtype='f4')
    counts=np.zeros(len(points),dtype='i4');faces=[]
    E=np.eye(3,dtype='i4')
    for k in range(3):
        u=(k+1)%3;v=(k+2)%3
        start=[slice(None)]*3;end=start.copy()
        start[k]=slice(0,-1);end[k]=slice(1,None)
        loc=np.column_stack(np.where(sign[tuple(start)]!=sign[tuple(end)])).astype('i4')
        if not len(loc):continue
        assert all(loc[:,j].min()>0 and loc[:,j].max()<ext[j]-1 for j in (u,v)),('Unexpected grid clip',k)
        lo=field[tuple(loc.T)];hi=field[tuple((loc+E[k]).T)]
        val=np.column_stack([ax[loc[:,j]] for j,ax in enumerate(axes)])
        val[:,k]+=(lo/(lo-hi))*(axes[k][loc[:,k]+1]-val[:,k])
        loop=[]
        for dv in (0,E[u],E[u]+E[v],E[v]):
            ids=idx[tuple((loc-dv).T)]
            loop.append(ids);points[ids]+=val;counts[ids]+=1
        poly=np.column_stack(loop)
        poly[lo>0]=poly[lo>0,::-1];faces.append(poly)
    points/=counts[:,None]
    faces=np.vstack(faces)
    # Directed quad edges cover a closed surface twice, once per direction.
    a=faces.ravel();b=np.roll(faces,-1,axis=1).ravel()
    num=np.bincount(a,minlength=len(points))
    for w in (.53,-.39,.48,-.344,.35,-.184,.213):
        mean=np.column_stack([np.bincount(a,points[b,j])/num for j in range(3)])
        points+=w*(mean-points)
    return points,faces

class Field:
    def __init__(self,axes):
        self.axes=axes
        self.v=np.full(tuple(len(a) for a in axes),50.,dtype='f4')
    def region(self,a,b,margin=0.):
        indexes=tuple(slice(max(0,np.searchsorted(axis,lo-margin)-1),
                        min(len(axis),np.searchsorted(axis,hi+margin)+1))
                        for axis,lo,hi in zip(self.axes,a,b))
        return self.v[indexes],np.ix_(*(axis[j] for axis,j in zip(self.axes,indexes)))
    def ball(self,centre,radii,k=.024,basis=None,cut=False):
        c=vec(centre);r=vec(radii)
        span=(r if basis is None else np.sqrt(np.sum((basis*r[:,None])**2,axis=0)))
        span=span*(1+min(.75,2*k/min(r)))+.009+k
        block,axes=self.region(c-span,c+span)
        ds=[ax-c[i].astype('f4') for i,ax in enumerate(axes)]
        if basis is not None:
            ds=[sum(v[j]*ds[j] for j in range(3) if v[j]) for v in np.asarray(basis,'f4')]
        f=(np.sqrt(sum((q/np.float32(rad))**2 for q,rad in zip(ds,r)))-1.)*np.float32(min(r))
        block[:]=-soft(-block,f,k) if cut else soft(block,f,k)
    def capsule(self,p,q,r,s=None,k=.018,cut=False):
        if s is None:s=r
        p=vec(p);q=vec(q);v=np.array(q-p,'f4')
        block,xyz=self.region(np.minimum(p,q),np.maximum(p,q),max(r,s)+k*2.+.009)
        ds=[a-np.float32(e) for a,e in zip(xyz,p)]
        t=np.clip(sum(x*w for x,w in zip(ds,v))/max(.0000005,np.dot(v,v)),0,1)
        f=np.sqrt(sum((x-t*w)**2 for x,w in zip(ds,v)))-(r+t*(s-r))
        block[:]=-soft(-block,f,k) if cut else soft(block,f,k)
    def limb(self,path,radii,k=.018):
        for a,b,r,s in zip(path,path[1:],radii,radii[1:]):
            self.capsule(a,b,r,s,k)
    def loft(self,rows,k=.035,axis=0,power=2,deform=None,basis=None,org=None):
        # Each row is distance along the axis, then two centres and radii
        # in cyclic axis order (Y,Z for X and X,Y for Z).
        src=vec(rows)
        low=[src[:,0].min(),(src[:,1]-src[:,3]).min(),(src[:,2]-src[:,4]).min()]
        high=[src[:,0].max(),(src[:,1]+src[:,3]).max(),(src[:,2]+src[:,4]).max()]
        low=np.roll(low,axis);high=np.roll(high,axis)
        pad=max(k*2.5,.05)
        if basis is None:
            old,grid=self.region(low,high,pad)
        else:
            corners=np.array([np.where(d,low,high) for d in np.ndindex((2,2,2))])@basis+org
            old,xyz=self.region(corners.min(0),corners.max(0),pad)
            delta=[x-np.float32(u) for x,u in zip(xyz,org)]
            grid=[sum(w[j]*delta[j] for j in range(3) if w[j]) for w in np.asarray(basis,'f4')]
        t,a,b=[grid[(axis+i)%3] for i in range(3)]
        u,v,ra,rb=profile(t,rows)
        if deform is not None:ra,rb=deform(t,a,b,u,v,ra,rb)
        if power==2:
            f=np.sqrt(((a-u)/ra)**2+((b-v)/rb)**2)-1
        else:f=(np.abs((a-u)/ra)**power+np.abs((b-v)/rb)**power)**(1./power)-1.
        old[:]=soft(old,np.maximum(np.minimum(ra,rb)*f,np.maximum(src[0,0]-t,t-src[-1,0])),k)
    def sample(self,points):
        """Vectorised trilinear sampling, e.g. for raised coat striations."""
        pts=vec(points);parts=[]
        for ax,p in zip(self.axes,pts.T):
            j=np.clip(np.searchsorted(ax,p)-1,0,len(ax)-2)
            t=np.clip((p-ax[j])/(ax[j+1]-ax[j]),0,1)
            parts.append(((j,1-t),(j+1,t)))
        values=np.zeros(len(pts))
        for i,a in parts[0]:
            for j,b in parts[1]:
                for k,c in parts[2]:values+=self.v[i,j,k]*a*b*c
        return values
    def hit(self,points,out,span=.16,n=13):
        """Find the first surface looking inward, then refine by bisection."""
        p=vec(points);u=np.broadcast_to(out,p.shape)
        t=np.linspace(span,-span,25)
        f=self.sample((p[:,None,:]+u[:,None,:]*t[None,:,None]).reshape(-1,3)).reshape(len(p),-1)
        sign=f<0;ii=sign.argmax(1)
        ok=(ii>0)&sign.any(1)
        lo=t[ii];hi=t[ii-1]
        for _ in range(n):
            mid=(lo+hi)*.5
            inside=self.sample(p+mid[:,None]*u)<0
            lo=np.where(inside,mid,lo);hi=np.where(inside,hi,mid)
        return p+(.5*(lo+hi))[:,None]*u,ok
    def emit(self,at,m):
        points,faces=polygonise(self.v,self.axes)
        at.add(points,faces,m)

class Cast:
    def __init__(self,g,station):
        self.g=g
        self.s=station
        self.scale=station['scale']
        self.rng=np.random.default_rng(1786+station['index']*253)
        self.r=self.rng.uniform
    def add(self,v,f,m,smooth=True):
        p=vec(v)*self.scale
        self.g.add(p.tolist(),f.tolist() if isinstance(f,np.ndarray) else f,m,smooth)
    def skin(self,rings,m,loop=True,caps=True,flip=False,smooth=True):
        v=vec(rings)
        h,n=v.shape[:2]
        a=(np.arange(h-1)[:,None]*n+np.arange(n if loop else n-1)[None,:]).ravel()
        b=a+1 if not loop else a+1-(a%n==n-1)*n
        f=np.column_stack((a,b,b+n,a+n))
        if flip:f=f[:,::-1]
        if caps:
            f=f.tolist()
            ends=[tuple(reversed(range(n))),tuple(range((h-1)*n,h*n))]
            f.extend([p[::-1] if flip else p for p in ends])
        self.add(v.reshape(-1,3),f,m,smooth)
    def oval(self,p,u,v,w,m,n=14,h=8):
        ca,sa=arc(n);u,v,w=vec(u),vec(v),vec(w)
        ring=ca[:,None]*u+sa[:,None]*v
        t=np.linspace(-1.561,1.561,h+1)[:,None,None]
        self.skin(vec(p)+np.cos(t)*ring+np.sin(t)*w,m,flip=np.dot(np.cross(u,v),w)<0.)
    def tube(self,path,width,m,n=8,sub=2,norm=None,depth=None,noise=0.):
        points=cinterp(path,sub)
        def radius(r):
            a=cinterp(r,sub) if np.ndim(r) else np.full(len(points),r)
            return np.maximum(.000105,a)[:,None]
        width=radius(width)
        depth=width if depth is None else radius(depth)
        tang=np.gradient(points,axis=0)
        tang/=np.maximum(np.linalg.norm(tang,axis=1)[:,None],1.e-12)
        if norm is None:
            u=np.empty_like(tang)
            w=np.eye(3)[np.argmin(np.abs(tang[0]))]
            for i,t in enumerate(tang):
                if abs(w@t)>.996:w=np.eye(3)[np.argmin(np.abs(t))]
                w=unit(w-t*(w@t));u[i]=w
        else:
            u=np.cross(tang,cinterp(norm,sub) if np.ndim(norm)==2 else norm)
            u/=np.maximum(1.e-9,np.linalg.norm(u,axis=1)[:,None])
            u*=np.cumprod(np.r_[1.,np.where(np.sum(u[1:]*u[:-1],axis=1)<0,-1.,1.)])[:,None]
        v=np.cross(tang,u)
        ca,sa=arc(n)
        offset=ca[None,:,None]*(u*width)[:,None,:]+sa[None,:,None]*(v*depth)[:,None,:]
        if noise:
            t=np.linspace(0,1,len(points))[:,None];a=np.arange(n)*tau/n
            k=np.sin(a*5+t*2+.18*np.sin(12*t))+.39*np.cos(a*7-4*t)
            offset*=1+noise*k[:,:,None]
        rows=points[:,None,:]+offset
        self.skin(rows,m,caps=True)
        return rows
    def ring(self,center,u,v,axis,levels,n=24):
        ca,sa=arc(n);u,v=vec(u),vec(v)
        ring=u*ca[:,None]+v*sa[:,None]
        rows=np.vstack([vec(center)+axis*h+ring*r for h,r,m in levels])
        # One closed annular casting, with separate materials across the lip.
        a=np.arange(len(rows));b=a+1-(a%n==n-1)*n
        fs=np.column_stack((a,b,(b+n)%len(rows),(a+n)%len(rows)))
        if np.cross(u,v)@axis<0:fs=fs[:,::-1]
        tags=np.repeat([m for h,r,m in levels[1:]]+[levels[0][-1]],n).tolist()
        self.add(rows,fs,tags[0])
        if hasattr(self.g,'mi'):
            self.g.mi[-len(tags):]=tags
        elif hasattr(self.g,'tag_ring'):
            self.g.tag_ring(tags)
    def spout(self,center,axis,rad,depth=.08):
        g=self.g
        w=unit(axis);u=unit(np.cross(w,Y));v=np.cross(w,u)
        self.ring(center,u*rad,v*rad,w,[
            (-depth,1.33,g.bronze),(-.005,1.33,g.bronze),(-.001,1.24,g.bronzelight),
            (0.,1.087,g.bronzelight),(-.0016,1.,g.bronze),(-.004,1.,g.oxide),
            (-depth*.916,.997,g.shadow)],20)
        self.oval(vec(center)-min(.007,depth*.89)*w,u*rad*1.036,v*rad*1.036,w*.00132,g.shadow,20,4)
    def marks(self,field,curves,directions,weights,m,shift=0.,span=.16,n=5):
        pts=np.vstack(curves)
        normals=np.vstack([np.broadcast_to(unit(d),c.shape) for c,d in zip(curves,directions)])
        pts,ok=field.hit(pts,normals,span=span)
        pts+=normals*shift
        offset=0
        for i,(cs,rr) in enumerate(zip(curves,weights)):
            block=slice(offset,offset+len(cs));offset+=len(cs)
            if not np.all(ok[block]):continue
            if np.max(np.linalg.norm(np.diff(pts[block],axis=0),axis=1))>.072:continue
            self.tube(pts[block],rr,m[i] if isinstance(m,list) else m,n,1,norm=normals[block])
