"""Seeded herb layer. Flats use linked, staggered groups. Each hillside blade follows the actual slope."""
from math import *
import random,os
import numpy as np
import bpy
import layout as L,craft as C
from cultivate import Grove,rot,srgb,Z
from planting import twig_material,mesh
from mound_options import grow_z
from evidence import read
GROUP='07　园圃 · 地被和花叶'
MEADOW='园一　堂前 · 细草和松针'
SLOPE='园二　坡脚 · 芒草与细叶'
STREAM='园三　临池 · 草穗'
BED='园四　石根 · 萱草和细花'
BORDER='园五　门畔 · 散叶'
def lawn_grass(g,xy,h,area,mode='flat'):
    """Bent two-sided blades, individually tapered and weighted to lean along the prevailing draft."""
    rng=g.rng
    n=len(xy)
    if n==0:return
    full=mode!='flat'
    n_blade=(8 if full else 6)
    def bunch(a,b,size=n):return rng.uniform(a,b,(size,1))
    xy=np.asarray(xy,dtype='f')
    root=np.column_stack([xy,np.asarray(h).reshape(-1)])[:,None,:]
    tufts=bunch(.64,1.16)*np.asarray(area).reshape(-1,1)
    root=np.repeat(root,n_blade,axis=1).reshape(-1,3)
    M=len(root)
    grid=np.arange(M*5,dtype='i').reshape(M,5)
    forward=rot((np.repeat(bunch(-pi,pi),n_blade,axis=0)+np.tile(np.arange(n_blade)*2.39998,n)[:,None]+bunch(-.41,.42,M))[:,0])
    side=np.cross(forward,Z)
    tilt=bunch(.0,1.,M)**.741;length=np.repeat(tufts,n_blade,axis=0)*bunch(.806,1.26,M)
    width=length*bunch(.027,.065,M)*(.527 if not full else 1.)
    axis=bunch(-.76,.64,M)
    r=side*np.cos(axis)+np.sin(axis)*(forward*.539+Z*.289)
    attach=.018 if full else .009
    b=root+forward*length*tilt*.074-Z*attach
    if mode=='slope':b=root-Z*attach
    e=root+length*(Z*(1.-.674*tilt)+forward*(.114+.81*tilt))+[.011,.006,0.]
    m=root+(e-root)*.479+length*(Z*(.117+.127*tilt)-forward*.078)
    pos=np.stack([b-width*r*.323,b+width*r*.323,m+width*r*.496,e,m-width*r*.496],1)
    mix=np.repeat(bunch(.061,.987),n_blade,axis=0)
    shade=np.clip(.5+.21*np.sin(3.02*root[:,0:1]+1.473*root[:,1:2])+.16*np.cos(root[:,1:2]*7.09),.11,.87)
    mix=.76*mix+shade*.24
    lo=srgb((55,81,42))if full else srgb((73,89,43))
    hi=srgb((142,156,68))if full else srgb((153,158,75))
    col=(lo*(1.-mix)+hi*mix)*bunch(.761,1.266,M)
    yellow=np.clip((bunch(.0,1.,M)-.903)*9.986,0.,1.)
    col=col*(1.-yellow)+srgb((173,152,87))*yellow
    top=col*bunch(1.116,1.466,M)
    shades=np.stack([col*.398,col*.476,col*.908,top,col],1).reshape(-1,3)
    g.add(pos,[grid[:,[0,1,2,4]],grid[:,[4,2,3]]],shades)
def pine_litter(g,n,scale):
    rng=g.rng
    p=np.column_stack([rng.uniform(-.498,.498,(n,2))*scale,rng.uniform(.0011,.006,n)])
    v=rot(rng.uniform(-pi,pi,n));r=np.cross(v,Z);s=rng.uniform(.031,.089,(n,1))
    col=srgb([137,106,60])[None,:]*rng.uniform(.37,1.41,(n,1))
    q=np.stack([p-v*s*.4,p+r*.0024+Z*.0027,p+v*s*.6,p-r*.0024+Z*.0031],1)
    ids=np.arange(n*4,dtype='i').reshape(-1,4)
    g.add(q,[ids],np.repeat(col,4,axis=0))
