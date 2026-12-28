"""Clumped new undergrowth, individually rooted on the same hillside as the published path."""
import bpy, numpy as np
from math import *
import layout as L,craft as C
import groundcover as G
from cultivate import Grove,srgb,rot,Z
from planting import mesh
from understorey import sticker,fern
from mathutils import Vector

def shadow(a):
    # Retain the nursery's per-vertex gradient and variation. Moss and grasses have a subdued underside.
    a['rgb']*=np.array([.797,.931,.981],np.float32)
    return a

def build():
    at=G.ground_sampler()
    grass=bpy.data.materials['植　庭坪和草穗 · 根尖渐变']
    dark=bpy.data.materials['植　林下地被']
    bark=bpy.data.materials['木02　松柏皮']
    zone='园七　坡脚的麦冬与嫩蕨'
    C.layer(zone,G.GROUP)
    cnt=[0,0,0]
    for i in range(5):
        rng=np.random.default_rng(1799237+501*i)
        # Use clustered centres, not rows. Keep entry gaps, masonry and inner gutters clear.
        low=L.RINGS[i+1]+.19; high=L.TRACK_R[i]-.963
        pieces=round((high-low)*(low+high)*pi*(.743 if i<3 else .489))
        a=rng.uniform(0,tau,pieces);r=rng.uniform(low,high,pieces)
        more=372 if i==1 else (187 if i in (0,2)else 91)
        a=np.r_[a,rng.uniform(pi-.914,pi+.866,more)]
        r=np.r_[r,rng.uniform(low,high,more)]
        if i==1:
            a=np.r_[a,rng.uniform(3.536,4.36,364)]
            r=np.r_[r,rng.uniform(high-.815,high,364)]
        def acceptable(r,a,margin):
            return (r>low+margin)&(r<high-margin)&(r*np.abs(np.sin(a-L.gap_axis(i+1)))>1.195+margin)
        mix=np.cos(5.29*r*np.sin(a)+1.87*a)+np.sin(1.435*r+3.53*np.cos(a)*r)+.55*np.sin(r*9.1)
        ok=acceptable(r,a,.069)&(mix>-.81)
        r=r[ok];a=a[ok];mix=mix[ok]
        # Each tuft has a buried heel; blade ends lean at different angles.
        n=rng.integers(4,14,len(r));zz=np.repeat(mix,n)
        rr=np.repeat(r,n)+rng.normal(0,.172,len(zz))
        aa=np.repeat(a,n)+rng.normal(0,.314,len(zz))/rr
        ok=acceptable(rr,aa,.018)
        aa=aa[ok];rr=rr[ok];zz=zz[ok]
        z=np.array([at(x,q)for x,q in zip(rr,aa)])
        xy=np.stack((-rr*np.sin(aa),rr*np.cos(aa)),axis=1)
        sizes=rng.uniform(.102,.279,len(rr))*(1.04+.164*zz)
        g=Grove(rng);G.lawn_grass(g,xy,z-.008,sizes,'slope')
        ar=G.fit_roots(g,at)
        m=mesh(shadow(ar),'新草 %02d'%(i+1),dark,grass)
        o=G.place_patch(m,(0,0,0),0,1,zone,'第%d坡 · 麦冬与抽穗'%(i+1))
        o['丛数']=len(z);cnt[0]+=len(z)
        q=Grove(rng)
        # Broad leaves only beside the strongest clumps, where runoff would pool.
        selected=acceptable(r,a,.223)&(mix>.117)
        roots=np.array([(-d*sin(th),d*cos(th),at(d,th)-.022)for d,th in zip(r[selected],a[selected])])
        if len(roots)<3:continue
        sizes=rng.uniform(.791,1.271,len(roots))
        sticker(q,roots,sizes)
        chosen=rng.random(len(roots))<(.118 if i==1 else .074)
        if chosen.sum():fern(q,roots[chosen],sizes[chosen]*.973)
        m=mesh(shadow(q.finish()),'润坡 %02d'%(i+1),bark,grass)
        o=G.place_patch(m,(0,0,0),0,1,zone,'第%d坡 · 石隙嫩蕨与阔叶'%(i+1))
        o['阔叶丛']=len(roots);o['蕨丛']=int(chosen.sum())
        cnt[1]+=len(roots);cnt[2]+=int(chosen.sum())
    # The lower pane of the pavilion should be readable from the north-west tracking shot.
    # Trim this one tree as a whole. Its trunk stays rooted in the exact surveyed ground.
    tree=bpy.data.objects['山柏 · 602']
    for i in range(3):tree.scale[i]*=.768
    # A less chalky soil colour under the clusters. Do not paint over the existing texture.
    from surfaces import Nodes
    g=Nodes(bpy.data.materials['园02　园中地被'])
    b=g.make('NewGeometry','入土位置',-14,234)
    cloud=g.grain(b.outputs['Position'],.916,4.1,232,178,'坡向与落针')
    moss=g.ramp(cloud,[(.201,(.214,.337,.295)),(.421,(.41,.615,.434)),(.551,(.634,.798,.597)),(.812,(.916,.923,.721))],478,283,'坡地苔色')
    g.apply(g.mul(g.get(g.old),moss,.793,765,233,'林下散射'),g.old)
    print('HILLSIDES',cnt,flush=True)
    return dict(grass=cnt[0],fans=cnt[1],ferns=cnt[2])
