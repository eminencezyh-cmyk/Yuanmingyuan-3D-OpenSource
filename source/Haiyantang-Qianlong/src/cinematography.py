"""Continuous dolly programmed on the same metric site as the sculptures. No tracking constraints or look-at flips."""
from math import sin,cos,sqrt,atan2,degrees,pi,radians
from pathlib import Path
import json,bpy,sys,os
import numpy as np
from mathutils import Vector as V
from bpy_extras.anim_utils import action_get_channelbag_for_slot
root=Path(__file__).resolve().parents[1]
N=1440;RATE=24
CUES=[(1,'01　西院 · 由远至近'),(289,'02　石柱与青瓦'),(601,'03　南排至北排'),(913,'04　抱池曲线'),(1201,'05　正午 · 十二口齐发'),(1439,'终景 · 海晏堂')]
# second, xyz in m, yaw from +Y, elevation, lens in mm, focus in m, photographic f-stop.
# Left to right on the plate means north to south. Travel first along the southern seats.
def stations():
    data=[]
    def pos(t,x,y,z,a,b,f,d,stop=7.1):
        data.append([t,x,y,z,a,b,f,d,stop])
    def look(t,x,y,z,atx,aty,atz,f,stop=7.1):
        v=V((atx-x,aty-y,atz-z))
        a=degrees(atan2(v.x,v.y));b=degrees(atan2(v.z,sqrt(v.x*v.x+v.y*v.y)))
        pos(t,x,y,z,a,b,f,v.length,stop)
    look(0,0,-72.106,7.654,0,-13.4,4.094,35.442)
    look(4.2,0,-65.819,6.624,0,-13.9,4.224,35.815)
    look(8.,0,-57.12,5.992,0,-14.43,4.298,34.256)
    look(11.85,0,-46.621,6.053,0,-12.75,4.908,32.654)
    look(14.2,-.308,-38.917,7.328,0,-8.187,6.165,34.563)
    look(16.55,-1.392,-30.589,8.854,.363,-3.676,7.786,38.726,6.3)
    look(18.64,-.741,-24.127,9.051,.79,-1.621,8.349,44.151,6.3)
    look(20.12,1.231,-21.781,8.31,2.123,-1.214,7.398,46.194,6.3)
    look(21.46,2.744,-21.473,7.404,5.326,-2.411,6.172,40.61,6.3)
    pos(22.41,3.757,-22.437,6.609,15.63,-9.47,34.82,13.357,6.3)
    pos(23.37,4.943,-24.117,5.294,27.96,-18.92,28.81,7.58,6.3)
    pos(24.14,6.074,-25.768,4.052,35.52,-21.49,28.632,5.525,5.6)
    look(25.16,6.988,-26.728,2.894,9.438,-23.132,2.002,37.119,5.0)
    look(26.21,6.453,-25.681,2.466,8.086,-22.355,1.991,41.81,5.0)
    look(27.20,5.571,-24.882,2.45,6.807,-21.579,2.031,41.119,5.0)
    look(28.09,4.308,-24.106,2.349,5.561,-20.82,2.039,41.874,5.0)
    look(28.98,2.964,-23.531,2.435,4.33,-20.07,2.012,43.713,5.0)
    look(29.9,1.697,-23.731,2.701,3.043,-19.356,2.001,42.21,5.0)
    look(31.48,0,-24.587,3.051,0,-18.813,3.572,28.063,5.6)
    look(33.06,-1.697,-23.731,2.701,-3.043,-19.356,1.993,42.21,5.0)
    look(33.98,-2.679,-23.401,2.38,-4.33,-20.07,2.113,43.713,5.0)
    look(34.87,-3.622,-23.677,2.285,-5.561,-20.82,1.952,42.818,5.0)
    look(35.76,-4.737,-24.376,2.293,-6.807,-21.579,2.003,42.289,5.0)
    look(36.65,-5.926,-25.315,2.441,-8.086,-22.355,2.027,41.81,5.0)
    look(37.48,-7.304,-26.656,2.837,-9.296,-23.124,1.998,37.819,5.0)
    look(38.48,-9.128,-27.88,3.815,-9.487,-22.991,2.081,31.945,5.6)
    look(39.62,-11.019,-29.391,5.291,-8.117,-22.393,2.096,27.283,6.3)
    look(41.76,-13.023,-33.569,7.796,-2.142,-21.536,2.276,26.971,7.1)
    look(44.12,-10.58,-38.472,10.156,0,-22.422,1.652,25.643,7.1)
    look(47.48,-3.81,-41.882,10.914,0,-22.936,1.611,24.486,7.1)
    look(50.,-.449,-42.017,10.567,0,-22.317,1.837,25.124,7.1)
    look(51.9,0,-43.061,10.659,0,-21.768,2.189,26.517,7.1)
    look(54.3,0,-49.786,11.097,0,-19.473,2.967,29.31)
    look(57.63,0,-61.047,12.565,0,-15.957,3.842,33.207)
    look(59.958333333,0,-65.171,13.265,0,-14.673,3.967,34.521)
    for q in data:
        t=q[0]
        # Maintain a sliver of the carved plinth in the near shots, including the horned silhouettes.
        if 26.18<t<29.5 or 33.3<t<36.84:q[6]*=.927
        if 29.5<=t<30.3 or 32.56<=t<=33.3:q[6]*=.972
    # Ease into the lateral pass and begin the lift with the last seat still in view.
    for q in data:
        t=q[0]
        if 25.2<t<37.6:q[0]+=(t-31.48)*.049
        if 38<t<39:q[0]+=.21
    return np.array(data)
