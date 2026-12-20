"""Rain over Haiyantang. All coordinates are in metres, times in 60 Hz frame units, focal lengths relative to the long side of a 36 mm portrait gate."""
from pathlib import Path
from math import pi,sin,cos,radians
import bpy,json,csv
from mathutils import Vector as V
from bpy_extras.anim_utils import action_get_channelbag_for_slot
FPS=60
# start/end camera, start/end optical axis, physical lens & f-number, curve mid-point displacement, focus range, easing, max samples. None = follow the focal plane at aim.
X=18.75+20*10.537/44
def shot(end,label,size,move,A,B,U,W,lens,f,curve=(0,0,0),bend=(0,0,0),focus=None,ease=.36,samples=14):
    return dict(end=round(end*FPS),title=label,size=size,move=move,a=A,b=B,u=U,w=W,lens=lens,f=f,curve=curve,bend=bend,focus=focus,ease=ease,samples=samples)
STORY=[
 shot(3.2,'檐下初声','特写','贴檐侧移，焦点沿釉瓦向檐尖落下',
      (X-.976,.672,11.432),(X-.831,.568,11.39),(X-.062,1.159,11.135),(X+.007,1.171,11.102),
      69,4.37,(-.013,-.015,.003),(.006,0,-.007),(.984,1.03),.59,16),
 shot(6,'一叶知雨','特写','顺落水切向俯视，随叶尖小幅绕移',
      (4.287,-25.256,1.282),(4.312,-25.19,1.153),(4.578,-23.546,.169),(4.379,-23.497,.182),
      81,8.5,(.044,.018,.032),(-.004,.019,.001),None,.46,16),
 shot(9.8,'雨幕西楼','远景','从斜上方横移下沉，露出两翼和整座前庭',
      (-17.63,-53.76,17.51),(-10.38,-50.77,14.61),(-1.18,-6.76,4.376),(-.64,-6.67,4.964),
      19.69,5.2,(.023,.46,-.39),(.08,0,.02),None,.39,14),
 shot(12.5,'琉璃冠','近景','贴近女儿墙，沿花叶卷纹向上仰摇',
      (-3.753,-11.173,10.48),(-2.051,-10.56,11.65),(-.258,-1.743,11.71),(.005,-1.785,12.365),
      52,5.3,(.064,.088,.104),(.092,-.044,.063),None,.52,15),
 shot(15.7,'灯影隔窗','近景','擦过窗套向内平移，由外框移焦窗棂与水珠',
      (-5.816,-3.472,6.756),(-4.724,-2.783,7.192),(-4.852,-1.1,6.978),(-4.26,-.955,7.081),
      52,3.175,(.011,-.045,.03),(-.012,.021,.01),(2.397,1.875),.48,16),
 shot(19.3,'阶上铜门','中景','沿中轴抬升推近，门扇、双柱与两盏纱灯同框',
      (-.415,-15.41,5.361),(.025,-13.13,5.931),(-.055,-1.276,7.435),(.011,-1.322,7.766),
      32,5.0,(.065,.052,.054),(-.017,.011,.026),None,.527,15),
 shot(21.7,'铜环凝露','特写','斜掠一对铜环，掠光勾出花饰和水滴',
      (.826,-2.599,6.361),(.16,-2.761,6.691),(.038,-1.248,6.578),(-.005,-1.246,6.626),
      48,3.96,(.026,-.061,.008),(-.003,0,-.015),(1.475,1.528),.617,18),
 shot(24.5,'阶水相续','中近景','顺石狮吐水向下滑行，视线沿阶前叠盏移动',
      (-3.41,-9.438,6.56),(-3.216,-11.51,6.248),(-4.8,-5.84,6.607),(-4.742,-8.119,5.305),
      33,4.8,(.06,.063,.267),(.013,-.051,.077),None,.354,14),
 shot(27.5,'北岸列像','中景','沿池横移，从牛到猪，以一列六像交代北岸',
      (-.537,-21.284,4.366),(.385,-21.832,3.695),(-4.591,-20.385,2.061),(-4.943,-20.546,2.191),
      18.468,3.7,(-.016,.093,-.014),(.036,.049,.023),None,.264,13),
 shot(29.8,'丑牛回望','近景','小弧绕至角根侧，突出兽首与石身交接',
      (-2.518,-21.218,2.058),(-3.04,-21.305,2.207),(-3.099,-19.404,2.153),(-3.096,-19.43,2.259),
      47,3.37,(-.011,-.054,.032),(.012,0,.027),(1.871,1.766),.367,14),
 shot(32.1,'卯兔凝眸','特写','从正面偏转，缓推至雨珠下的眼眶',
      (-4.009,-21.498,2.225),(-4.451,-21.317,2.436),(-4.301,-20.135,2.345),(-4.36,-20.173,2.388),
      49.5,2.88,(-.025,-.046,.007),(-.004,.014,.014),(1.364,1.102),.51,15),
 shot(35,'南岸六辰','中景','从池心向右横移，穿过灯前的南岸像列',
      (-.541,-21.585,3.763),(.511,-20.705,3.303),(4.798,-20.386,2.106),(4.838,-20.203,2.119),
      20.4,3.27,(.025,-.137,.067),(.061,-.026,0),None,.257,14),
 shot(37.6,'午马司时','近景','从喷流追到执时的马首，留出水柱方向',
      (4.436,-22.11,2.451),(4.856,-22.752,2.213),(6.582,-21.769,2.357),(6.624,-21.724,2.311),
      46.7,4.1,(.012,-.072,.051),(.03,.004,.031),None,.453,15),
 shot(40,'辰龙待时','特写','压低机位绕向龙首，目光落到卷须与水口',
      (3.49,-21.736,2.458),(3.8,-22.224,2.301),(5.519,-20.92,2.331),(5.483,-20.922,2.394),
      53.5,3.46,(.019,-.069,.008),(-.019,.011,.026),(2.064,1.978),.57,16),
 shot(43.4,'午正齐发','中景','贴着水面向北推，铜首在正午同时出水',
      (-5.978,-24.921,1.302),(-5.124,-24.626,1.771),(-3.71,-19.947,2.274),(-3.106,-19.656,2.477),
      29.6,3.53,(-.004,-.025,.095),(.086,-.106,.055),None,.365,15),
 shot(46,'十二水入盂','近景','侧向滑轨跟随十二股水落在铜盂里',
      (2.419,-32.655,2.101),(1.013,-33.029,2.627),(.013,-28.664,1.636),(-.011,-28.584,1.517),
      43.5,4.1,(.042,-.113,.039),(-.062,.043,-.032),None,.44,14),
 shot(50,'满庭烟雨','全景','由水盂上摇并后撤升高，将十二像、弧梯与门楼合在一画',
      (.83,-39.472,10.596),(.006,-44.588,16.019),(.094,-22.238,2.597),(.001,-21.369,3.095),
      17.85,7.5,(-.128,.213,.314),(-.061,.163,.074),None,.73,15)
]
def firsts():
    start=1
    for i,q in enumerate(STORY,1):
        yield i,start,q['end'],q
        start=q['end']+1
