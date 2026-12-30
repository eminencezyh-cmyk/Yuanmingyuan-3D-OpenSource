"""Editable branching meshes from our Yuanmingyuan nursery. Individual tints per tree and twig."""
from pathlib import Path
import random,math,json,os,bpy
from math import pi,tau,sin,cos
import numpy as np
import craft as C
from craft import ROOT,DATA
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
    if not slot.min():m.materials.append(bark)
    if slot.max():m.materials.append(leaf)
    m.polygons.foreach_set('material_index',slot if not slot.min() else np.zeros_like(slot))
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

def silk_leaf(source):
    """Finer breakup on the nearest hanging shoots. Only these trees need the extra wax and vein layers."""
    from palette import Net
    ma=source.copy();ma.name='叶　龙爪槐 · 透光与叶肉'
    nt=ma.node_tree
    def node(t,x,y,n):
        a=nt.nodes.new('ShaderNode'+t);a.location=(x,y);a.label=n;return a
    bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
    tr=next(n for n in nt.nodes if n.type=='BSDF_TRANSLUCENT')
    tex=node('TexCoord',-1894,-488,'固定在叶片的坐标')
    mult=node('VectorMath',-1681,-422,'组织尺度');mult.operation='MULTIPLY'
    mult.inputs[1].default_value=(1.158,.973,1.)
    nt.links.new(tex.outputs['Object'],mult.inputs[0])
    dim=node('TexNoise',-1411,-534,'叶绿素疏密');nt.links.new(mult.outputs[0],dim.inputs[0])
    dim.inputs['Scale'].default_value=112.;dim.inputs['Detail'].default_value=2.566
    dot=node('TexNoise',-1114,-986,'气孔与叶面');nt.links.new(mult.outputs[0],dot.inputs[0])
    dot.inputs['Scale'].default_value=816.;dot.inputs['Detail'].default_value=2.1
    x=node('MapRange',-1050,-312,'细小黄斑')
    for j,k in enumerate([.231,.717,.521,1.167],1):x.inputs[j].default_value=k
    nt.links.new(dim.outputs[0],x.inputs[0])
    d=node('VectorMath',-722,-118,'表面过渡');d.operation='SCALE'
    nt.links.new(bs.inputs['Base Color'].links[0].from_socket,d.inputs[0]);nt.links.new(x.outputs[0],d.inputs['Scale'])
    nt.links.new(d.outputs[0],bs.inputs['Base Color'])
    bump=node('Bump',-596,-426,'微细褶纹')
    bump.inputs['Strength'].default_value=.273;bump.inputs['Distance'].default_value=.000124
    nt.links.new(dot.outputs[0],bump.inputs['Height']);nt.links.new(bump.outputs[0],bs.inputs['Normal']);nt.links.new(bump.outputs[0],tr.inputs['Normal'])
    bs.inputs['Roughness'].default_value=.539;bs.inputs['Specular IOR Level'].default_value=.225
    return ma
def load_mesh(name,material):
    p=ROOT/'assets'/'nursery'/(name+'.npz')
    with np.load(p,allow_pickle=False)as ar:
        bark=C.PACK['pale_bark'if name.startswith(('elm','woods','pagoda'))else'bark']
        return mesh(ar,name,bark,silk_leaf(material) if name=='pagoda0'else material)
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