def leaf_plumes(g,n):
    """Curved broad leaves with a shallow raised midrib and a few cream or yellow scapes."""
    rng=g.rng
    leader=rot(rng.uniform(0.,tau,n))
    xy=leader*rng.uniform(.0,.32,(n,1))
    sizes=rng.uniform(.21,.474,(n,1));N=17
    root=np.repeat(xy,N,axis=0)
    sizes=np.repeat(sizes,N,axis=0)
    m=n*N
    f=rot(rng.uniform(-pi,pi,m));s=np.cross(f,Z)
    q=np.tile(np.linspace(.02,.92,N),n)[:,None]
    stem=rng.uniform(.7,1.14,(m,1))*sizes
    points=[];colors=[]
    main=srgb((79,115,48))*rng.uniform(.613,1.42,(m,1))
    for j in range(6):
        t=j/5.
        reach=stem*(t**1.4)*(.07+q*.893)
        y=stem*(t*(1.244-.256*q)-q*.841*t*t*t)
        center=root+f*reach+Z*(y-.015)
        wd=(.004+.029*sin((t+.02)*pi*.945))*stem*(.211 if j==5 else 1.)
        leaf=main*(.543+.825*t)+srgb((50,44,18))*t
        points.extend([center+s*wd,center+Z*(wd*.32),center-s*wd]);colors.extend([leaf*.887,leaf*1.13,leaf])
    faces=[];ids=np.arange(m*18,dtype='i').reshape(m,18)
    for j in range(5):
        for u in [0,1]:
            k=j*3+u;faces.append(ids[:,[k,k+1,k+4,k+3]])
    g.add(np.stack(points,1),faces,np.stack(colors,1).reshape(-1,3))
    if n<2:return
    N=n//2
    src=xy[:N];heads=src+Z*rng.uniform(.373,.617,(N,1))+leader[:N]*.081
    mid=src*.59+heads*.41+Z*.026
    g.wood(np.stack([src-Z*.035,mid,heads],axis=1),[.0036,.0028,.0022],5)
    hue=srgb((239,182,80))if rng.random()<.6 else srgb((232,232,196))
    for a in range(6):
        d=rot(np.arange(N)*2.399+tau*a/6)
        v=np.cross(d,Z)
        stem=heads+Z*.011
        up=stem+Z*.034+d*.026
        tip=stem+Z*(.032+.012*sin(a*4.)) + d*.062
        blade=np.stack((heads,stem+v*.0078,up+v*.0146,tip,up-v*.0146,stem-v*.0078),axis=1)
        grid=np.arange(N*6,dtype='i').reshape(N,6)
        colors=np.broadcast_to(hue[None,:],(N*6,3)).copy()
        colors[::6]*=.49;colors[1::6]*=.716;colors[5::6]*=.681
        g.add(blade,[grid[:,[0,1,5]],grid[:,[5,1,2,4]],grid[:,[4,2,3]]],colors)
def make_patch(k,kind,mat):
    g=Grove(np.random.default_rng(92231+1013*k+345*kind))
    if kind==2:leaf_plumes(g,8+k%3)
    else:
        n=int((998 if not kind else 251)*max(.27,C.QUALITY))
        xy=g.rng.uniform(-.501,.501,(n,2))
        weights=.53+.49*np.sin(4.142*xy[:,0]+6.52*xy[:,1]+k)*np.cos(8.14*xy[:,0]+.327*k)
        height=.053 if not kind else .125
        lawn_grass(g,xy,np.zeros(n),height*(.677+.698*weights),'flat'if not kind else'edge')
        pine_litter(g,122 if kind==0 else 71,1.)
    return mesh(g.finish(),'地被 %02d-%02d'%(kind,k),C.PACK['dark'],mat)
def place_patch(thing,p,angle,scale,class_,name):
    o=bpy.data.objects.new(name,thing);C.layer(class_).objects.link(o)
    C.place(o,p,angle,scale)
    o.display_type='BOUNDS'
    # Linked grass is simplified to boxes only in the solid viewport, never in final renders.
    return o
def ground_sampler():
    import mound
    from mathutils.bvhtree import BVHTree
    if mound.SOIL not in C.LAYER:return grow_z
    mass=next(iter(C.LAYER[mound.SOIL].objects));m=mass.data
    # This is the stored U,V mesh before the common ninety degree site rotation.
    a=np.empty((len(m.vertices),3),dtype='f')
    m.vertices.foreach_get('co',a.ravel());m.calc_loop_triangles()
    f=np.empty((len(m.loop_triangles),3),dtype='i');m.loop_triangles.foreach_get('vertices',f.ravel())
    tree=BVHTree.FromPolygons(a,f,all_triangles=True)
    def touch(r,s):
        p,_,_,_=tree.ray_cast((r*cos(s),r*sin(s),9.44),(0.,0.,-1.),10.)
        return p.z if p is not None and p.z>-.29 else grow_z(r,s)
    return touch
def fit_roots(g,terrain):
    # The head of a blade can lean downhill. Anchor its entire bottom edge in the earth,
    # including cases where one end of a wide leaf lands on another triangle of the mesh.
    a=g.finish()
    v=a['co'].reshape(-1,5,3)
    q=v[:,:2,:]
    for i in (0,1):
        tips=q[:,i,:]
        z=np.fromiter((terrain(hypot(float(x),float(y)),atan2(-float(x),float(y)))for x,y in tips[:,:2]),dtype='f',count=len(tips))
        tips[:,2]=np.minimum(tips[:,2],z-.014)
    return a
