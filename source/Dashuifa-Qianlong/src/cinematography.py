from math import sin,cos,sqrt,atan2,degrees,pi,radians
from pathlib import Path
import json,bpy,sys,os
import numpy as np
from mathutils import Vector as V
from bpy_extras.anim_utils import action_get_channelbag_for_slot
root=Path(__file__).resolve().parents[1]
from flight_path import CUES,N,RATE,trajectory
def aerial(s):
    # Linear distance pass, used very lightly to reduce distant contrast. No cards in front of camera.
    s.view_layers[0].use_pass_mist=True
    mist=s.world.mist_settings;mist.start=18.;mist.depth=238.;mist.falloff='LINEAR'
    tree=bpy.data.node_groups.new('山岚 · 线性景深空气衰减','CompositorNodeTree')
    s.compositing_node_group=tree
    s.render.use_compositing=True
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    a=tree.nodes.new('CompositorNodeRLayers');a.scene=s;a.layer=s.view_layers[0].name;a.location=(-633,178)
    mult=tree.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=.142
    mult.location=(-361,-198)
    m=tree.nodes.new('ShaderNodeMix');m.data_type='RGBA';m.location=(-68,93)
    m.inputs[7].default_value=(.376,.487,.611,1.)
    # Photographic metering lives with the camera. No event hooks or add-ons.
    ev=tree.nodes.new('CompositorNodeExposure');ev.location=(211,143);ev.label='机身曝光补偿 · EV'
    d=ev.inputs[1].driver_add('default_value').driver
    v=d.variables.new();v.name='trim'
    t=v.targets[0];t.id_type='SCENE';t.id=s;t.data_path='camera["meter_ev"]'
    t.use_fallback_value=True;t.fallback_value=0.
    d.type='SCRIPTED';d.expression='trim'
    out=tree.nodes.new('NodeGroupOutput');out.location=(496,151)
    tree.links.new(a.outputs['Image'],m.inputs[6]);tree.links.new(a.outputs['Mist'],mult.inputs[0])
    tree.links.new(mult.outputs[0],m.inputs[0]);tree.links.new(m.outputs[2],ev.inputs[0]);tree.links.new(ev.outputs[0],out.inputs[0])
    s.render.compositor_device='GPU'
def viewpoint(c,name,p,t,lens,shift=0):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);c.objects.link(o)
    d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.clip_end=60500.;d.clip_start=.025;d.lens=lens
    d.shift_y=shift;o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
    o.show_in_front=False;d.display_size=.45
    o['meter_ev']=0.
    o.id_properties_ui('meter_ev').update(default=0.,min=-10.,max=10.,soft_min=-3.,soft_max=8.,description='取景曝光补偿，以级数计。合成节点读活动相机，不改变场景日光。')
    return o
def continuous(s):
    for m in list(s.timeline_markers):s.timeline_markers.remove(m)
    for f,n in CUES:s.timeline_markers.new(n,frame=f)
    c=bpy.data.collections.new('C01　电影摄影机与轨迹');s.collection.children.link(c)
    cam=viewpoint(c,'大水法 · 逐鹿长镜头',(0,-66,6),(0,-12.5,5),36.)
    s.camera=cam
    d=cam.data;d.dof.use_dof=True;d.dof.aperture_blades=9;d.dof.aperture_ratio=1.002
    samples=trajectory()
    for f,(x,y,z,yaw,tilt,lens,focus,aperture) in enumerate(samples,1):
        cam.location=(x,y,z)
        cam.rotation_euler=(pi/2+radians(tilt),0,-radians(yaw))
        d.lens=lens;d.dof.focus_distance=focus;d.dof.aperture_fstop=aperture
        cam.keyframe_insert('location',frame=f)
        cam.keyframe_insert('rotation_euler',frame=f)
        d.keyframe_insert('lens',frame=f)
        d.keyframe_insert('dof.focus_distance',frame=f)
        d.keyframe_insert('dof.aperture_fstop',frame=f)
    for o in (cam,d):
        ad=o.animation_data
        curves=action_get_channelbag_for_slot(ad.action,ad.action_slot).fcurves
        for fc in curves:
            for kp in fc.keyframe_points:kp.interpolation='LINEAR'
    path=bpy.data.curves.new('三景拍摄路径 · 米','CURVE');path.dimensions='3D'
    p=path.splines.new('POLY');p.points.add(N-1)
    p.points.foreach_set('co',np.c_[samples[:,:3],np.ones(N)].astype('f').reshape(-1))
    o=bpy.data.objects.new('轨迹 · 隐藏以免遮挡',path);c.objects.link(o);o.hide_viewport=True;o.hide_render=True
    docs=root/'work'/'review';docs.mkdir(parents=True,exist_ok=True)
    np.savetxt(docs/'lens.csv',np.c_[np.arange(1,N+1),np.arange(N)/RATE,samples],header='frame,seconds,x,y,z,pan,tilt,lens,focus,aperture',fmt='%.7f',comments='',delimiter=',')
    cam['摄影机']='全画幅 36 毫米，16 比 9，24 格。逐帧参数烘焙，24 分之一秒内位置连续插值。'
    # Shorter exposure for the lateral pass keeps the stag, antlers and falling water legible.
    for t,h in [(0.,.409),(9.,.376),(15.,.293),(19.,.228),(22.,.154),(24.3,.118),(26.1,.081),
                (32.2,.08),(37.88,.082),(39.3,.099),(42.7,.189),(47.3,.235),(50.91,.288),(54.,.27),(59.91,.404)]:
        s.render.motion_blur_shutter=h
        s.keyframe_insert('render.motion_blur_shutter',frame=round(t*24)+1)
    s.frame_set(227)
    return cam
def build(s):
    continuous(s);fixed(s);aerial(s)

def fixed(s):
    from inspection_views import VIEWS,METER_EV
    from craft import local
    c=bpy.data.collections.new('C02　定点观察 · 二十六站');s.collection.children.link(c)
    for i,(label,p,t,lens)in enumerate(VIEWS):
        cam=viewpoint(c,'观 %02d　%s'%(i+1,label),local(*p),local(*t),lens)
        cam['meter_ev']=METER_EV.get(i+1,0.)
        cam['取景中心']=local(*t);cam['用途']='切换活动相机查看。不会更改电影摄影机曲线。'
    (root/'docs'/'cameras.json').write_text(json.dumps([dict(id=i+1,name=n,eye=local(*p),target=local(*t),lens=f,meter_ev=METER_EV.get(i+1,0.))for i,(n,p,t,f)in enumerate(VIEWS)],ensure_ascii=False,indent=2),encoding='utf-8')
