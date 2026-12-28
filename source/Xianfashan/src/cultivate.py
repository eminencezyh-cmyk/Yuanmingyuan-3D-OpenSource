"""Nursery of modelled sprigs. The branch mesher is adapted from our Dawn production.
Repeated templates are shared, but trunk bend, buds and neighbouring foliage have individual variation.
"""
from pathlib import Path
from math import pi,tau,sin,cos,sqrt
import os,sys,time,json
import numpy as np
BASE=Path(__file__).resolve().parents[1]
Z=np.array((0.,0.,1.));X=np.array((1.,0.,0.));Y=np.array((0.,1.,0.))
def norm(a):
    return np.linalg.norm(a,axis=-1,keepdims=True)
def unit(a):return a/np.maximum(1.e-10,norm(a))
def rot(v):
    return np.stack((np.cos(v),np.sin(v),0*v),-1)
def lateral(v,axis=Z):
    q=np.broadcast_to(axis,v.shape)
    q=np.where(np.abs(np.sum(q*v,axis=-1,keepdims=True))>.978,X,q)
    return unit(np.cross(v,q))
def srgb(rgb):
    v=np.asarray(rgb,dtype='f')/255.
    return np.where(v<.04045,v/12.92,((v+.055)/1.055)**2.4)
def cb(x):return np.clip(x,0.,1.)
def at(a,t=0.):return np.asarray((cos(a),sin(a),t))
class Grove:
    def __init__(self,rng):
        self.rng=rng;self.n=0;self.cuts=[];self.vert=[];self.rgb=[];self.idx=[];self.sizes=[];self.slot=[]
    def add(self,verts,faces,colors,mat=1):
        pts=np.asarray(verts,'f').reshape(-1,3);self.vert.append(pts)
        self.rgb.append(np.broadcast_to(colors,pts.shape).astype('f',copy=False))
        for f in faces:
            face=np.asarray(f,dtype=np.int32)
            self.idx.append(face.flatten()+self.n)
            self.sizes.append(np.full(len(face),face.shape[1],dtype=np.int32))
            self.slot.append(np.full(len(face),mat,dtype=np.int32))
        self.n+=len(pts)
    def wood(self,pts,radii,sides=5,grain=0.):
        pts=np.array(pts,dtype='f').reshape(-1,len(radii),3)
        n,m=pts.shape[:2];s=sides;k=np.arange(n*m*s,dtype='i').reshape(n,m,s)
        tangent=unit(np.gradient(pts,axis=1))
        # Parallel transport from the root avoids the seam of a changing reference up direction.
        u=[lateral(tangent[:,0])]
        for j in range(1,m):
            v=u[-1];t=tangent[:,j]
            u.append(unit(v-t*(t*v).sum(-1,keepdims=True)))
        a=np.stack(u,axis=1);b=np.cross(tangent,a)
        angle=np.arange(s)[None,None,:,None]*(tau/s)
        rr=np.asarray(radii,dtype='f')
        if rr.ndim==1:rr=rr[None,:,None,None]
        else:rr=rr.T[:,:,None,None]
        rr=rr*(1.+grain*np.cos(7.*angle+np.arange(m)[None,:,None,None]*.28)+grain*.47*np.sin(11.*angle))
        grid=pts[:,:,None,:]+rr*(a[:,:,None,:]*np.cos(angle)+b[:,:,None,:]*np.sin(angle))
        r=np.roll(k,-1,axis=2)
        faces=np.stack((k[:,:-1],r[:,:-1],r[:,1:],k[:,1:]),-1).reshape(-1,4)
        self.add(grid,[faces,k[:,0,::-1],k[:,-1]],np.array([[.045,.025,.013]],'f'),0)
    def sprays(self,root,tip,vigor,season,tone=1.,heavy=1.,pairs=5):
        rng=self.rng;N=len(root)
        def rand(a,b,n=N):return rng.uniform(a,b,(n,1))
        v=tip-root;axis=unit(v);u=lateral(axis);w=np.cross(axis,u)
        theta=rand(0.,tau)
        u0=u*np.cos(theta)+w*np.sin(theta);w0=np.cross(axis,u0)
        bend=u0*rand(-.011,.013)+w0*rand(-.012,.012)
        light=cb(.255+.445*vigor+rand(-.192,.14)+.071*season)
        base=srgb((46,64,47))*(1-light)+srgb((98,122,64))*light
        tint=np.array((.95,.99,1.11))+(np.array((1.11,1.02,.85))-np.array((.95,.99,1.11)))*rand(0,1)
        base*=tint*rand(.802,1.176)*tone
        sun=cb((vigor-.28)*.728+rand(-.09,.54))
        yellow=srgb((149,164,81))
        top=(base*(1.-.41*sun)+yellow*.41*sun)*rand(.97,1.174)
        # Rachis visible among obliquely divergent, gently curved, scale-bearing twigs.
        def strip(foot,mid,end,width,normals,c0,c1):
            t=unit(end-foot)
            right=unit(np.cross(t,normals))
            delta=width*right
            p=np.stack([foot-delta*.42,foot+delta*.42,mid+delta,end,mid-delta],1)
            ids=np.arange(5*len(p),dtype='i').reshape(-1,5)
            cols=np.stack([c0,c0,c0*.54+c1*.46,c1,c0*.35+c1*.65],1)
            self.add(p,[ids[:,(0,1,2,4)],ids[:,(4,2,3)]],cols.reshape(-1,3))
        strip(root,root+.56*v+bend,tip,rand(.0042,.0081)*heavy,w0,base*.636,top)
        for j in range(pairs):
            z=(.08+.72*j/pairs)+rand(-.037,.037)
            for sign in (-1.,1.):
                p=cb(z+rand(-.038,.042))
                a=root+v*p+bend*4*p*(1.-p)
                az=.43*j+rand(-.55,.58)
                out=(np.cos(az)*u0+np.sin(az)*w0)*sign
                normdir=unit(np.cross(axis,out))
                reach=rand(.144,.254)*(1.-.065*j)
                push=rand(.26,.4)*(1.-.105*j)
                d=(v*push+out*norm(v)*reach+Z*rand(.002,.014))
                b=a+d*.445+out*rand(.001,.006)+normdir*rand(-.003,.004)
                t=a+d+normdir*rand(-.004,.006)
                roll=rand(-.96,.96)
                normdir=np.cos(roll)*normdir+np.sin(roll)*out
                strip(a,b,t,rand(.0033,.0062)*heavy,normdir,base*rand(.64,.95),top*rand(.893,1.128))
    def finish(self):
        ar={k:np.concatenate(v)for k,v in [('co',self.vert),('idx',self.idx),('len',self.sizes),('slot',self.slot),('rgb',self.rgb)]}
        assert np.isfinite(ar['co']).all()and np.isfinite(ar['rgb']).all()
        assert ar['idx'].min()==0 and ar['idx'].max()==len(ar['co'])-1 and ar['len'].sum()==len(ar['idx'])
        return ar