def curve(a,b,offset,t):return V(a).lerp(V(b),t)+V(offset)*(4*t*(1-t))
def linear(obj):
    ad=obj.animation_data
    if not ad or not ad.action:return
    for c in action_get_channelbag_for_slot(ad.action,ad.action_slot).fcurves:
        for k in c.keyframe_points:k.interpolation='LINEAR'
def camera_at(q,f,start,end):
    x=(f-start)/(end-start);u=x+(x*x*(3-2*x)-x)*q['ease']
    p=curve(q['a'],q['b'],q['curve'],u);target=curve(q['u'],q['w'],q['bend'],u)
    z=(target-p);focal=z.length
    if q['focus']:
        a,b=q['focus'];u=.42*u+.58*u*u*(3.-2.*u)
        focal=a+(b-a)*u
    if q['title']=='檐下初声':
        # The main drop lies exactly on the focal plane as the neck pinches.
        tip=V((X,1.181,11.147+.253*(20/22)**6-.149-.0113))
        p+=.162*u*z.normalized()
        focal=(tip-p).dot(z.normalized())-.026*(1.-min(1.,max(0.,x/.251)))**2+.00253*sin(x*pi*3)
    if q['title']=='一叶知雨':
        leaf=V((4.602-.241*x+.0071*sin(4.7*x),-23.708+.132*x+.00917*cos(6.61*x),.139))
        focal=(leaf-p).dot(z.normalized())+.009
    return p,target,focal

