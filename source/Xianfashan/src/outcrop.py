"""Pierced stone on both sides of the crescent. Each piece has a real back and a buried root."""
import numpy as np
from math import *
import os,bpy
import craft as C
from craft import PACK,ROOT,DATA
from evidence import read,sha
from palette import start,srgb
MAIN='06　石景 · 螺蛳牌楼夹景'
GROUPS={'rocks':'石一　太湖石峰 · 钻透与皱褶','feet':'石二　石脚过渡','backs':'石三　夹墙叠嶂'}
def mineral():
    m,g,b,o=start('园06　玲珑山石 · 苔痕与水线','karst','8e907c',.694)
    if C.MODE=='sketch':return m
    p=g.node('NewGeometry',-1781,248)
    attr=g.node('Attribute',-1570,850,'表面凹凸 · 岩穴向内转暗');attr.attribute_name='藏阴'
    shade=attr.outputs['Fac']
    depth=g.ramp(shade,[(.11,(1.,.992,.94,1.)),(.52,(.75,.766,.712,1.)),(.91,(.28,.312,.271,1.))],-1219,867)
    v=g.times(p.outputs['Position'],(.659,.631,.795),-1574,191)
    rough=g.photo(v,'worn_rock_natural_01_diff_2k.jpg',-1334,612)
    moss=g.photo(v,'rock_pitted_mossy_diff_2k.jpg',-1334,274)
    stone=g.mix(rough,(.581,.777,.948,1.),.862,-1038,583,'MULTIPLY','日照灰白石面')
    broad=g.noise(p.outputs['Position'],1.11,5.,-1568,-209,.683,.916).outputs[0]
    fiber=g.ramp(broad,[(.31,'434536'),(.66,'cad0a9')],-1022,-115)
    spot=g.mix(broad,shade,.372,-1055,143)
    wet=g.ramp(spot,[(.332,(.035,.035,.035,1.)),(.653,(.816,.816,.816,1.))],-763,208)
    tex=g.mix(stone,moss,wet,-401,424)
    filter=g.mix(tex,fiber,.254,-177,439,'MULTIPLY')
    result=g.mix(filter,depth,.813,145,416,'MULTIPLY','洞内深色矿物')
    # A damp foot, a much cooler grey under the patina, and ridges that catch the individual pits.
    z=g.node('SeparateXYZ',-1220,-916);g.hook(p.outputs['Position'],z.inputs[0])
    drift=g.node('Math',-951,-968);drift.operation='MULTIPLY_ADD'
    g.hook(broad,drift.inputs[0]);drift.inputs[1].default_value=.763;g.hook(z.outputs['Z'],drift.inputs[2])
    toe=g.ramp(drift.outputs[0],[(.34,(.218,.294,.173,1.)),(.84,(.918,.961,1.181,1.))],-641,-881)
    exposed=g.mix(result,toe,.866,374,579,'MULTIPLY','结露的石足与高处灰骨')
    scale=g.noise(p.outputs['Position'],31.,4.6,-918,-1301,.68,.8).outputs[0]
    crust=g.ramp(scale,[(.225,(.201,.238,.195,1.)),(.514,(.804,.911,.965,1.)),(.71,(1.62,1.68,1.69,1.))],-601,-1219)
    out=g.mix(exposed,crust,.637,620,491,'MULTIPLY')
    g.hook(out,b.inputs['Base Color'])
    coarse=g.photo(v,'rock_pitted_mossy_disp_1k.jpg',-956,-436,'Non-Color')
    fine=g.noise(p.outputs['Position'],236.,2.,-657,-616,.611).outputs[0]
    n=g.bump(coarse,.713,.038,-189,-321)
    n=g.bump(scale,.443,.0095,62,-519,n)
    n=g.bump(fine,.578,.00171,313,-273,n)
    g.hook(n,b.inputs['Normal'])
    g.hook(g.ramp(spot,[(.11,(.833,)*3+(1,)),(.688,(.408,)*3+(1,))],347,137),b.inputs['Roughness'])
    return m
def mesh(ar,k,mat):
    v=ar[f'v{k}'];f=ar[f'f{k}'];c=ar[f'c{k}'].astype('f')/255.
    m=bpy.data.meshes.new(f'皱、漏、瘦、透 · 园石 {k+1:02}')
    m.vertices.add(len(v));m.vertices.foreach_set('co',v.reshape(-1))
    m.loops.add(f.size);m.loops.foreach_set('vertex_index',f.reshape(-1))
    m.polygons.add(len(f));m.polygons.foreach_set('loop_start',np.arange(len(f),dtype='i')*3)
    m.materials.append(mat);m.polygons.foreach_set('use_smooth',np.full(len(f),True,bool))
    m.update()
    a=m.attributes.new('藏阴','FLOAT','POINT');a.data.foreach_set('value',c)
    return m
def build():
    stones=read(DATA/'rocks.json');file=ROOT/'assets'/'Limestone.npz'
    assert sha(file)==stones['limestone']
    for col in GROUPS.values():C.layer(col,MAIN)
    mats=mineral()
    with np.load(file,allow_pickle=False)as ar:
        models={};count=0
        for j,info in enumerate(stones['rocks']):
            k=info['stone']
            if C.MODE=='sketch' and k<4:k=3+k%2
            if k not in models:models[k]=mesh(ar,k,mats)
            name=('南'if info['xyz'][0]>0 else '北')+f'岸园石 · {j+1:03}'
            o=bpy.data.objects.new(name,models[k])
            C.layer(GROUPS[info['zone']]).objects.link(o)
            C.place(o,info['xyz'],info['euler'],info['scale']);count+=1
            o['山石样型']=k+1
    assert count==stones['count']
    C.step('Rockery',stones=count,types=len(models))