from evidence import write,read,sha
from math import atan2
OUT=BASE/'assets'/'nursery'
def between(x,y,t):
    return x+(y-x)*t
def trunk(g,rng,H,R,N,lean=.18,roots=True):
    v=at(rng.uniform(0,tau))*lean
    t=np.linspace(0,1,N);offset=rng.normal(0.,1.,(4,3));offset[:,2]=0
    sampling=np.stack([np.interp(t,np.array([0.,.34,.67,1.]),offset[:,k])for k in range(3)],1)
    centers=v*t[:,None]**1.76+sampling*t[:,None]*lean*.57+Z*(H*t-.121)[:,None]
    centers[0,2]=-.585
    radii=R*(.058+.942*(1-t)**.777);radii[0]*=1.631;radii[1]*=1.171
    g.wood([centers],radii,16,.062)
    if roots:
        A=[]
        for i in range(5):
            x=at(tau*i/5.+rng.uniform(-.187,.2))
            p=centers[1].copy();p[2]=.036
            A.append([p+Z*R*1.46,p+x*R*1.32,p+x*R*2.85-Z*.081,p+x*R*3.734-Z*.24])
        g.wood(A,[R*.55,R*.47,R*.28,R*.079],8,.096)
    def point(h):
        i=np.searchsorted(centers[:,2],h);i=min(max(1,i),N-1)
        return between(centers[i-1],centers[i],(h-centers[i-1,2])/(centers[i,2]-centers[i-1,2]))
    return point