def build(s,directory):
    for m in list(s.timeline_markers):s.timeline_markers.remove(m)
    old=bpy.data.collections.get('雨 01　九个电影镜头')
    for cam in list(old.objects):
        d=cam.data;bpy.data.objects.remove(cam,do_unlink=True)
        if not d.users:bpy.data.cameras.remove(d)
    old.name='雨 01　十七镜 · 午正前后'
    s.frame_start=1;s.frame_end=3000;s.render.fps=60;s.render.fps_base=1.
    s.camera=None
    if s.animation_data and s.animation_data.action:s.animation_data.action=None
    s.render.resolution_x=1440;s.render.resolution_y=2560;s.render.resolution_percentage=100
    s.render.use_motion_blur=True;s.render.motion_blur_shutter=.461
    shots=[];frames=[]
    for num,a,b,q in firsts():
        name=f"雨 {num:02d}　"+q['title']
        d=bpy.data.cameras.new(name);o=bpy.data.objects.new(name,d);old.objects.link(o)
        d.sensor_fit='VERTICAL';d.sensor_height=36;d.sensor_width=36
        d.clip_start=.018;d.clip_end=1550;d.display_size=.22;d.lens=q['lens'];d.passepartout_alpha=1
        d.dof.use_dof=True;d.dof.aperture_blades=9;d.dof.aperture_fstop=q['f']
        o['入点']=a;o['出点']=b;o['镜头']=q['move'];o['景别']=q['size']
        o.rotation_mode='QUATERNION';prev=None
        for f in range(a-2,b+3):
            p,t,focus=camera_at(q,f,a,b);rot=(t-p).to_track_quat('-Z','Y')
            if prev is not None and prev.dot(rot)<0:rot.negate()
            prev=rot.copy()
            o.location=p;o.rotation_quaternion=rot;d.dof.focus_distance=focus
            o.keyframe_insert(data_path='location',frame=f);o.keyframe_insert(data_path='rotation_quaternion',frame=f)
            d.keyframe_insert(data_path='dof.focus_distance',frame=f)
            if a<=f<=b:frames.append([f,num,*p,*t,d.lens,d.dof.aperture_fstop,focus])
        linear(o);linear(d)
        mk=s.timeline_markers.new(name,frame=a);mk.camera=o
        shots.append(dict(id=num,first=a,last=b,duration=(b-a+1)/60,time=(a-1)/60,camera=name,title=q['title'],size=q['size'],move=q['move'],lens=q['lens'],fstop=q['f'],samples=q['samples']))
        if num==1:s.camera=o
    assert len(frames)==3000 and len(shots)==17
    directory.mkdir(exist_ok=True,parents=True)
    (directory/'shots.json').write_text(json.dumps(shots,ensure_ascii=False,indent=2),'utf8')
    with (directory/'lens.csv').open('w',encoding='utf8',newline='')as st:
        w=csv.writer(st);w.writerow('frame,shot,x,y,z,aim_x,aim_y,aim_z,mm,fstop,focus_m'.split(','))
        for row in frames:w.writerow(row[:2]+[round(x,7)for x in row[2:]])
    s.frame_set(1)
    return shots
