"""The Fanghe basin and its east and west cut-stone flights. The water is a solid animated mesh."""
from math import *
from pathlib import Path
import random,bpy,numpy as np
import craft as C
from craft import Batch,SC,res
from layout import BASIN as B,RIVER_W as W,RIVER_E as E,WATER_Z as LEVEL
MAIN='05　方河 · 波光与池岸'
BANK='河一　阶石与驳岸'
POOL='河二　方河水体'
SUB='河三　水下'
EDDY='河四　随波漂叶'
def steps():
    import landing
    landing.steps(W,E,BANK)
def banks():
    b=Batch();j=Batch();a=Batch()
    b.box(0,(W+E)/2,-2.526,2*B+1.,E-W+1.,.561,'bank')
    b.flush('池底 · 沙砾沉积',SUB)
    for s in [-1,1]:
        x=B*s
        a.box(x,(E+W)/2,-1.279,.906,E-W+1.,2.487,'foot')
        a.box(x,(E+W)/2,-.412,1.074,E-W+.802,.936,'stone')
        a.box(x,(E+W)/2,-.111,1.161,E-W+.921,.237,'light')
        a.box(x,(E+W)/2,-.812,1.091,E-W+.974,.228,'shadow')
        a.box(x,(E+W)/2,-.995,1.127,E-W+.993,.161,'foot')
        n=round((E-W)/1.638)
        for k in range(n):
            m=(E-W)/n
            y=W+(k+.5)*m
            j.box(x,y,.082,1.29,m-.012,.145,'walk3'if k%4 else'light')
            j.box(x-s*.535,y,-.434,.07,m-.012,.448,'stone'if k%3 else 'walk')
            j.box(x-s*.561,y,-.933,.037,m-.013,.288,'foot'if k%2 else 'shadow')
        for y in (W,E):
            # Short diagonal sections on all four corner returns.
            t=1 if y==W else -1
            p=[(x-s*2.431,y),(x,y),(x,y+t*3.037)]
            a.plan(p,-2.32,2.388,'stone')
            L=len(j.v)
            j.box(0,0,.071,3.92,.86,.185,'light')
            j.xy_transform(L,atan2(t*3.037,s*2.431),x=x-s*1.2155,y=y+t*1.5185)
    for y,s in ((W,1),(E,-1)):
        a.box(0,y,-1.211,2*B+.332,1.003,2.512,'foot')
        a.box(0,y,-.365,2*B,.98,.802,'stone')
        for d in (-1,1):
            x0=4.462;x1=B-.321;N=11
            for k in range(N):
                l=(x1-x0)/N;xx=d*(x0+l*(k+.5))
                j.box(xx,y,.065,l-.009,1.169,.163,'light'if k%3 else'walk3')
                j.box(xx,y+.458*s,-.41,l-.016,.134,.773,'stone')
    a.flush('池壁 · 连续条石与池角',BANK,bevel=.014,segments=3)
    j.flush('池岸 · 压顶和水位色差',BANK,bevel=.009,segments=3)