def spline(ctrl,t):
    # C2 cubic, clamped at the dolly ends. Each coordinate has a shared time parameter.
    x=ctrl[:,0];y=ctrl[:,1:];h=np.diff(x)
    n=len(x);A=np.zeros((n,n));b=np.zeros(y.shape);grad=np.diff(y,axis=0)/h[:,None]
    for i in range(1,n-1):
        A[i,i-1:i+2]=(h[i-1],2*(h[i-1]+h[i]),h[i])
        b[i]=6*(grad[i]-grad[i-1])
    A[0,:2]=h[0]*np.array([2,1]);A[-1,-2:]=h[-1]*np.array([1,2])
    b[0]=6*(grad[0]-np.array([0,1.236,-.187,0,0,.134,-1.232,0]))
    b[-1]=-6*grad[-1]
    d=np.linalg.solve(A,b)
    j=np.clip(np.searchsorted(x,t)-1,0,n-2)
    z=(t-x[j])/h[j]
    a=(1-z)[:,None];b=z[:,None]
    f=a*y[j]+b*y[j+1]+((a**3-a)*d[j]+(b**3-b)*d[j+1])*(h[j,None]**2/6)
    return f
def trajectory():
    t=np.arange(N)/RATE
    ctrl=stations()
    f=spline(ctrl,t)
    # Gently damp steering near the two changes in viewing distance, without freezing the path.
    for i in range(f.shape[1]):
        extent=.155 if i<=2 else .252
        k=np.arange(-19,20)/RATE
        w=np.exp(-k*k/(2*extent**2));w/=w.sum()
        a=np.pad(f[:,i],19,'edge');f[:,i]=np.convolve(a,w,'valid')
    f[:,6]=np.maximum(f[:,6],1.983)
    f[:245,0]=0;f[:245,3]=0
    for i in range(245,289):
        a=(i-245)/44;j=a*a*(3-2*a)
        f[i,3]*=j;f[i,0]*=j
    for i in range(1248,N):
        a=max(0,1-(i-1248)/60);j=a*a*(3-2*a)
        f[i,3]*=j;f[i,0]*=j
    return f

def aerial(s):
    # Linear distance pass, used very lightly to reduce distant contrast. No cards in front of camera.
    s.view_layers[0].use_pass_mist=True
    mist=s.world.mist_settings;mist.start=6.;mist.depth=247.;mist.falloff='LINEAR'
    tree=bpy.data.node_groups.new('山岚 · 线性景深空气衰减','CompositorNodeTree')
    s.compositing_node_group=tree
    s.render.use_compositing=True
    tree.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    a=tree.nodes.new('CompositorNodeRLayers');a.scene=s;a.layer=s.view_layers[0].name;a.location=(-633,178)
    mult=tree.nodes.new('ShaderNodeMath');mult.operation='MULTIPLY';mult.inputs[1].default_value=.142
    mult.location=(-361,-198)
    m=tree.nodes.new('ShaderNodeMix');m.data_type='RGBA';m.location=(-68,93)
    m.inputs[7].default_value=(.376,.487,.611,1.)
    out=tree.nodes.new('NodeGroupOutput');out.location=(194,125)
    tree.links.new(a.outputs['Image'],m.inputs[6]);tree.links.new(a.outputs['Mist'],mult.inputs[0])
    tree.links.new(mult.outputs[0],m.inputs[0]);tree.links.new(m.outputs[2],out.inputs[0])
    s.render.compositor_device='GPU'
def viewpoint(c,name,p,t,lens,shift=0):
    d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);c.objects.link(o)
    d.sensor_width=36;d.sensor_fit='HORIZONTAL';d.clip_end=2000.;d.clip_start=.025;d.lens=lens
    d.shift_y=shift;o.location=p;o.rotation_euler=(V(t)-V(p)).to_track_quat('-Z','Y').to_euler()
    o.show_in_front=False;d.display_size=.45
    return o