def slopes(mat):
    grow=ground_sampler()
    # Group plants by the land between two neighbouring bands of pavement.
    total=0
    for i,r in enumerate(L.TRACK_R):
        rand=np.random.default_rng(89937+477*i)
        lo=L.RINGS[i+1]+.21;hi=r-.968
        count=round((hi-lo)*tau*(lo+hi)/2*24.98*C.QUALITY)
        a=rand.uniform(-pi,pi,count);rad=rand.uniform(lo,hi,count)
        keep=rad*np.abs(np.sin(a-L.gap_axis(i+1)))>1.02
        a=a[keep];rad=rad[keep]
        z=np.array([grow(rr,aa)for rr,aa in zip(rad,a)])
        xy=np.stack([-rad*np.sin(a),rad*np.cos(a)],-1)
        flow=np.sin(rad*2.63-.9*a+xy[:,1]*1.73)*np.cos(xy[:,0]*1.326+rad)
        sizes=rand.uniform(.113,.316,len(xy))*(.88+.397*flow)
        g=Grove(rand);lawn_grass(g,xy,z-.016,sizes,'slope')
        m=mesh(fit_roots(g,grow),'坡地 %02d'%(i+1),C.PACK['dark'],mat)
        place_patch(m,(0.,0.,0.),0.,1.,SLOPE,f'第{i+1}坡 · 山草和芒尖')
        total+=len(z)
    import understorey
    understorey.build(mat,grow,GROUP)
    return total
def build():
    z=os.environ.get('XFS_LAYERS','');zones=set(z.split(','))if z else set(('front','hill','inside','court','rockery','bank','avenue','backstage'))
    for c in (MEADOW,SLOPE,STREAM,BED,BORDER):C.layer(c,GROUP)
    mat=twig_material(.94,.27);mat.name='植　庭坪和草穗 · 根尖渐变'
    rng=random.Random(42171)
    counts={};patch={}
    def put(kind,grp,x,y,w,d,h,a=0.,z=-.022):
        k=rng.randrange(9 if C.MODE!='sketch'else 3)
        if (kind,k)not in patch:patch[(kind,k)]=make_patch(k,kind,mat)
        counts[grp]=counts.get(grp,0)+1
        name=['庭坪 · 细草','路畔 · 芒草','花叶 · 萱草'][kind]+f' · {counts[grp]:04}'
        place_patch(patch[(kind,k)],(x,y,z),a,(w,d,h),grp,name)
    def field(grp,l,r,y0,y1,span):
        nx=max(1,round((r-l)/span));ny=max(1,round((y1-y0)/span));dx=(r-l)/nx;dy=(y1-y0)/ny
        for i in range(nx):
            for j in range(ny):
                x=l+(i+.5)*dx;y=y0+(j+.5)*dy
                # Use 180 degree turns only, leaving the path edge straight.
                s=rng.uniform(.85,1.28)
                put(0,grp,x,y,dx*1.007,dy*1.007,s,rng.randrange(2)*pi)
    for d in (-1,1):
        for zone,a,b,inner,outer in [
             ('front',-95.46,-66.113,2.064,29.92),('inside',-56.553,-37.91,2.056,30.37),
             ('court',38.894,57.993,2.517,28.793),('rockery',67.727,86.341,2.191,29.928),
             ('bank',-36.443,-31.513,2.071,29.81),('bank',31.489,37.474,2.54,29.82),
             ('avenue',92.097,243.67,23.274,30.218)]:
            if zone not in zones:continue
            l,r=sorted([d*inner,d*outer])
            grp=MEADOW if zone not in ('avenue','bank')else STREAM
            field(grp,l,r,a,b,3.176 if zone!='avenue'else 4.022)
            k=round((b-a)/1.78)
            for j in range(k):
                y=a+(j+.5)*(b-a)/k+rng.uniform(-.152,.157)
                x=d*(inner+rng.uniform(.147,.333))
                wid=rng.uniform(.226,.511)
                put(1,BORDER,x,y,wid,1.772,rng.uniform(.54,.983),rng.uniform(-.029,.032))
        if 'avenue'in zones:
            for j in range(58):
                x=d*rng.uniform(23.830,26.161);y=rng.uniform(92.877,242.981)
                s=rng.uniform(.64,1.194)
                put(2,STREAM,x,y,s,s,s,rng.uniform(-pi,pi))
        if 'bank'in zones:
            for y in (-32.47,33.27):
                for j in range(22):
                    x=d*(3.29+j*.91)
                    put(2,BED,x,y+rng.uniform(-.591,.61),1.09,1.327,rng.uniform(.58,1.137),rng.uniform(-pi,pi))
    if 'rockery'in zones:
        for i,info in enumerate(read(C.DATA/'rocks.json')['rocks']):
            if info['zone']=='backs':continue
            x,y,_=info['xyz']
            if i%3==0:continue
            q=rng.uniform(.846,1.52)
            put(2,BED,x-copysign(rng.uniform(.723,1.59),x),y+rng.uniform(-.73,.745),q,q,.96*q,rng.uniform(-pi,pi))
    tufts=slopes(mat)if 'hill'in zones else 0
    C.step('Ground cover',slope_tufts=tufts,linked_patches=sum(counts.values()),unique_patches=len(patch))
