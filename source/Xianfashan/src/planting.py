"""Link individual trunks and leaf geometry, with phase offsets and a mild breeze."""
from pathlib import Path
import random,math,json,os,bpy
from math import pi,tau,sin,cos
import numpy as np
import craft as C
from craft import ROOT,DATA
from evidence import read,sha
MAIN='08　园林 · 枝梢与树影'
GROUPS={
 'front':'植一　牌楼前 · 叠云柏',
 'inside':'植二　中院 · 整形树',
 'court':'植三　螺蛳门前 · 树阵',
 'hill':'植四　山径 · 疏林',
 'bank':'植五　夹墙 · 背衬林',
 'rockery':'植六　山石间 · 松榆',
 'avenue':'植七　方河 · 临水列植',
 'backstage':'植八　分景墙 · 遮挡树',
 'beyond':'景外　林带与远处树影'}
LABELS={'garden':'叠云柏','elm':'舒枝老树','slope':'山柏','grove':'庭柏','woods':'远林杂木'}
def twig_material(mult=1.0,scatter=.25):
    ma=bpy.data.materials.new('植　山林与树篱 · 梢部透光')
    if ma.node_tree is None:ma.use_nodes=True
    ma.diffuse_color=(.103,.155,.061,1.)
    nt=ma.node_tree;nt.nodes.clear()
    def node(name,x,y,lang=''):
        a=nt.nodes.new('ShaderNode'+name);a.location=(x,y);a.label=lang
        return a
    def link(a,b):nt.links.new(a,b)
    v=node('VertexColor',-1100,375,'簇内色阶 · 成熟芽至向阳新梢')
    v.layer_name='梢色'
    info=node('ObjectInfo',-1100,-98,'每个树冠的细微色差')
    gain=node('MapRange',-912,-81)
    gain.inputs[3].default_value=.922*mult;gain.inputs[4].default_value=1.099*mult
    link(info.outputs['Random'],gain.inputs[0])
    tone=node('VectorMath',-624,389,'小枝的底色');tone.operation='SCALE'
    link(v.outputs['Color'],tone.inputs[0]);link(gain.outputs[0],tone.inputs['Scale'])
    bs=node('BsdfPrincipled',-309,479,'蜡质表面')
    link(tone.outputs[0],bs.inputs['Base Color'])
    bs.inputs['Roughness'].default_value=.642;bs.inputs['Specular IOR Level'].default_value=.167
    bs.inputs['IOR'].default_value=1.389
    tr=node('BsdfTranslucent',-275,691,'叠枝之间的逆光')
    boost=node('VectorMath',-537,754)
    boost.operation='MULTIPLY';boost.inputs[1].default_value=(1.27,1.32,.914)
    link(tone.outputs[0],boost.inputs[0]);link(boost.outputs[0],tr.inputs[0])
    mx=node('MixShader',114,557);mx.inputs[0].default_value=scatter
    link(bs.outputs[0],mx.inputs[1]);link(tr.outputs[0],mx.inputs[2])
    out=node('OutputMaterial',376,581);link(mx.outputs[0],out.inputs['Surface'])
    ma['说明']='小枝是真实几何。以疏密变化与弯向形成空隙，新梢色较浅，枝内偏冷。'
    return ma
def mesh(ar,prefix,bark,leaf):
    v,idx,lens,slot,clr=(ar[n]for n in ('co','idx','len','slot','rgb'))
    name='苗圃 · '+prefix
    m=bpy.data.meshes.new(name)
    m.vertices.add(len(v));m.vertices.foreach_set('co',v.ravel())
    m.loops.add(len(idx));m.loops.foreach_set('vertex_index',idx.ravel())
    m.polygons.add(len(lens));m.polygons.foreach_set('loop_start',np.cumsum(lens,dtype='i')-lens)
    m.materials.append(bark)
    if slot.max():m.materials.append(leaf)
    m.polygons.foreach_set('material_index',slot)
    m.polygons.foreach_set('use_smooth',np.ones(len(lens),bool))
    m.update()
    if slot.max():
        data=m.color_attributes.new(name='梢色',type='BYTE_COLOR',domain='POINT')
        # Nursery data is compact fixed point, while freshly grown grasses are already linear floats.
        rgba=np.ones((len(v),4),dtype='f')
        rgba[:,:3]=clr*(1./1024.) if np.issubdtype(clr.dtype,np.integer) else clr
        assert np.isfinite(rgba).all() and .014<float(rgba[:,:3].max())<1.399,(name,clr.dtype)
        data.data.foreach_set('color',rgba.ravel())
        m.color_attributes.active_color_index=0
    assert len(m.polygons)==len(lens)
    return m

def load_mesh(name,material):
    p=ROOT/'assets'/'nursery'/(name+'.npz')
    with np.load(p,allow_pickle=False)as ar:
        bark=C.PACK['pale_bark'if name.startswith(('elm','woods'))else'bark']
        return mesh(ar,name,bark,material)
def breeze(o,index,row):
    stream=random.Random(77116+index*37)
    x,y,z=row['position']
    phase=.076*y+.045*x+stream.uniform(-.66,.65);base=row['template'][:-1]
    k=stream.uniform(.00161,.00287)*(.73 if base=='garden'else 1.253)
    rot=row['rotation'];v=stream.uniform(.015,.0245)
    # All expressions are simple built-in sine functions. No Python script runs at file open.
    for i,weight in enumerate((cos(rot+.54),sin(rot+.54))):
        if abs(weight)<.036:continue
        f=o.driver_add('rotation_euler',i);d=f.driver
        d.type='SCRIPTED'
        d.expression=f'{weight*k:.7f}*(sin(frame*{v:.6f}+({phase:.5f}))+.32*sin(frame*.05736+({phase*1.56:.5f})))'
def build():
    beds=read(DATA/'planting.json')
    source=read(DATA/'nursery.json')
    selection=os.environ.get('XFS_LAYERS','')
    zones=set(selection.split(','))if selection else set(GROUPS)
    for a,z in GROUPS.items():
        if a in zones:C.layer(z,MAIN)
    index={};hist={};count=0
    summer=twig_material(1.094,.292)
    for i,row in enumerate(beds['plants']):
        zone=row['zone']
        if zone not in zones:continue
        name=row['template'];original=name
        if C.MODE=='sketch':
            name=name[:-1]+str(int(name[-1])%2)
            if name.startswith('elm'):name='woods'+name[-1]
            if name.startswith('slope'):name='grove'+name[-1]
        if name not in index:
            index[name]=load_mesh(name,summer)
            assert len(index[name].polygons)==source[name]['faces']
        count+=1;hist[zone]=hist.get(zone,0)+1
        o=bpy.data.objects.new(LABELS[original[:-1]]+f' · {i+1:03d}',index[name])
        C.layer(GROUPS[zone]).objects.link(o)
        C.place(o,row['position'],row['rotation'],row['scale'])
        o['树位']=i+1;o['树模']=name
        if zone not in ('beyond','backstage'):breeze(o,i,row)
        o.display_type='BOUNDS'if zone=='beyond'else 'TEXTURED'
    C.step('Nursery',planted=count,regions=hist,distinct_meshes=len(index))
    if not selection:assert count==beds['count']