def fixed(s):
    c=bpy.data.collections.new('C02　考察相机 · 西楼至锡海');s.collection.children.link(c)
    for i,(label,p,t,lens) in enumerate([
        ('正面全景',(0,-64.211,8.714),(0,-13.9,4.059),33.817),
        ('池与石蚌',(.247,-44.82,5.795),(0,-20.582,2.616),25.824),
        ('花台与雕刻',(-12.419,-25.271,9.64),(-1.764,-.774,9.113),42.72),
        ('门与狮',(-5.569,-14.468,6.543),(-.412,-2.801,6.766),26.336),
        ('南排 · 龙与马',(2.761,-25.572,2.751),(6.278,-21.375,2.092),59.484),
        ('北排 · 兔与牛',(-1.199,-23.806,2.537),(-3.849,-19.798,2.026),58.71),
        ('双鱼石蚌',(1.108,-28.203,3.713),(0,-18.698,3.199),25.68),
        ('池前两梯',(-15.511,-32.458,6.472),(-4.682,-18.843,3.524),27.124),
        ('西向回望',(4.112,-13.314,7.185),(-.716,-27.11,1.853),20.5),
        ('西楼俯瞰',(-38.618,-59.327,32.626),(0,-10.835,2.913),32.131),
        ('全址鸟瞰',(-123.761,-13.488,117.623),(0,24.048,2.613),39.207),
        ('水车房与侧庭',(-24.456,19.132,7.123),(-11.465,37.943,3.583),23.144),
        ('南庭回廊',(16.593,20.763,5.232),(4.401,12.623,5.077),22.553),
        ('东面折梯',(0,103.292,9.618),(0,70.328,4.692),23.142),
        ('锡海高台',(-23.167,81.843,31.852),(0,43.733,8.127),26.489),
        ('八字座次与池岸',(.01,-24.554,38.966),(0,-22.206,.162),36.27),
        ('二层门前仰望',(-1.625,-14.793,5.991),(.086,-1.293,9.773),28.212),
        ('南庭花坛',(27.17,35.042,9.072),(10.94,49.346,2.237),22.243),
        ('八角池畔',(25.233,23.727,2.648),(19.618,27.81,1.382),23.445),
        ('水边仰观',(-8.739,-30.055,1.777),(1.526,-17.645,4.143),25.372),
        ('翼楼与水槽',(16.488,-23.982,8.741),(13.017,-2.03,7.012),35.418),
        ('午正水钟',(0,-42.793,10.719),(0,-22.24,2.069),25.983),
        ('铁桂与铜伞',(24.38,59.177,2.375),(19.742,64.319,1.317),25.776),
        ('南庭圆坛',(24.482,41.496,2.473),(20.084,46.246,.992),25.592)]):
        viewpoint(c,'观 %02d　%s'%(i+1,label),p,t,lens)
def continuous(s):
    for m in list(s.timeline_markers):s.timeline_markers.remove(m)
    for f,n in CUES:s.timeline_markers.new(n,frame=f)
    c=bpy.data.collections.new('C01　电影摄影机与轨迹');s.collection.children.link(c)
    cam=viewpoint(c,'海晏堂 · 午正长镜头',(0,-66,6),(0,-12.5,5),36.)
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
    path=bpy.data.curves.new('西院拍摄路径 · 米','CURVE');path.dimensions='3D'
    p=path.splines.new('POLY');p.points.add(N-1)
    p.points.foreach_set('co',np.c_[samples[:,:3],np.ones(N)].astype('f').reshape(-1))
    o=bpy.data.objects.new('轨迹 · 隐藏以免遮挡',path);c.objects.link(o);o.hide_viewport=True;o.hide_render=True
    docs=root/'work'/'review';docs.mkdir(parents=True,exist_ok=True)
    np.savetxt(docs/'lens.csv',np.c_[np.arange(1,N+1),np.arange(N)/RATE,samples],header='frame,seconds,x,y,z,pan,tilt,lens,focus,aperture',fmt='%.7f',comments='',delimiter=',')
    cam['摄影机']='全画幅 36 毫米，16 比 9，24 格。逐帧参数烘焙，24 分之一秒内位置连续插值。'
    # Shorter exposure for the lateral pass keeps the mouths, horns and whiskers legible.
    for t,h in [(0.,.409),(9.,.376),(15.,.293),(19.,.228),(22.,.154),(24.3,.118),(26.1,.081),
                (32.2,.08),(37.88,.082),(39.3,.099),(42.7,.189),(47.3,.235),(50.91,.288),(54.,.27),(59.91,.404)]:
        s.render.motion_blur_shutter=h
        s.keyframe_insert('render.motion_blur_shutter',frame=round(t*24)+1)
    s.frame_set(1378)
    return cam
def build(s):
    continuous(s);fixed(s);aerial(s)
if __name__=='__main__':
    assert bpy.app.background
    s=bpy.context.scene;bpy.context.preferences.filepaths.save_version=0
    for col in list(s.collection.children):
        if col.name[:3] in ('C00','C01','C02'):
            for ob in list(col.objects):bpy.data.objects.remove(ob,do_unlink=True)
            bpy.data.collections.remove(col)
    build(s)
    target=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'work/camera.blend'
    bpy.ops.wm.save_as_mainfile(filepath=str(root/target),compress=True,relative_remap=False)
    print('Lens animation saved',target)
