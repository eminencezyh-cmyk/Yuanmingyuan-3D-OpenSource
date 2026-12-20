"""Original Haiyantang dragon profiles, reissued for animated modeling.
Working units are millimetres. The X, forward and up axes are mapped to +X, -Y, +Z.
Profile, surface-net field, bronze details and sweep sections from the local Haiyantang scene.
Every packet below is available for re-timing in Blender."""
from __future__ import annotations
from math import atan2, pi, tau, radians, sin, cos, exp, sqrt, hypot
from mathutils import Vector as V
import bpy, numpy as np, math, random
from mathutils.bvhtree import BVHTree
X=V((1,0,0)); F=V((0,1,0)); Z=V((0,0,1))
copper,bronze,bronzelight,dark,oxide,shadow,eye=range(7)
class Packet:
    def __init__(self,name,start,end,style,category):
        self.name=name;self.category=category;self.parts=[]
        self.start=start;self.end=end;self.style=style
groups=[]
def phase(name,a,b,style,cat):
    global active
    active=Packet(name,a,b,style,cat);groups.append(active)
def add(v,f,m,smooth=False,n=None):
    active.parts.append((np.array(v,dtype=np.float32),f,m,smooth,n))

def skin(rings,m,loop=True,caps=False,smooth=True,flip=False):
    n=len(rings[0]);fs=[]
    for j in range(len(rings)-1):
        for i in range(n if loop else n-1):
            k=j*n+i;l=j*n+(i+1)%n;fs.append((k,l,l+n,k+n))
    if caps:fs.extend([tuple(range(n-1,-1,-1)),tuple(range(n*(len(rings)-1),n*len(rings)))])
    add([p for row in rings for p in row],[f[::-1] for f in fs] if flip else fs,m,smooth,n)
def line(path,r,m,n=8):
    path=[V(p) for p in path];radii=r if isinstance(r,list) else [r]*len(path)
    rings=[];u=None
    for i,p in enumerate(path):
        a=(path[min(i+1,len(path)-1)]-path[max(0,i-1)]).normalized()
        if u is None or abs(a.dot(u))>.96:u=a.orthogonal().normalized()
        u=(u-u.dot(a)*a).normalized();v=a.cross(u);rr=radii[i]
        rings.append([p+rr*(cos(tau*j/n)*u+sin(tau*j/n)*v) for j in range(n)])
    skin(rings,m,True,True)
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
class Ops:
    pass
g=Ops()
g.skin=skin;g.line=line;g.orb=orb;g.add=add

def label(k):return "左" if k<0 else "右"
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
        phase(label(side)+' · 眉弓与眼睑',110+(side+1)*2,137+(side+1)*2,'eye','02')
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
        phase(label(j)+' · 鼻翼与鼻孔',91+(j+1)*2,107+(j+1)*2,'bud','02')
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
        phase(label(side)+' · 口齿与龙牙',94+(side+1)*2,117+(side+1)*2,'teeth','02')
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

def lock(path,ww,norm,sections=4,fibres=4,depth=.582,m=copper):
    """Wave-shaped lock of hair with individual oxidised chase lines."""
    n=V(norm).normalized()
    C=cardinal(path,sections);W=cardinal(ww,sections);U=[];B=[]
    for i,q in enumerate(C):
        t=(C[min(len(C)-1,i+1)]-C[max(i-1,0)]).normalized()
        u=n.cross(t).normalized()
        if U and u.dot(U[-1])<0:u=-u
        if u.length<.3:u=U[-1].normalized() if U else t.orthogonal().normalized()
        b=t.cross(u).normalized()
        U.append(u*max(.25,W[i]));B.append(b*max(.25,W[i]*depth))
    shape_line(C,U,B,m,12,lambda a,t:1+.08*cos(a*8+t*2.1))
    for i in range(fibres):
        a=pi*(i+.68)/(fibres+.3)
        path=[q+u*cos(a)*.965+b*sin(a)*.97 for q,u,b in zip(C,U,B)]
        spline(path,[max(.15,min(1.39,.087*w)) for w in W],bronze if i%2==0 else oxide,5,1)
