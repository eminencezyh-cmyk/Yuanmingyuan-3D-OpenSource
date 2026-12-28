"""Low-memory viewport. Render collections remain unmodified meshes, with a separate non-rendering display proxy.
Proxy branches sample the real specimen. Mesh, transform and collection sharing stay visible to the artist.
"""
import bpy,math
import numpy as np
import craft as C
from craft import Batch
from planting import MAIN,GROUPS
from groundcover import GROUP
STAND='预览　轻量树冠 · 仅视图'
def substitute(o,label,group):
    # Sample the real leaf envelope; every bin is a small lobe, not a flat billboard.
    ar=np.load(C.ROOT/'assets'/'nursery'/(label+'.npz'),allow_pickle=False)
    points=ar['co']
    f=ar['slot'];starts=np.cumsum(ar['len'],dtype='i')-ar['len']
    foliage=points[ar['idx'][starts[f>0]][::5]]
    height=foliage[:,2].max()
    a=.193 if label.startswith('garden')else (.81 if label.startswith(('woods','elm'))else .421)
    order=np.floor(foliage/[a,a,a*.81]).astype('i')
    labels,key,n=np.unique(order,axis=0,return_inverse=True,return_counts=True)
    key=key.reshape(-1)
    centroids=np.column_stack([np.bincount(key,weights=foliage[:,j])/n for j in range(3)])
    b=Batch();base=height*(.018 if label.startswith('garden')else .0246)
    b.post(0.,0.,-.284,base*1.14,height*.864,'bark',rt=base*.22,n=11)
    rng=np.random.default_rng(18510+int(label[-1]));tall=label.startswith(('elm','woods'))
    for index,(x,y,z)in enumerate(centroids):
        if n[index]<(1 if tall else 2):continue
        r=a*rng.uniform(.473,.739);k=len(b.v)
        size=r*(1.09 if tall else 1.211)
        b.v.extend([(x+r,y,z),(x,y+r,z),(x-r,y,z),(x,y-r,z),(x,y,z+size),(x,y,z-size)])
        b.select(rng.choice(['oak','oak2','oak3']if tall else['pine','crown','needle']))
        for j in range(4):
            b.face((k+j,k+(j+1)%4,k+4),True)
            b.face((k+(j+1)%4,k+j,k+5),True)
    a=b.flush('轻量 · '+label,group)
    a['用途']='编辑预览。渲染时关闭，枝叶由同位置的高精度植栽替换。'
    return a
def build():
    if GROUP in C.LAYER:
        col=C.LAYER[GROUP];col.hide_viewport=True
        for obj in col.all_objects:obj.display_type='TEXTURED'
    if MAIN not in C.LAYER:return
    root=C.LAYER[MAIN]
    objs=list(root.all_objects);cache={};hits={}
    corner=C.layer(STAND);corner.hide_render=True
    for o in objs:
        if o.type!='MESH' or '树模'not in o:continue
        label=o['树模'];o.display_type='TEXTURED'
        if label not in cache:
            child=substitute(o,label,corner);cache[label]=child
        else:
            child=bpy.data.objects.new('轻量 · '+label,cache[label].data)
            corner.objects.link(child)
        child.name='视图 · '+o.name
        child.hide_render=True;child.parent=o;child['对应树位']=o['树位']
        child['对应对象']=o.name
        child.hide_select=True
        hits[label]=hits.get(label,0)+1
    root.hide_viewport=True
    C.step('Viewport',representations=sum(hits.values()),full_trees=len(objs),
           leaf_preview_faces=sum(len(obj.data.polygons)*hits[key]for key,obj in cache.items()))
