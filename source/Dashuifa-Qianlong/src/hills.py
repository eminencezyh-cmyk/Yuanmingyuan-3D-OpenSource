"""A full-scale, editable terrain mesh outside the garden. See topography.py and docs/terrain.json."""
import bpy,math,numpy as np
from pathlib import Path
import common as g
def material():
    key=g.material('13b　西山与北山 · 林地和远岚','51685C',.951,0,0)
    m=g.mats[key];nt=m.node_tree
    out=next(q for q in nt.nodes if q.type=='OUTPUT_MATERIAL')
    p=nt.nodes.get('Principled BSDF');p.location=(0,404)
    p.inputs['Specular IOR Level'].default_value=.16
    def node(kind,x,y,label=''):
        v=nt.nodes.new('ShaderNode'+kind);v.location=(x,y);v.label=label;return v
    link=nt.links.new
    tex=node('TexCoord',-1200,480)
    noise=node('TexNoise',-932,711,'山地粗植被')
    noise.inputs['Scale'].default_value=.0124;noise.inputs['Roughness'].default_value=.611
    noise.inputs['Detail'].default_value=6.11;noise.inputs['Distortion'].default_value=.114
    link(tex.outputs['Object'],noise.inputs['Vector'])
    ramp=node('ValToRGB',-557,621,'谷地树色')
    for idx,(at,shade)in enumerate(((.183,'263C32'),(.786,'72845A'))):
        el=ramp.color_ramp.elements[idx];el.position=at;el.color=(*g.rgb(shade),1)
    middle=ramp.color_ramp.elements.new(.553);middle.color=(*g.rgb('485A41'),1.)
    link(noise.outputs['Fac'],ramp.inputs[0]);link(ramp.outputs[0],p.inputs['Base Color'])
    r=node('VectorMath',-898,244,'距园心');r.operation='LENGTH'
    link(tex.outputs['Object'],r.inputs[0])
    k=node('Math',-680,191,'消光');k.operation='MULTIPLY';k.inputs[1].default_value=-1./25100.
    link(r.outputs['Value'],k.inputs[0])
    depth=node('Math',-462,183);depth.operation='EXPONENT';link(k.outputs[0],depth.inputs[0])
    haze=node('Math',-257,105,'随距离渐隐');haze.operation='SUBTRACT';haze.inputs[0].default_value=1.
    link(depth.outputs[0],haze.inputs[1])
    from lookdev import fetch
    sky=node('Emission',46,104,'远处天光');sky.inputs['Strength'].default_value=.824
    # Extinction should tend towards the light on the horizon in this viewing direction.
    # Sample the same sky as the World but do not add a second copy of its solar disc.
    unit=node('VectorMath',-667,-184,'由园心向外');unit.operation='NORMALIZE'
    link(tex.outputs['Object'],unit.inputs[0])
    hdr=node('TexEnvironment',-385,-262,'低空散射')
    hdr.image=fetch('kloofendal_48d_partly_cloudy_puresky*hdr')
    link(unit.outputs['Vector'],hdr.inputs['Vector']);link(hdr.outputs['Color'],sky.inputs['Color'])
    mix=node('MixShader',394,337);link(haze.outputs[0],mix.inputs[0])
    link(p.outputs[0],mix.inputs[1]);link(sky.outputs[0],mix.inputs[2])
    link(mix.outputs[0],out.inputs['Surface'])
    return key
def build():
    g.group('G17　园外地形 · 西山及北部山地')
    W=np.load(g.ROOT/'assets/terrain.npz')['xyz']
    nr,nc,_=W.shape
    i=np.arange(nr-1,dtype='i')[:,None]*nc
    j=np.arange(nc,dtype='i')[None,:]
    A=i+j;B=i+((j+1)%nc)
    # Use the shorter diagonal. The samples vary in radial position within each annulus.
    xyz=W.reshape(-1,3)
    use=np.linalg.norm(xyz[A]-xyz[B+nc],axis=-1)<=np.linalg.norm(xyz[A+nc]-xyz[B],axis=-1)
    first=np.stack([A,B,np.where(use,B+nc,A+nc)],axis=-1)
    second=np.stack([np.where(use,A,B),B+nc,A+nc],axis=-1)
    faces=np.concatenate([first.reshape(-1,3),second.reshape(-1,3)],axis=0)
    me=bpy.data.meshes.new('京西山势 · 方位与高程')
    me.vertices.add(len(xyz));me.vertices.foreach_set('co',xyz.reshape(-1))
    me.loops.add(faces.size);me.loops.foreach_set('vertex_index',faces.reshape(-1))
    me.polygons.add(len(faces));me.polygons.foreach_set('loop_start',np.arange(0,faces.size,3,dtype='i'))
    me.polygons.foreach_set('use_smooth',np.ones(len(faces),dtype=bool))
    me.materials.append(g.mats[material()]);me.update()
    o=bpy.data.objects.new('地形 · 北京西北远山与东南平原',me)
    g.col.objects.link(o)
    # Out-of-court terrain should not force View All to reframe the entire province.
    # The render remains enabled. Unhide collection G17 for terrain editing.
    g.col.hide_viewport=True
    o['范围']='场景原点外约 56 千米。近区整平，外缘采用现代地形校准方向与角度。'
    o['来源']='Skadi via AWS Open Data. Global GMTED2010 and SRTM terrain data courtesy of the U.S. Geological Survey. ETOPO1 · NOAA.'
    o['高程依据']='docs/terrain.json · 远山近似高程，非园址考古测量'
    o.visible_shadow=False
    o.visible_diffuse=False
    # The airlight is an approximation. It does not illuminate the court.
    me.materials[0].cycles.emission_sampling='NONE'
    print('LANDSCAPE',len(xyz),len(faces),flush=True)
    return o
