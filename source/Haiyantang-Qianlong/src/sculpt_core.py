"""Sculpting utensils for the Yuanmingyuan water clock.
Internal study coordinates in millimetres, X to image right, F toward the
fountain and Z vertical. NumPy is distributed with Blender.
"""
from __future__ import annotations
from math import atan2, pi, tau, radians, sin, cos, exp, sqrt, hypot
from mathutils import Vector as V
import bpy, numpy as np, math, random
from mathutils.bvhtree import BVHTree
import common as g
from common import marble,stone,cream,lite,limestone,deep,copper,bronze,bronzelight,dark,oxide,shadow,eye
X=V((1,0,0)); F=V((0,1,0)); Z=V((0,0,1))
def p(v):return (v[0]*.001,-v[1]*.001,v[2]*.001)
def mix(x,y,t):return x+(y-x)*t
def ramp(t):return min(max(t,0.),1.)
def bell(x,k=1):return exp(-(x/k)**2)
def sp(x,e):return math.copysign(abs(x)**e,x)
def at(seq,t):
    t=ramp(t)*(len(seq)-1); i=min(int(t),len(seq)-2); a,b=seq[i],seq[i+1];u=t-i;u2=u*u
    l=seq[i-1] if i else a*2-b;r=seq[i+2] if i+2<len(seq) else b*2-a
    return a+(b-l)*(.5*u)+(l*2-a*5+4*b-r)*(.5*u2)+(-l+a*3-b*3+r)*(.5*u*u2)
def cardinal(paths,sub=3):
    if not isinstance(paths[0], (float,int,np.number)) and not all(isinstance(q,V) for q in paths):paths=[V(k) for k in paths]
    q=(len(paths)-1)*sub
    return [at(paths,i/q) for i in range(q+1)]
def spline(path,rr,m=copper,n=7,sub=3):
    r=cardinal(rr,sub) if isinstance(rr,(list,tuple)) else [rr]*((len(path)-1)*sub+1)
    g.line([p(q) for q in cardinal(path,sub)],[max(.16,k)*.001 for k in r],m,n)
def band(rows,m,close=True,caps=True,flip=False,smooth=True):
    g.skin([[p(q) for q in row] for row in rows],m,close,caps,smooth,not flip)
def lens(cen,u,v,w,m,n=16,divs=8):
    c=V(cen);u=V(u);v=V(v);w=V(w)
    rings=[]
    for j in range(divs+1):
        co=cos((j/divs-.5)*pi*.987);si=sin((j/divs-.5)*pi*.987)
        rings.append([c+w*si+co*(u*cos(tau*i/n)+v*sin(tau*i/n)) for i in range(n)])
    band(rings,m,flip=u.cross(v).dot(w)<0)
def roundel(q,rx,ry,rz,m,n=16,divs=8):
    g.orb(*p(q),rx*.001,ry*.001,rz*.001,m,n,divs)