def solid():
    # Top, skirt and floor form a closed volume even after displacement.
    nx,ny={'sketch':(50,142),'study':(121,390),'final':(203,706),'detail':(260,890)}[C.MODE]
    gx=np.linspace(-B-.063,B+.063,nx+1,dtype='f');gy=np.linspace(W-.112,E+.112,ny+1,dtype='f')
    if C.MODE in ('final','detail'):
        # The dynamics near the curved water steps are filmed close to the waterline.
        # Refine the actual wave mesh here. Evenly spaced ends keep every top cell aligned.
        def refined(x,left,right):
            return np.asarray([a for i,b in enumerate(x[:-1])for a in ([b,b+(x[i+1]-b)/3,b+2*(x[i+1]-b)/3]if left<b<right else[b])]+[x[-1]],dtype='f')
        gx=refined(gx,-8.97,8.97)
        gy=refined(refined(gy,W-1.,W+8.97),E-8.97,E+1.)
        nx=len(gx)-1;ny=len(gy)-1
    X,Y=np.meshgrid(gx,gy);x=X.ravel();y=Y.ravel()
    a=np.arange((nx+1)*(ny+1),dtype='i').reshape(ny+1,nx+1)
    shore=np.r_[a[0,:-1],a[:-1,-1],a[-1,:0:-1],a[:0:-1,0]]
    z=np.full_like(x,LEVEL)
    verts=np.vstack((np.c_[x,y,z],np.c_[x[shore],y[shore],np.full(len(shore),-2.515,dtype='f')])).astype('f')
    flat=a[:-1,:-1].ravel();surf=np.column_stack((flat,flat+1,flat+nx+2,flat+nx+1)).astype('i')
    bed=np.arange(len(shore),dtype='i')+len(x)
    sides=np.column_stack((shore,bed,np.roll(bed,-1),np.roll(shore,-1))).astype('i')
    loops=np.concatenate((surf.ravel(),sides.ravel(),bed[::-1]))
    m=bpy.data.meshes.new('方河 · 封闭曲面与水底')
    m.vertices.add(len(verts));m.vertices.foreach_set('co',verts.ravel())
    m.loops.add(len(loops));m.loops.foreach_set('vertex_index',loops)
    count=len(surf)+len(shore)+1
    m.polygons.add(count);m.polygons.foreach_set('loop_start',np.arange(count,dtype='i')*4)
    sm=np.ones(count,dtype=bool);sm[len(surf):]=False;m.polygons.foreach_set('use_smooth',sm)
    m.materials.append(C.mat('lake'));m.update(calc_edges=True)
    assert not m.validate(clean_customdata=False)
    obj=bpy.data.objects.new('方河 · 风起涟漪',m)
    C.layer(POOL).objects.link(obj)
    obj['水面标高_m']=LEVEL;obj['风波说明']='四组不同方向的正弦波及两层细波法线。形态为视觉推拟。'
    obj.shape_key_add(name='静水',from_mix=False)
    rng=random.Random(206353)
    t=np.arange(1,SC.frame_end+1,5,dtype='i').tolist()
    if t[-1]!=SC.frame_end:t.append(SC.frame_end)
    phase_profile=[(4.935,.019,31.),(3.173,.0122,83.),(2.202,.0072,121.),(1.492,.0041,-33.)]
    db=np.min(np.vstack((B-np.abs(x),y-W,E-y)),axis=0)
    taper=.352+.648*np.clip(db/3.413,0.,1.)
    tools=[]
    for j,(length,height,angle)in enumerate(phase_profile):
        if C.MODE=='sketch' and j>1:continue
        k=tau/length;theta=radians(angle)
        rx,ry=cos(theta),sin(theta)
        space=k*(x*rx+ry*y)+rng.uniform(0,2*pi)
        omega=sqrt(9.80665*k*tanh(1.21*k))
        for h in (0,1):
            mode=space+pi*.5*h
            v=verts.copy()
            v[:len(x),2]+=height*np.sin(mode)*taper
            f=-height*.329*np.cos(mode)*taper
            v[:len(x),0]+=f*rx;v[:len(x),1]+=f*ry
            key=obj.shape_key_add(name=f'波列 {j+1} · '+('余弦'if h else '正弦'),from_mix=False)
            key.data.foreach_set('co',v.ravel());key.slider_min=-1.;key.slider_max=1.
            for frame in t:
                angle=(frame-1)*omega/SC.render.fps
                key.value=-sin(angle)if h else cos(angle)
                key.keyframe_insert(data_path='value',frame=frame)
            key.value=0. if h else 1.
        tools.append((length,height,round(omega,4)))
    C.step('Water surface',top_vertices=len(x),waves=tools)
    import drift
    drift.build(obj,gx,gy,EDDY)
    return obj
def build():
    for g in [BANK,POOL,SUB,EDDY]:C.layer(g,MAIN)
    banks();steps();solid()