def dragon(step=4.3):
    groups.clear()
    clay=Clay([(-171,11,986,1017),(-136,98,887,1126),(-86,141,850,1161),(-39,161,837,1171),
         (42,169,829,1169),(83,168,838,1143),(127,151,839,1123),(168,137,850,1087),
         (201,113,858,1057),(259,93,857,1038),(295,95,852,1051),(331,99,873,1042),
         (352,84,951,1039),(368,58,958,1011),(383,18,977,989)],
         [(718,94,-115,84),(787,119,-138,97),(863,126,-142,104),(969,123,-146,119),
          (1081,84,-94,56)],step=step,power=2.19)
    clay.add((58,318,1003),(54,54,52),14.)
    clay.add((0,308,871),(80,38,32),9.7)
    clay.add((91,96,924),(77,81,87),17)
    clay.add((76,119,1081),(69,54,54),11)
    clay.add((0,160,1077),(33,54,78),16)
    clay.cavity([(150,931,932),(181,914,947),(224,896,948),(273,892,955),(319,890,955),
                  (351,890,956),(395,892,963)],.00107,4.1)
    clay.passage(325,919,18.86)
    clay.optic(158,1058,41,26.3,.063,.73,99)
    phase('方颅 · 合模雕塑',67,122,'base','02')
    clay.emit();eye_lids(clay,1.025)
    nostrils(clay,63,359,1023,(.501,.747,.569),18.87,13.24,-.17)
    lip_detail(clay,327,84,892,955,10,True)
    for j in [-1,1]:
        # Chase under-eye creases following the convex skin, not a decal on a plane.
        phase(label(j)+' · 睑下细刻',135+(j+1)*3,162+(j+1)*3,'flow','03')
        for k in range(3):
            f=144-k*5;z=1031-k*5.4
            field_crease(clay,[(j*103,f+34,z-2.6),(j*125,f+13,z-6),(j*144,f-6,z-3),
                (j*153,f-24,z+4.4),(j*161,f-44,z+18),(j*163,f-57,z+24)],
                (j*.805,.593,.025),[.9,1.73,1.91,1.49,1.19,.36],copper if k!=1 else bronze,4,-.82,7)
        phase(label(j)+' · 颊面短錾',166+(j+1)*3,188+(j+1)*3,'flow','03')
        for k in range(7):
            f=146-k*2.24;z=976-k*6.66
            field_crease(clay,[(j*146,f,z),(j*153,f-12,z-1.86),(j*157,f-25,z-1.1),
                (j*163,f-47,z+5),(j*161,f-61,z+11)],
                (j*.973,.206,.016),[.24,.861,1.197,.913,.16],bronze if k%3==0 else copper,4,-.412,6)
        # Slender branching antlers and foliate ears of an imperial long.
        phase(label(j)+' · 龙角主枝',137+(j+1)*2,182+(j+1)*2,'flow','03')
        main=[(j*83,-6,1123),(j*102,-34,1187),(j*124,-61,1264),(j*158,-91,1290),(j*186,-134,1326),(j*196,-151,1361)]
        carved(main,[36,27,24,19,12,1.06],[29,27,24,18,12,1.13],(.111*j,1,.161),copper,15,4,lambda a,t:1+.066*cos(a*7+t*4))
        for index,path in enumerate([
            [(j*104,-32,1178),(j*145,-17,1211),(j*177,13,1227),(j*188,22,1270)],
            [(j*146,-84,1283),(j*136,-95,1320),(j*118,-126,1351),(j*126,-137,1373)]]):
            phase(label(j)+' · 龙角分枝 '+str(index+1),151+index*15+(j+1)*2,176+index*15+(j+1)*2,'flow','03')
            carved(path,[19,16,11,.75],[17,14,10,.88],(.19*j,1,.4),copper,12,4)
        phase(label(j)+' · 叶耳与翻边',124+(j+1)*3,152+(j+1)*3,'flow','03')
        pinna([(j*117,25,1054),(j*172,7,1067),(j*210,-26,1099),(j*247,-65,1141),(j*273,-115,1171)],
            [13,36,43,21,1.19],(.45*j,.91,.28),16.1,6.61,divs=19)
        # Long arched brows, whiskers and intertwined ramified cheek fins.
        for k in range(4):
            phase(label(j)+' · 飞眉 '+str(k+1),131+k*3+(j+1)*2,157+k*3+(j+1)*2,'flow','03')
            lock([(j*(28+6*k),179,1081+k*7),(j*74,164,1116+k*8),(j*116,127,1116+k*9),
                (j*148,96,1098+7*k),(j*164,61,1118+7*k),(j*172,29,1143+10*k)],
                 [6,12,13,12,9.7,.68],(j*.6,.739,.16),3,2,.67)
        for k in range(7):
            phase(label(j)+' · 颊鬣 '+str(k+1),189-k*3+(j+1)*2,218-k*3+(j+1)*2,'flow','04')
            z=956+k*18;d=74-16*k
            lock([(j*116,d+53,z-31),(j*164,d,z-14),(j*206,d-47,z-35),
                 (j*215,d-100,z-7),(j*201,d-123,z+31),(j*219,d-166,z+47)],
                 [9,26,28,20,13,1.2],(j*.8,.428,.148),2,2,.665)
        for k in range(5):
            phase(label(j)+' · 垂髯 '+str(k+1),197+k*4+(j+1)*2,228+k*4+(j+1)*2,'flow','04')
            lock([(j*(11+k*17),271-13*k,875+k*2),(j*(12+k*16),298-11*k,837),
                 (j*(9+k*18),280-12*k,799),(j*(16+k*17),265-16*k,756+9*k),(j*(5+k*17),282-13*k,701+14*k)],
                [10,15,11,10,1.27],(.252*j,.96,.15),3,2,.657)
        phase(label(j)+' · 如意卷须',218+(j+1)*3,260+(j+1)*3,'curl','04')
        spline([(j*77,333,980),(j*99,323,984),(j*134,309,1000),(j*175,313,1016),
               (j*222,323,1014),(j*246,333,986),(j*242,344,956),(j*216,351,944),
               (j*202,355,961),(j*215,357,969),(j*218,358,965)],
             [11,9.6,7.4,5.6,5.2,4.8,4.14,3.6,3.19,2.43,.74],copper,14,8)
        phase(label(j)+' · 细点',120+(j+1)*2,134+(j+1)*2,'beads','02')
        for k in range(3):
            for l in range(4):
                q=clay.ray((j*95,245+k*17,981+l*9),(j*.953,.21,.032))
                if q:roundel(q,2.3,2.4,2.1,bronze,7,5)
    for i in range(7):
        phase('背脊鳍刺 '+str(i+1),158+i*4,177+i*4,'flow','03')
        f=118-40*i
        z=clay.ray((0,f,1140),Z)[2]-3.
        t=1-i*.066
        carved([(0,f,z-21),(0,f-15,z+23*t),(0,f-44,z+66*t),(0,f-69,z+90*t)],
               [26,22,14,.74],[19,15,9,.88],(.97,.25,.131),bronze,8,3)
    for k in range(4):
        phase('吻脊细纹 '+str(k+1),105+k*3,124+k*3,'flow','02')
        f=212+22*k;z=1059-k*4
        field_crease(clay,[(-72,f-22,z-31),(-49,f,z-9),(0,f+6,z),(49,f,z-9),(72,f-22,z-31)],
            (0,.291,.967),[.95,4.4,5.79,4.4,.95],copper,3,-1.15)
    phase('引水内膛',91,107,'bud','02')
    nozzle((0,282,919),119,18.39)
    phase('口内承托',93,110,'flow','02')
    carved([(0,148,881),(0,180,894),(0,234,895),(0,268,896),(0,289,892),(0,308,891)],
           [39,51,49,42,31,9],[14,22,15,10,7,1.43],(.0,.0,1.),dark,18,4)
    return groups