def topiary(seed,k):
    """Clipped teardrop crowns: one lower cushion, one slightly offset cushion and a pointed leader."""
    H=2.954;g=Grove(np.random.default_rng(seed));rng=g.rng
    center=trunk(g,rng,2.948,.0641,18,.056)
    major=[];small=[];shoots=[];vigor=[];tips=[]
    for j,(z,h,r,N)in enumerate([(.726,.322,.879,121),(1.378,.342,.799,105),(2.205,.713,.665,136)]):
        z+=rng.uniform(-.036,.036);h*=rng.uniform(.944,1.021);r*=rng.uniform(.968,1.05)
        offset=rng.uniform(0,tau);uv=at(offset)
        def aim(a,m):
            m=float(np.clip(m,-.993,.993))
            # A tear-shaped top and two softer cloud layers.
            rr=r*max(.009,1.-m*m)**(.62 if j==2 else .41)*(1.-m*(.337 if j==2 else .081))
            rr*=1.+.033*sin(5*a+offset)+.024*cos(8*a-m+2.222*k)+.022*sin(4*a+m*3.6)
            return center(z)+at(a)*rr+Z*(m*h+.026*sin(3*a+offset))+uv*(.061*m)
        for v in range(N):
            a=v*2.399963+offset
            m=2.*(v+.5)/N-1
            tip=aim(a,m)
            base=center(max(.281,z-.295+min(0,m)*h*.37))
            mid=between(base,tip,.38)-Z*rng.uniform(.057,.113)+at(a+.5*pi)*rng.uniform(-.099,.099)
            end=between(mid,tip,.65)
            major.append([base,mid,end])
            for j2 in range(3):
                arc=a+(.126*(j2-1)+rng.uniform(-.063,.074))
                high=m+rng.uniform(-.14,.14)
                peak=aim(arc,high)
                fork=between(mid,end,rng.uniform(.37,.99))
                q=between(fork,peak,.51)+Z*rng.uniform(-.051,.062)
                stop=between(q,peak,.42)
                small.append([fork,q,stop])
                for s in (-1.,1.,0.):
                    v0=aim(arc+s*rng.uniform(.04,.101),high+rng.uniform(-.119,.134))
                    leaf=v0+Z*rng.normal(0,.028)+at(arc)*rng.uniform(-.074,.025)
                    start=stop if s else q
                    shoots.append(start);tips.append(leaf)
                    vigor.append(float(np.clip(.53+.26*high+.043*j+rng.uniform(-.162,.178),.09,.99)))
    g.wood(major,[.0158,.0091,.0035],7,.043)
    g.wood(small,[.0068,.0046,.002],5)
    g.sprays(np.asarray(shoots),np.asarray(tips),np.array(vigor)[:,None],1,tone=rng.uniform(.954,1.146),heavy=1.49)
    return g.finish(),dict(sprigs=len(tips),form='clipped')