def shape_line(q,u,v,m,n=16,flute=None):
    rows=[]
    for j,c in enumerate(q):
        row=[]
        for a in range(n):
            t=tau*a/n;fac=1 if flute is None else flute(t,j/(len(q)-1))
            row.append(c+(u[j]*cos(t)+v[j]*sin(t))*fac)
        rows.append(row)
    flip=u[len(q)//2].cross(v[len(q)//2]).dot(q[-1]-q[0])<0
    band(rows,m,flip=flip)
def carved(path,width,depth,normal,m=copper,n=12,sub=3,flute=None):
    points=cardinal(path,sub)
    w=cardinal(width,sub) if isinstance(width,(list,tuple)) else [width]*len(points)
    d=cardinal(depth,sub) if isinstance(depth,(list,tuple)) else [depth]*len(points)
    ns=cardinal(normal,sub) if type(normal[0]) not in (int,float) else [V(normal)]*len(points)
    u=[];v=[]
    for i,c in enumerate(points):
        L=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
        B=L.cross(ns[i]).normalized()
        if B.length<.5:B=L.orthogonal().normalized()
        if u and B.dot(u[-1])<0:B=-B
        u.append(B*max(.19,w[i]));v.append(L.cross(B)*max(.19,d[i]))
    shape_line(points,u,v,m,n,flute)
def annulus(c,u,v,normal,levels,n=28):
    c=V(c);u=V(u);v=V(v);N=V(normal).normalized()
    previous=None
    for height,s,m in levels:
        loop=[c+N*height+(u*cos(tau*i/n)+v*sin(tau*i/n))*s for i in range(n)]
        if previous is not None:band([previous,loop],m,caps=False,flip=u.cross(v).dot(N)<0)
        previous=loop
def hermite(xs,rows):
    points=np.asarray(rows,dtype=np.float32)
    u=points[:,0];w=points[:,1:]
    du=u[1:]-u[:-1]
    if min(du)<=0:raise ValueError(('profile not ascending',rows))
    slopes=(w[1:]-w[:-1])/du[:,None]
    m=np.zeros_like(w);m[0]=slopes[0];m[-1]=slopes[-1]
    m[1:-1]=np.where(slopes[1:]*slopes[:-1]<=0,0,(slopes[1:]+slopes[:-1])*.5)
    x0=np.clip(xs,u[0],u[-1]);j=np.clip(np.searchsorted(u,x0)-1,0,len(u)-2)
    t=(x0-u[j])/du[j];t2=t*t;t3=t*t2
    return [(2*t3-3*t2+1)*w[j,k]+(t3-2*t2+t)*m[j,k]*du[j]+(3*t2-2*t3)*w[j+1,k]+(t3-t2)*m[j+1,k]*du[j] for k in range(w.shape[1])]
def blend(a,b,k):
    if k<=0:return np.minimum(a,b)
    h=np.maximum(k-np.abs(a-b),0)
    return np.minimum(a,b)-h*h*(.25/k)
def loft(s,a,b,profile,power=2.0):
    w,bot,top=hermite(s,profile)
    h=(top-bot)*.5;mid=(bot+top)*.5
    if power==2:surf=np.sqrt((a/w)**2+((b-mid)/h)**2)-1
    else:surf=(np.abs(a/w)**power+np.abs((b-mid)/h)**power)**(1./power)-1
    return np.maximum(surf*np.minimum(w,h),np.maximum(s-profile[-1][0],profile[0][0]-s))
def surface_net(vol,org,h):
    """One vertex per sign-changing voxel, common outward facing quads."""
    # An alternating-sign lattice face would bind four quads to one edge.
    # Trim the shallower of the two diagonal slivers by one lattice sample.
    # This also leaves the inner gap of the lip free for the nozzle.
    for axis in range(3):
        block=np.moveaxis(vol,axis,0)
        bits=block<0
        a=bits[:,:-1,:-1];b=bits[:,1:,:-1]
        c=bits[:,1:,1:];d=bits[:,:-1,1:]
        for i,j,k in zip(*np.where((a==c)&(b==d)&(a!=b))):
            diagonal=((i,j,k),(i,j+1,k+1)) if a[i,j,k] else ((i,j+1,k),(i,j,k+1))
            sample=max(diagonal,key=lambda t:block[t])
            block[sample]=.011*h
    mask=vol<0
    active=np.zeros(tuple(a-1 for a in vol.shape),dtype=bool)
    for v in np.ndindex(2,2,2):
        if v==(0,0,0):continue
        active|=mask[tuple(slice(n,None if n else -1) for n in v)]!=mask[:-1,:-1,:-1]
    cells=np.column_stack(np.where(active)).astype('i4')
    ext=np.array(vol.shape)
    ids=np.full(active.shape,-1,'i4');ids[tuple(cells.T)]=np.arange(len(cells),dtype='i4')
    vs=np.zeros((len(cells),3),'f4');counts=np.zeros(len(cells),'i4')
    faces=[]
    for d in range(3):
        x,y=(d+1)%3,(d+2)%3
        E=np.eye(3,dtype='i4');ed=E[d];ex=E[x];ey=E[y]
        lower=[slice(None)]*3;upper=lower.copy();lower[d]=slice(0,-1);upper[d]=slice(1,None)
        edge=np.column_stack(np.where(mask[tuple(lower)]!=mask[tuple(upper)])).astype('i4')
        assert (edge[:,x]>0).all() and (edge[:,x]<ext[x]-1).all() and (edge[:,y]>0).all() and (edge[:,y]<ext[y]-1).all(),('field clipped',d)
        a=vol[tuple(edge.T)];b=vol[tuple((edge+ed).T)]
        interp=a/(a-b);vv=edge+interp[:,None]*ed
        loop=[]
        for offset in (ed*0,ex,ex+ey,ey):
            vertices=ids[tuple((edge-offset).T)];loop.append(vertices)
            vs[vertices]+=vv;counts[vertices]+=1
        ff=np.column_stack(loop);ff[a>0]=ff[a>0,::-1];faces.append(ff)
    fs=np.vstack(faces);vs/=counts[:,None]
    edges=np.unique(np.sort(np.vstack([fs[:,[i,(i+1)%4]] for i in range(4)]),axis=1),axis=0)
    i,j=edges.T;i,j=np.r_[i,j],np.r_[j,i];num=np.bincount(i)
    for w in [.58,-.415,.43,-.284,.22]:
        av=np.column_stack([np.bincount(i,vs[j,k])/num for k in range(3)])
        vs+=w*(av-vs)
    return (org+h*vs).tolist(),fs.tolist()
class Clay:
    """Signed field for a blended muzzle, nape, jaw, eyes and oral cavity."""
    def __init__(self,profile,neck,step=5.7,width=241,front=None,power=2.0):
        self.step=step
        if front is None:front=profile[-1][0]+68
        self.axes=[np.arange(-math.ceil(width/step),math.ceil(width/step)+1,dtype='f4')*step,
                   np.arange(-273,front,step,dtype='f4'),np.arange(632,1397,step,dtype='f4')]
        self.org=np.array([a[0] for a in self.axes],'f4')
        self.x,self.f,self.z=np.ix_(*self.axes)
        self.val=blend(loft(self.f,self.x,self.z,profile,power),loft(self.z,self.x,self.f,neck),26.)
        self.eye=None
    def voxel(self,c):
        return tuple(np.floor((np.asarray(c)-self.org)/self.step+.5).astype('i4'))
    def surf_x(self,f,z):
        _,j,k=self.voxel((0,f,z));a=self.val[:,j,k];ii=np.where(a<0)[0]
        if len(ii)==0:raise ValueError(('no x hit',f,z))
        i=ii[-1];return float(self.axes[0][i]+self.step*a[i]/(a[i]-a[i+1]))
    def surf_f(self,x,z):
        i,_,k=self.voxel((x,0,z));a=self.val[i,:,k];ii=np.where(a<0)[0]
        if len(ii)==0:raise ValueError(('no f hit',x,z))
        j=ii[-1];return float(self.axes[1][j]+self.step*a[j]/(a[j]-a[j+1]))
    def add(self,c,r,k=11,sub=False,mirror=True,axes=None):
        c=np.asarray(c,'f4');r=np.asarray(r,'f4')
        span=2.8*(np.max(r) if axes is not None else r)+k*1.75
        lo=np.maximum(0,self.voxel(c-span));hi=np.minimum(self.val.shape,np.array(self.voxel(c+span))+1)
        for side in ((1,-1) if mirror and c[0]!=0 else (1,)):
            i=slice(lo[0],hi[0]) if side==1 else slice(len(self.axes[0])-hi[0],len(self.axes[0])-lo[0])
            j=slice(lo[1],hi[1]);l=slice(lo[2],hi[2]);old=self.val[i,j,l]
            p=(self.x[i]*side-c[0],self.f[:,j]-c[1],self.z[:,:,l]-c[2])
            if axes is not None:p=[sum(t[q]*p[q] for q in range(3)) for t in axes]
            d=(np.sqrt(sum((u/v)**2 for u,v in zip(p,r)))-1)*min(r)
            old[:]=-blend(-old,d,k) if sub else blend(old,d,k)
    def cavity(self,prof,curve=.003,soft=3.4):
        d=self.f+curve*self.x**2
        bot,top=hermite(d,prof)
        cut=np.maximum(prof[0][0]-d,np.maximum(bot-self.z,self.z-top))
        self.val=-blend(-self.val,cut,soft)
    def passage(self,d,z,r=17.5):
        delta=self.f-d
        # The oral vault splays above the bore so the free jet clears the
        # muzzle as its trajectory turns upward. Keep the lower jaw.
        span=np.maximum(0,delta)
        plane=self.z-z-.315*delta
        flare=plane-np.clip(plane,0,.292*span)
        cut=np.maximum(np.sqrt(self.x**2+flare**2)-r-2.95-.127*span,-delta-17.)
        self.val=-blend(-self.val,cut,1.72)
    def optic(self,f,z,az,r=20,slant=.08,brow=1,x0=None):
        nx=sin(radians(az));nf=cos(radians(az));n=V((nx,nf,.016)).normalized()
        u=V((nf,-nx,slant)).normalized();v=u.cross(n).normalized();x=self.surf_x(f,z) if x0 is None else x0
        if x0 is not None:f=self.surf_f(x,z)
        c=V((x,f,z))
        self.add(c+n*(r*.48),(1.52*r,1.02*r,.966*r),.62*r,True,axes=(u,v,n))
        if brow>0:self.add(c+v*r*1.02-n*r*.36,(r*1.94,r*.513,r*(.431+.107*brow)),r*.531,axes=(u,v,n))
        self.eye=(c,n,u,v,r)
    def emit(self,material=copper):
        vertices,quads=surface_net(self.val,self.org,self.step)
        g.add([p(c) for c in vertices],[q[::-1] for q in quads],material,True)
        self.tree=BVHTree.FromPolygons(vertices,quads)
        self.val=None
    def ray(self,c,n):return self.tree.ray_cast(V(c)+V(n)*120,-V(n),260)[0]
    def closest(self,c):
        hit=self.tree.find_nearest(V(c))
        return hit[0],hit[1]

def mirror(v,j):return V((j*v[0],v[1],v[2]))
def eye_lids(clay,elong=1):
    c,n,u,v,r=clay.eye
    # Plain polished domes, as on the extant heads. No painted irises.
    for side in [-1,1]:
        o=mirror(c,side);N=mirror(n,side);U=mirror(u,side)*elong;B=mirror(v,side)
        lens(o-.16*r*N,U*.84*r,B*.777*r,N*.738*r,bronzelight,24,12)
        for j in [-1,1]:
            path=[];rr=[]
            for k in range(23):
                a=pi*k/22
                q=o+U*cos(a)*r*1.014+B*(sin(a)**1.29)*j*r*(.716 if j>0 else .588)
                dim=.1+.18*sin(a)
                path.append(q+N*r*dim)
                rr.append(r*(.025+(.092 if j>0 else .044)*sin(a)**.59))
            spline(path,rr,dark,6,1)
            esp=[]
            for k,q in enumerate(path):
                a=pi*k/22;fix=B*j*(.8+sin(a)*.7)
                pos=q+fix*rr[k]*1.44
                esp.append(pos-N*r*.134)
            spline(esp,[rr[k]*(1.782 if j>0 else 2.34) for k in range(len(rr))],copper,8,1)
            if j>0:
                path=[o+U*(1.563*r*cos(a))+B*(r*(.282+1.064*sin(a)**.744))-N*(r*(.486-.374*sin(a))) for a in [pi*(.021+.958*t/14) for t in range(15)]]
                spline(path,[r*(.02+.136*sin(t*pi/14)) for t in range(15)],copper,7,1)
def pinna(path,width,norm,depth=20,thick=5.4,mm=copper,ear=True,sub=4,divs=24):
    """A cupped flap of changing cross section with a turned-over rim."""
    C=cardinal(path,sub);W=cardinal(width,sub)
    Ns=cardinal(norm,sub) if type(norm[0]) not in (int,float) else [V(norm)]*len(C)
    rows=[];rim1=[];rim2=[];normals=[]
    for i,(c,w,N) in enumerate(zip(C,W,Ns)):
        t=i/(len(C)-1)
        T=(C[min(len(C)-1,i+1)]-C[max(i-1,0)]).normalized()
        U=N.cross(T).normalized();B=T.cross(U)
        normals.append(B);w=max(.8,w)
        row=[]
        for j in range(divs):
            a=tau*j/divs;u=cos(a);v=sin(a)
            off=(u*u*depth*(.68+.48*sin(pi*t))+.124*u**3*depth)*min(1,w/21)
            off+=(thick*(1.167-.47*t))*(1+.077*u)*v*min(1,w/6)
            row.append(c+w*u*U+B*off)
        rows.append(row);rim1.append(row[0]);rim2.append(row[divs//2])
    band(rows,mm)
    if ear:
        for s,rm in enumerate([rim1,rim2]):
            spline(rm,[.55+thick*.537*(sin(pi*(i+.09)/(len(rm)-.82)))**.56 for i in range(len(rm))],bronzelight,7,1)
        return rows
    return rows
def field_crease(clay,path,sight,w,m=oxide,sub=2,rise=.0,n=5):
    """Project one engraved or raised line onto an existing cast surface."""
    view=V(sight).normalized();qs=cardinal(path,sub)
    widths=cardinal(w,sub) if isinstance(w,(tuple,list)) else [w]*len(qs)
    cut=[];rs=[]
    def finish():
        if len(cut)>1:spline(cut,rs,m,n,1)
        cut.clear();rs.clear()
    for i,pt in enumerate(qs):
        q=clay.ray(pt,view)
        if q is None or (q-pt).length>69:
            finish();continue
        if cut and (q-cut[-1]).length>45:finish()
        cut.append(q+view*rise);rs.append(max(.09,widths[i]))
    finish()
def earsmall(j,loc,axis,aim,sz):
    x,d,z=loc
    def pt(u,h,t):return (j*(x+u*sz),d+h*sz,z+t*sz)
    C=[pt(-.271,0,0),pt(.061,.012,.058),pt(.281,-.021,.303),pt(.364,-.099,.578),pt(.369,-.171,.653)]
    pinna(C,[.119*sz,.36*sz,.34*sz,.236*sz,.013*sz],(j*axis,aim,.247),sz*.182,sz*.073)
def nozzle(where,depth=86,clearance=18.5):
    # Slight upward inclination, on the midline of the true modeled oral recess
    clearance=max(clearance,18.85)
    q=V(where);N=V((0,1,.425)).normalized();B=X.cross(N)
    annulus(q,X*clearance,B*clearance,N,[
        (-depth,1.219,dark),(-7,1.219,dark),(-2.7,1.191,bronze),(-1,1.09,bronze),
        (-2,.998,oxide),(-depth*.914,.979,shadow)],24)
    lens(q-N*(depth*.88),X*clearance*1.08,B*clearance*1.08,N*2,shadow,20,4)
    return p(q)
def nostrils(clay,x,d,z,n,rx,rz,slant=0):
    n=V(n).normalized();u=V((n[1],-n[0],slant)).normalized()
    v=u.cross(n).normalized()
    u=n.cross(v).normalized()
    for j in [-1,1]:
        C=mirror((x,d,z),j);N=mirror(n,j);U=mirror(u,j)*rx;B=mirror(v,j)*rz
        q=clay.ray(C,N)
        if q is None:q=C
        annulus(q,U,B,N,[(-12,1.666,copper),(.36,1.251,copper),(2.8,1.112,copper),
                          (3.26,.99,bronzelight),(2.65,.906,bronze),(-2,.75,oxide)],26)
        lens(q+N*.52,U*.907,B*.907,N*1.281,dark,22,6)
        lens(q+N*1.18,U*.732,B*.728,N*.991,shadow,18,6)
def lip_detail(clay,d0,dx,base,top,n=8,fanged=False,boar=False):
    """Scalloped tooth rims extend from the two lip ridges, outside the jet."""
    for side in [-1,1]:
        for j in [-1,1]:
            path=[]
            for k in range(n):
                t=k/(n-1);a=(.208+.748*t)*pi*.5
                x=dx*sin(a)*side;f=d0-(dx*.867)*(1-cos(a))
                start=V((x,f,(base+top)*.5))
                hit=clay.tree.ray_cast(start,Z*j,144)[0]
                if hit is None or abs(hit[2]-start[2])<15:continue
                r=dx/n*1.09
                c=hit-Z*j*1.56
                lens(c,V((side*cos(a),-sin(a),0))*r*.744,V((side*sin(a),cos(a),0))*r*.664,Z*6.52,bronze,8,5)
                path.append(hit)
            if len(path)>1:spline(path,2.87,copper,7,1)
            if j>0 and fanged:
                f=d0-.36*dx;x=.821*dx*side
                hit=clay.tree.ray_cast((x,f,(base+top)*.5),Z,160)[0]
                if hit is None:continue
                tooth=hit+Z*5;tip=hit+V((4.1*side,-4.,-36 if not boar else -27))
                spline([tooth,tooth.lerp(tip,.21),tooth.lerp(tip,.5)+F*2.32,tip],[8.98,8.6,5.34,.83],bronzelight,12,3)
def hair_marks(clay,regions,seed):
    """Short chisel marks. Angle and sweep follow the species' cheek planes."""
    rng=random.Random(seed)
    for j in [-1,1]:
        for start,end,w,count,heading in regions:
            sight=V((j*heading,1-heading,.04)).normalized()
            A=mirror(start,j);B=mirror(end,j)
            for k in range(count):
                s=(k+rng.uniform(0,.9))/count
                c=A.lerp(B,s);c.z+=rng.uniform(-w,w)
                tang=(B-A).normalized()*rng.uniform(8.,22.)
                c0=clay.ray(c,sight);c1=clay.ray(c+tang*.49+Z*.96,sight);c2=clay.ray(c+tang,sight)
                if c0 is None or c1 is None or c2 is None:continue
                if (c2-c0).length>31 or (c0-c).length>63:continue
                spline([c0,c1,c2],[.16,rng.uniform(.285,.455),.14],bronze if k%2 else dark,4,1)