def conifer(seed,k,far=False):
    g=Grove(np.random.default_rng(seed));rng=g.rng
    H=6.5;center=trunk(g,rng,6.58,.137,21,.211,not far)
    primary=[];secondary=[];shoots=[];tips=[];vigor=[]
    rang=rng.uniform(.875,1.152)
    groups=43 if not far else 25
    for j in range(groups):
        t=(j+.626)/(groups+.28)
        a=2.39996*j+.315*k+rng.uniform(-.176,.197)
        # Swept branch skeleton. Higher branches are shorter and angle upward.
        z=.924+5.131*t+rng.uniform(-.177,.153)
        p=center(z);w=at(a);v=at(a+pi*.5)
        length=(1.-t**1.53)**.64*rng.uniform(.961,1.498)*rang
        elev=rng.uniform(.236,.586)+.208*t
        if j>=groups-3:elev=.478
        knee=p+w*length*.371+Z*(.105*elev+rng.uniform(-.153,.097))+v*rng.uniform(-.154,.151)
        elbow=p+w*.736*length+Z*(.43*elev+rng.uniform(-.149,.056))+v*rng.uniform(-.098,.094)
        end=p+w*length+Z*elev
        primary.append([p,knee,elbow,end])
        for m in range(13 if not far else 8):
            u=(m+.31)/13. if not far else (m+.41)/8.
            root=between(knee,elbow,u*2)if u<.5 else between(elbow,end,(u-.5)*2)
            spread=rng.uniform(.103,.466)*(1.004-.54*u)*(1.-.54*t)
            v0=v*spread*(1. if m%2 else -1.)
            final=root+w*rng.uniform(.059,.177)+v0+Z*rng.uniform(.076,.372)
            curve=between(root,final,.667)-Z*.083
            secondary.append([root,curve,final])
            for i in range(9 if not far else 7):
                f=rng.uniform(.116,.995)
                a0=between(root,curve,f/.663)if f<.663 else between(curve,final,(f-.663)/.337)
                b=unit(at(a+rng.normal(0,.865))*rng.uniform(.3,1.191)+Z*rng.uniform(.016,1.11)+v0*2.258)
                shoots.append(a0);tips.append(a0+b*rng.uniform(.145,.349))
                vigor.append(np.clip(.297+.331*f+t*.146+rng.uniform(-.266,.17),.09,.97))
    g.wood(primary,[.046,.033,.021,.007],8 if not far else 5,.054)
    g.wood(secondary,[.0126,.0089,.002],5)
    g.sprays(np.asarray(shoots),np.asarray(tips),np.array(vigor)[:,None],k%3,rng.uniform(.898,1.168),1.442 if not far else 2.451,5 if not far else 3)
    return g.finish(),dict(sprigs=len(tips),form='open'if not far else 'copse')
def broadleaf(seed,k,short=False):
    g=Grove(np.random.default_rng(seed));rng=g.rng
    H=8.713;center=trunk(g,rng,H,.231,20,.621,False)
    bough=[];twigs=[];fans=[]
    groups=23 if not short else 16
    for i in range(groups):
        t=i/(groups-1.);a=i*2.399963+rng.uniform(-.407,.394)+k*.1
        radial=at(a);perp=at(a+pi*.5)
        start=center(1.566+t*5.05)
        tip=start+radial*((1-t*.69)*rng.uniform(2.121,3.608))+Z*rng.uniform(1.58,3.322)
        bend=between(start,tip,.29)+perp*rng.uniform(-.416,.566)-Z*.178
        b=between(start,tip,.677)+perp*rng.uniform(-.462,.258)+Z*.124
        bough.append([start,bend,b,tip])
        for j in range(11 if not short else 9):
            d=1 if j%2 else -1
            f=rng.uniform(.057,.974)
            q=between(bend,b,f/.54)if f<.54 else between(b,tip,(f-.54)/.46)
            p=radial*rng.uniform(.134,1.073)+perp*rng.uniform(.314,1.32)*d+Z*rng.uniform(-.307,1.374)
            k0=q+p;half=q+p*.589+radial*.189-Z*.167
            twigs.append([q,half,k0])
            for n in range(6 if not short else 5):
                a0=between(q,half,rng.uniform(.396,.993))if n%3==0 else between(half,k0,rng.uniform(.021,.958))
                d=unit(.29*radial+at(rng.uniform(0,tau),rng.uniform(-.52,1.15)))
                fans.append([a0,a0+d*.369+.057*Z,a0+d*.66+Z*rng.uniform(-.221,.167)])
    g.wood(bough,[.096,.076,.038,.013],8 if not short else 6,.066)
    g.wood(twigs,[.029,.015,.006],5)
    g.wood(fans,[.011,.0062,.0012],4)
    A=np.asarray(fans);N=len(A)
    count=22 if not short else 15
    J=np.repeat(np.arange(N),count)
    a,b,c=A[J,0],A[J,1],A[J,2]
    def uniform(x,y):return rng.uniform(x,y,(len(J),1))
    h=uniform(.088,1.)
    X0=np.where(h<.5,between(a,b,2*h),between(b,c,2*h-1))
    k0=unit(c-a);e=lateral(k0);f=np.cross(k0,e)
    angle=np.arange(len(J))[:,None]*2.39996+uniform(-.63,.63)
    l=unit(k0*uniform(.04,1.51)+np.cos(angle)*e+np.sin(angle)*f+uniform(-.61,.35)*Z)
    vec=l*uniform(.097,.231)*(1.391 if short else 1.)
    perp=lateral(l)
    roll=uniform(-1.058,1.137);perp=perp*np.cos(roll)+np.cross(l,perp)*np.sin(roll)
    wing=perp*norm(vec)*uniform(.231,.431)
    arch=np.cross(l,wing)*.226
    nodes=np.stack((X0,X0+vec*.37+wing*.918,X0+vec*.688+wing*.758,X0+vec-Z*(.017+.021*h),
         X0+vec*.698-wing*.801,X0+vec*.37-wing,X0+vec*.446+arch),1)
    ids=np.arange(len(J)*7,dtype='i').reshape(-1,7)
    bands=[ids[:,(0,1,6)],ids[:,(1,2,3,6)],ids[:,(6,3,4,5)],ids[:,(6,5,0)]]
    assert X0.shape==(len(J),3) and h.shape==(len(J),1)
    coord=cb(uniform(.05,.817)+.136*h+X0[:,2:3]*.0086)
    assert coord.shape==(len(J),1)
    warm=(k%4==2)
    base=srgb((56,73,42))*(1-coord)+srgb((128,140,68)if not warm else (155,143,65))*coord
    target=base*uniform(1.081,1.507)
    colors=np.stack([base*.74,base*.91,target*.93,target,base*1.031,base*.76,target*.991],1)
    g.add(nodes,bands,colors.reshape(-1,3))
    return g.finish(),dict(sprigs=N,leaves=len(J),form='deciduous')
def run():
    OUT.mkdir(exist_ok=True,parents=True)
    record={}
    for j,(key,count,func)in enumerate([('garden',4,topiary),('slope',4,conifer),('grove',3,lambda seed,k:conifer(seed,k,True)),('elm',4,broadleaf),('woods',4,lambda seed,k:broadleaf(seed,k,True))]):
        for k in range(count):
            name=key+str(k);p=OUT/(name+'.npz')
            seed=11693+j*3477+k*1511
            t=time.time();a,info=func(seed,k)
            x=a['co']
            info.update(seed=seed,vertices=len(x),faces=len(a['len']),height=round(float(x[:,2].max()),4),radius=round(float(norm(x[:,:2]).max()),4))
            a['rgb']=(np.clip(a['rgb']*1024,0,65535)+.5).astype('uint16')
            np.savez_compressed(p,**a)
            info['sha256']=sha(p);record[name]=info
            print(name,info['faces'],info['height'],info['radius'],round(time.time()-t,3),flush=True)
            del x,a
    write(BASE/'docs/nursery.json',record)
if __name__=='__main__':run()