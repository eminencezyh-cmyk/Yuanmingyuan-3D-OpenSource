"""Make a standalone 60 fps animation of the Haiyantang dragon, using local geometry only.
Run in Blender 5.3: blender -b --factory-startup --disable-autoexec -t 5 --python-exit-code 1 -P src/build_dragon.py -- --dest PATH
"""
import sys,math,os,json,hashlib,argparse,time
from pathlib import Path
import bpy,numpy as np
from mathutils import Vector as V, Matrix
from math import atan2,pi,tau,sin,cos,sqrt,radians,exp
from bpy_extras.anim_utils import action_get_channelbag_for_slot
from bpy_extras.object_utils import world_to_camera_view
sys.path.insert(0,str(Path(__file__).resolve().parent))
import dragon_forms as df,dragon_light as dl
p=argparse.ArgumentParser()
p.add_argument('--dest',type=Path,required=True)
p.add_argument('--step',type=float,default=4.1)
p.add_argument('--subdiv',type=int,default=1)
p.add_argument('--fast',action='store_true')
args=p.parse_args(sys.argv[sys.argv.index('--')+1:])
base=args.dest.resolve();base.mkdir(parents=True,exist_ok=True)
(base/'docs').mkdir(exist_ok=True)
FPS=60;LAST=540;CUT=325
assert bpy.app.background and not bpy.context.preferences.filepaths.use_scripts_auto_execute
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version=0
s=bpy.context.scene;s.name='辰龙 · 造型与铸色';s.unit_settings.system='METRIC'
r=s.render;r.fps=FPS;r.fps_base=1.;s.frame_start=1;s.frame_end=LAST
r.resolution_percentage=100;r.resolution_x=2560;r.resolution_y=1440;r.pixel_aspect_x=1.;r.pixel_aspect_y=1.
r.engine='CYCLES';s.cycles.device='CPU';s.cycles.samples=21
s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_threshold=.037;s.cycles.max_bounces=4
s.cycles.diffuse_bounces=1;s.cycles.glossy_bounces=3;s.cycles.transparent_max_bounces=2
s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE';s.cycles.denoising_input_passes='RGB_ALBEDO_NORMAL'
s.cycles.denoising_use_gpu=False;s.cycles.sample_clamp_indirect=2.58
r.use_motion_blur=True;r.motion_blur_shutter=.219;r.use_persistent_data=True
r.image_settings.file_format='PNG';r.image_settings.color_mode='RGBA';r.image_settings.color_depth='8';r.image_settings.compression=20;r.filepath='//renders/C_'
r.threads_mode='FIXED';r.threads=5
s.view_settings.view_transform='AgX';s.view_settings.look='AgX - Medium High Contrast';s.view_settings.exposure=.362
labels={'00':'镜头与转台','01':'方块与控制笼','02':'头坯与五官','03':'眉弓、耳廓与角枝','04':'鬃鬣与龙须','05':'铸铜陈列座','06':'展陈灯光'}
cols={}
for k,n in labels.items():
    coll=bpy.data.collections.new(k+'　'+n);cols[k]=coll;s.collection.children.link(coll)
turn=bpy.data.objects.new('01 · 转台主轴',None)
cols['00'].objects.link(turn);turn.empty_display_type='PLAIN_AXES';turn.empty_display_size=.216
turn['说明']='第一至 324 帧为造型，325 帧起绕视。每秒 60 帧，所有部件可分别修改。'
for f,title in [(1,'01 方体'),(19,'02 分环放样'),(67,'03 雕出口鼻'),(110,'04 压眼窝'),(137,'05 挑龙角'),(171,'06 刻鬃鬣'),(218,'07 曲线收须'),(260,'08 试铜色'),(325,'09 回转'),(471,'10 细看眼眉')]:
    marker=s.timeline_markers.new(title,frame=f)
dl.setup_lights(s,cols['06'])
mats=[dl.finish(i,turn)for i in range(7)]
neutral=dl.surface('灰泥 · 分面','A3ADAD',.76,.017)
wire=dl.surface('橙色控制边','FFA536',.58,.02)
ww=next(n for n in wire.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
ww.inputs['Base Color'].default_value=dl.rgb('993601');ww.inputs['Emission Color'].default_value=dl.rgb('FF600B');ww.inputs['Emission Strength'].default_value=1.029
base_black=dl.surface('展座 · 黑漆钢','252D34',.246,.826,.00062)
base_lip=dl.surface('展座 · 精磨边','484B4F',.236,.934,.00024)
brass=dl.surface('展座 · 嵌铜螺纹','B3824C',.315,.931,.00066)
felt=dl.surface('展座 · 墨色细砂','202932',.565,.162,.00159)
floor_mat=dl.shell()
def smooth(t):
    t=max(0.,min(1.,t));return t*t*(3.-2.*t)
def ease(a,b,t):return smooth((t-a)/(b-a))
def linear(id):
    ad=id.animation_data
    if ad and ad.action and ad.action_slot:
        for fc in action_get_channelbag_for_slot(ad.action,ad.action_slot).fcurves:
            if fc.data_path in ('hide_viewport','hide_render'):continue
            for k in fc.keyframe_points:k.interpolation='LINEAR'
def show(o,start=1,end=LAST):
    o['起始帧']=start;o['末帧']=end
    pts=[]
    if start>1:pts.extend([(start-1,True),(start,False)])
    if end<LAST:pts.extend([(end,False),(end+1,True)])
    for f,h in pts:
        o.hide_render=h;o.keyframe_insert(data_path='hide_render',frame=f)
        o.hide_viewport=h;o.keyframe_insert(data_path='hide_viewport',frame=f)
def make_mesh(key,name,verts,faces,materials,ids=None,smooth=True,parent=turn):
    mesh=bpy.data.meshes.new(name)
    mesh.from_pydata(np.asarray(verts).tolist(),[],faces)
    for m in materials:mesh.materials.append(m)
    if ids is not None:mesh.polygons.foreach_set('material_index',np.array(ids,dtype=np.int32))
    if smooth:mesh.polygons.foreach_set('use_smooth',np.ones(len(faces),np.bool_))
    mesh.update()
    o=bpy.data.objects.new(name,mesh);cols[key].objects.link(o)
    if parent is not None:o.parent=parent
    return o
def sub(o,n=args.subdiv):
    if not n:return
    m=o.modifiers.new('细分曲面','SUBSURF');m.levels=n;m.render_levels=n;m.quality=3
    m.show_only_control_edges=True;m.use_limit_surface=True
def pose(o,states):
    # Mesh remains editable at its true finished dimensions. Weights interpolate the earlier shape samples.
    o.shape_key_add(name='完成形',from_mix=False)
    frames=[q[0]for q in states]
    for i,(f,name,v)in enumerate(states):
        if v is None:continue
        k=o.shape_key_add(name=name,from_mix=False)
        k.data.foreach_set('co',np.asarray(v,dtype=np.float32).reshape(-1))
        for j in range(max(0,i-1),min(len(frames),i+2)):
            k.value=1. if j==i else 0.; k.keyframe_insert(data_path='value',frame=frames[j])
    linear(o.data.shape_keys)
def rows_faces(a,b):
    return [(i*b+j,i*b+(j+1)%b,(i+1)*b+(j+1)%b,(i+1)*b+j)for i in range(a-1)for j in range(b)]+[tuple(reversed(range(b))),tuple(range((a-1)*b,a*b))]
def sweep(v,n,u):
    rings=v.reshape(-1,n,3);K=len(rings)-1;cen=rings.mean(axis=1)
    axis=np.arange(K+1,dtype='f4')
    head=np.clip(u*(K+1.93),.006,K+1.93)
    loc=np.clip(np.minimum(axis,head),0,K)
    ix=np.minimum(loc.astype(np.int32),K-1)
    h=loc-ix;center=cen[ix]+(cen[ix+1]-cen[ix])*h[:,None]
    w=np.clip((head-axis)/1.91,.002,1.)**.503
    delta=rings-cen[:,None,:]
    return (center[:,None,:]+delta*w[:,None,None]).reshape(-1,3)
def advance(q,t):
    out=[]
    for j,(v,fs,m,sm,n) in enumerate(q.parts):
        step=smooth(t)
        if '叶耳' in q.name:
            first=q.parts[0];origin=first[0][:first[4]].mean(axis=0)
            out.append(origin+(v-origin)*(.003+.997*step))
        elif q.style in ('flow','curl'):
            out.append(sweep(v,n,step))
        elif q.style=='eye'and j>0:
            out.append(sweep(v,n,smooth((t-.194)/.806)))
        elif q.style in ('teeth','beads'):
            phase=(j%(max(1,len(q.parts)//2)))/max(1,len(q.parts)//2)
            u=smooth((t-phase*.446)/.554)
            center=v.mean(axis=0)
            out.append(center+(v-center)*(.003+.997*u))
        else:
            self_c=v.mean(axis=0)
            nudge=np.array((np.sign(self_c[0])*.019,-.015,.0),dtype=np.float32)if q.style in ('eye','bud') else 0.
            v2=self_c-nudge*(1.-step)+(v-self_c)*max(step,.001)
            out.append(v2)
    return np.concatenate(out)
def flatten_feature(v,edges,mask,loops):
    a,b=edges.T;a,b=np.r_[a,b],np.r_[b,a]
    num=np.bincount(a);baked=v.copy()
    for _ in range(loops):
        av=np.column_stack([np.bincount(a,baked[b,k])/num for k in range(3)])
        baked+=(av-baked)*(.688*mask)[:,None]
    return baked
def base_morph(o,v):
    E=np.zeros((len(o.data.edges),2),dtype='i');o.data.edges.foreach_get('vertices',E.reshape(-1))
    X,F,Z=v[:,0],-v[:,1],v[:,2]
    eyezone=np.exp(-((np.abs(X)-.105)/.089)**4-((F-.135)/.092)**4-((Z-1.062)/.074)**4)
    cheek=np.exp(-((np.abs(X)-.096)/.089)**4-((F-.123)/.074)**4-((Z-.968)/.088)**4)
    lump=np.exp(-((F-.329)/.088)**4-((Z-.999)/.079)**4)
    soft=flatten_feature(v,E,np.minimum(1.,eyezone*1.1+cheek*.41+lump*.51),94)
    mesh=soft.copy()
    p=np.clip((F-.139)/.103,0.,1.);p=p*p*(3.-2.*p)
    q=np.clip((F-.145)/.219,0.,1.)
    # Constrain opposite sides of the modeled recess to meet at a crease before separation.
    band=np.clip((np.abs(Z-.923)-.031)/.046,0.,1.)
    lip=(1.-band*band*(3.-2*band))*p
    mesh[:,2]=Z+lip*(.923-Z)*.947
    mesh[:,1]+=p*.024
    mesh[:,0]*=1.-.064*q
    jaw=mesh.copy();jaw[(F>.145),1]+=.073*np.clip((F[F>.145]-.145)/.235,0.,1.)
    pose(o,[(67,'合模',mesh),(78,'唇线',mesh*.794+soft*.206),(97,'雕出口腔',soft),(112,'眼窝粗刻',soft*.799+v*.201),(125,'刻眼',None)])
def render_groups():
    parts=df.dragon(args.step);part_info=[];original={}
    for q in parts:
        if not q.parts:continue
        faces=[];idx=[];cur=0
        for v,fs,m,sm,n in q.parts:
            faces.extend([tuple(cur+i for i in face)for face in fs]);idx.extend([m]*len(fs));cur+=len(v)
        verts=np.concatenate([p[0] for p in q.parts])
        tab=sorted(set(idx));remap={j:i for i,j in enumerate(tab)}
        obj=make_mesh(q.category,q.name,verts,faces,[mats[k] for k in tab],[remap[j]for j in idx])
        show(obj,q.start)
        if q.style=='base':base_morph(obj,verts)
        else:
            steps=8 if q.style=='flow' else 18 if q.style=='curl' else 6
            frames=np.unique(np.rint(np.linspace(q.start,q.end,steps+1)).astype(int))
            states=[(int(f),'工序 %03d'%int(f),advance(q,(f-q.start)/(q.end-q.start)) if f<q.end else None)for f in frames]
            pose(obj,states)
        if q.style!='beads':sub(obj)
        info={'name':q.name,'category':q.category,'mode':q.style,'start':q.start,'end':q.end,
            'verts':len(verts),'faces':len(faces),'fragments':len(q.parts),
            'center':verts.mean(axis=0).tolist(),'lo':verts.min(axis=0).tolist(),'hi':verts.max(axis=0).tolist()}
        if q.style in ('flow','curl'):
            v,_,_,_,n=q.parts[0];info['path']=v.reshape(-1,n,3).mean(axis=1).tolist()
        part_info.append(info)
    (base/'docs'/'construction.json').write_text(json.dumps(part_info,ensure_ascii=False,indent=1),encoding='utf8')
    return part_info
def build_cage():
    # The first box subdivides into 15 longitudinal profile loops. Both shells use the casting coordinates.
    profiles=[(-171,11,986,1017),(-136,98,887,1126),(-86,141,850,1161),(-39,161,837,1171),
              (42,169,829,1169),(83,168,838,1143),(127,151,839,1123),(168,137,850,1087),
              (201,113,858,1057),(259,93,857,1038),(295,95,852,1051),(331,99,873,1042),
              (352,84,951,1039),(368,58,958,1011),(383,18,977,989)]
    def main(u):
        a,b=u
        rings=[]
        for k,(d,w,l,h)in enumerate(profiles):
            middle=(l+h)*.5;hh=(h-l)*.5
            r=[]
            for i in range(16):
                ang=tau*i/16.;xx=cos(ang);zz=sin(ang);size=max(abs(xx),abs(zz))
                x0=xx/size*.137;z0=1.020+zz/size*.137
                y0=.137-(k/14)*.274
                x1=xx*w*.001;z1=(middle+zz*hh)*.001
                v=a*(1.-ease(5,10,k))+b*ease(5,10,k)
                y=.152-k*.297/14
                if k>=7:y=.016-(k-7)*.133/7
                ystage=y0+(-d*.001-y0)*a
                if k>7:ystage+=((d-168)*.001)*a*(1.-b)*.83
                x=x0+(x1-x0)*v;z=z0+(z1-z0)*v
                r.append([x,ystage,z])
            rings.append(r)
        return np.asarray(rings).reshape(-1,3)
    def stub(t):
        r=[]
        for k,(z,w,b,f) in enumerate([(718,94,-115,84),(787,119,-138,97),(863,126,-142,104),(969,123,-146,119)]):
            for i in range(16):
                a=tau*i/16
                r.append((w*.001*cos(a),-.0005*(b+f)+.0005*(f-b)*sin(a),.965+(.001*z-.965)*t))
        return np.array(r)
    def lines(o,title,start,end,width):
        o.data.materials.append(wire)
        proxy=bpy.data.objects.new(title,o.data);cols['01'].objects.link(proxy);proxy.parent=turn
        mod=proxy.modifiers.new('截面控制线','WIREFRAME');mod.thickness=width;mod.material_offset=1
        mod.use_even_offset=False;mod.use_boundary=True;mod.use_relative_offset=False;mod.offset=.357
        show(proxy,start,end)
        proxy.visible_shadow=False
    xyz=[(x,-f,z)for f in [-.137,.137] for x,z in [(.137,1.157),(-.137,1.157),(-.137,.883),(.137,.883)]]
    box=make_mesh('01','原始方块',xyz,rows_faces(2,4),[neutral],smooth=False);show(box,1,16)
    lines(box,'选中 · 六个面',1,16,.00223)
    mainobj=make_mesh('01','拉伸 · 15 道截面',main((1.,1.)),rows_faces(15,16),[neutral],smooth=False)
    show(mainobj,17,66);pose(mainobj,[(17,'六面体环切',main((0.,0.))),(24,'颅弓',main((.312,.052))),(33,'上颌',main((.654,.391))),(47,'鼻梁',main((.927,.822))),(59,'定形',None)])
    lines(mainobj,'选中 · 头面截环',17,65,.00097)
    n=make_mesh('01','立颈 · 四道截面',stub(1.),rows_faces(4,16),[neutral],smooth=False);show(n,31,66)
    pose(n,[(31,'自颌下延展',stub(.05)),(41,'束颈',stub(.58)),(54,'落座',None)])
    lines(n,'选中 · 颈截环',31,65,.00089)
def stage():
    # Low black-bronze display plinth. The twelve larger markers refer to the double hours.
    def lathe(name,profile,material,start,end,segments=192):
        arr=[(rad*cos(tau*i/segments),rad*sin(tau*i/segments),z-.64)for rad,z in profile for i in range(segments)]
        o=make_mesh('05',name,arr,rows_faces(len(profile),segments),[material])
        o.location.z=.64;show(o,start)
        for f,sx,sz in [(start,.022,.074),(end,1.,1.)]:
            o.scale=(sx,sx,sz);o.keyframe_insert('scale',frame=f)
        return o
    lathe('展座 · 颈圈',[(.078,.653),(.152,.654),(.155,.684),(.151,.694),(.135,.699),(.125,.708),(.122,.729),(.114,.732),(.015,.732)],base_black,248,275)
    lathe('展座 · 护圈嵌丝',[(.121,.716),(.1237,.7179),(.124,.7213),(.121,.7222)],brass,255,275)
    lathe('展座 · 台面',[(.015,.6405),(.251,.6405),(.268,.6432),(.282,.645),(.291,.649),(.292,.656),(.287,.66),(.286,.669),(.281,.676),(.267,.679),(.245,.682),(.009,.682)],base_black,252,284)
    lathe('展座 · 切削亮边',[(.279,.641),(.291,.6424),(.296,.6445),(.297,.648),(.296,.651),(.292,.652)],base_lip,256,284)
    lathe('展座 · 刻线下缘',[(.2873,.661),(.289,.662),(.289,.664),(.2853,.665)],brass,259,284)
    lathe('展座 · 细砂',[(.248,.679),(.2477,.683),(.226,.684),(.012,.684)],felt,268,286)
    lathe('展座 · 内围线',[(.234,.684),(.2346,.6844),(.2357,.6844),(.2364,.684)],brass,277,289)
    v=[];f=[];ids=[]
    for i in range(60):
        major=i%5==0;a=tau*i/60;w=.0068 if major else .00253
        b=.254 if major else .247;k=len(v)
        for rad,ang in [(.239,a-w),(b,a-w),(b,a+w),(.239,a+w)]:
            v.append((rad*cos(ang),rad*sin(ang),.68445 if rad<.25 else .6819))
        f.append((k,k+1,k+2,k+3));ids.append(0 if major else 1)
    marks=make_mesh('05','十二时辰 · 六十细刻',v,f,[brass,base_lip],ids,smooth=False)
    show(marks,284)
    floor_profile=[(-25.,.639),(0.,.639),(.82,.639)]
    floor_profile.extend([(1.59+2.82*sin(i*pi/58),.639+2.82*(1.-cos(i*pi/58)))for i in range(30)])
    floor_profile.append((4.41,9.))
    fv=[(x,y,z) for y,z in floor_profile for x in (-24.,24.)]
    ff=[(i,i+1,i+3,i+2) for i in range(0,len(fv)-2,2)]
    floor=make_mesh('06','展室 · 无缝地面',fv,ff,[floor_mat],smooth=True,parent=None);show(floor,CUT)
def cam_path():
    data=bpy.data.cameras.new('造型镜头 · 60 fps');cam=bpy.data.objects.new('造型镜头 · 60 fps',data);cols['00'].objects.link(cam);s.camera=cam
    data.sensor_fit='VERTICAL';data.sensor_height=20.25;data.clip_start=.012;data.clip_end=64.;data.dof.use_dof=False
    # frame, turn, elevation, orthogonal visible height at focal plane, lens, target xyz in model space.
    path=[
        (1,29.,21.,.749,49.,0.,.0,1.019),
        (15,35.,19.7,.702,47.,0.,-.009,1.008),
        (36,49.,17.,.718,50.,0.,-.062,.978),
        (63,64.,11.2,.789,53.,0.,-.09,.955),
        (73,63.,9.1,.754,54.,0.,-.096,.961),
        (94,52.,6.27,.448,66.,-.032,-.201,.967),
        (109,43.,9.7,.392,69.,-.073,-.198,1.014),
        (124,33.,14.2,.33,68.,-.092,-.15,1.073),
        (143,14.,14.8,.529,56.,-.043,-.059,1.121),
        (163,-7.,11.7,.681,54.,.011,.002,1.161),
        (181,-30.,8.70,.829,58.,.037,.004,1.095),
        (202,-53.,4.39,.679,59.,.053,-.006,.992),
        (216,-61.,2.3,.746,57.,.024,-.106,.964),
        (234,-41.,6.06,.624,57.,.032,-.171,.965),
        (252,-14.,10.3,.691,60.,.012,-.116,.993),
        (273,8.,11.,1.044,61.,0.,-.053,1.011),
        (301,36.,10.6,1.132,64.,0.,-.084,.997),
        (324,54.,9.3,1.145,64.,0.,-.087,.991)]
    end=[
        (325,54.73,9.24,.944,68.,0.,-.059,.986),
        (345,85.,10.7,.951,67.,0.,-.069,.978),
        (377,167.,14.9,.968,66.,0.,-.022,.963),
        (415,267.,11.5,.948,68.,0.,-.067,.975),
        (451,354.,8.77,.925,71.,0.,-.049,.986),
        (475,389.,7.37,.911,73.,-.008,-.052,.989),
        (494,399.,6.3,.734,74.,-.019,-.09,1.034),
        (516,410.,5.4,.412,81.,-.071,-.146,1.058),
        (540,416.,4.57,.321,85.,-.086,-.16,1.067)]
    def sample(xs,f):
        x=np.array(xs,dtype='f8');ts=x[:,0]
        k=np.clip(np.searchsorted(ts,f,side='right')-1,0,len(xs)-2)
        i=max(0,k-1);j=min(len(xs)-1,k+2);span=ts[k+1]-ts[k];u=(f-ts[k])/span
        a=(x[k+1]-x[i])/(ts[k+1]-ts[i])*span;b=(x[j]-x[k])/(ts[j]-ts[k])*span
        return (2*u**3-3*u*u+1)*x[k]+(u**3-2*u*u+u)*a+(-2*u**3+3*u*u)*x[k+1]+(u**3-u*u)*b
    frames=[]
    for f in range(1,LAST+1):
        _,az,el,h,lens,xx,yy,zz=sample(path if f<CUT else end,f)
        # Rotation is unwrapped deliberately. This avoids the 360-degree Euler discontinuity.
        turn.rotation_euler.z=radians(az);turn.keyframe_insert('rotation_euler',index=2,frame=f)
        cen=Matrix.Rotation(radians(az),3,'Z')@V((xx,yy,zz))
        dist=h*lens/data.sensor_height
        cam.location=cen+V((0,-cos(radians(el))*dist,sin(radians(el))*dist))
        cam.rotation_euler=(cen-cam.location).to_track_quat('-Z','Y').to_euler()
        data.lens=lens
        data.shift_x=.1555 if f<CUT else 0.
        data.shift_y=-.044 if f<CUT else 0.
        data.dof.focus_distance=dist-.186
        for key in ('location','rotation_euler'):cam.keyframe_insert(key,frame=f)
        for key in ('lens','shift_x','shift_y'):data.keyframe_insert(key,frame=f)
        data.dof.keyframe_insert('focus_distance',frame=f)
        frames.append(dict(frame=f,az=round(float(az),6),elevation=round(float(el),6),height=round(float(h),6),lens=round(float(lens),4),target=[float(xx),float(yy),float(zz)]))
    for item in (data,turn,cam):linear(item)
    if not args.fast:
        for frame in frames:
            f=frame['frame'];s.frame_set(f)
            mat=cam.calc_matrix_camera(bpy.context.evaluated_depsgraph_get(),x=2560,y=1440)
            m=mat@cam.matrix_world.inverted()@turn.matrix_world
            frame['project']=[[round(v,8)for v in row]for row in m]
    if not args.fast:
        coords=[]
        for key in ('02','03','04','05'):
            for obj in cols[key].objects:
                arr=np.empty(len(obj.data.vertices)*3,dtype='f4')
                obj.data.vertices.foreach_get('co',arr)
                xyz=arr.reshape(-1,3)+np.array(obj.location,dtype='f4')
                coords.append(xyz)
        points=np.concatenate(coords)
        out=[]
        for frame in frames[CUT-1:477]:
            mat=np.array(frame['project'],dtype='f4')
            def proj(i):
                return mat[i,0]*points[:,0]+mat[i,1]*points[:,1]+mat[i,2]*points[:,2]+mat[i,3]
            dd=proj(3);x=proj(0)/dd;y=proj(1)/dd
            out.append([frame['frame'],round(float((x.min()+1)*1280),2),round(float((1.-x.max())*1280),2),
                        round(float((1.-y.max())*720),2),round(float((1.+y.min())*720),2)])
        (base/'docs'/'frame_extents.json').write_text(json.dumps(out),encoding='utf8')
        print('Minimum silhouette margins 325-477 L/R/T/B pixels',np.array(out)[:,1:].min(axis=0),flush=True)
    (base/'docs'/'camera.json').write_text(json.dumps(frames,ensure_ascii=False),encoding='utf8')
    return cam
parts=render_groups()
build_cage();stage()
cam=cam_path()
s['作品']='海晏堂 · 辰龙造型过程'
s['帧率']='60 帧 / 秒，540 帧，共九秒。'
s['复原说明']='在原工程的龙首推拟造型上加密雕刻。角、鬣、须、展示底座均为视觉设计，不作为原物结构的考据。'
s['关于重放']='时间线标记包含建模步骤。切换渲染模式查看铜色。演示视频中的图形工作区和协作指针为独立合成层。'
s['对象数']=len(parts)
s['统计']=str(sum(q['verts']for q in parts))+' 个雕塑控制顶点'
s.frame_set(337)
s.camera=cam
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type=='VIEW_3D':
            sp=area.spaces.active
            sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
            sp.shading.light='STUDIO';sp.shading.show_cavity=True;sp.shading.cavity_type='WORLD'
            sp.overlay.show_overlays=False;sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_camera_zoom=14
for obj in bpy.data.objects:obj.select_set(False)
cam.select_set(True);bpy.context.view_layer.objects.active=cam
assert not bpy.data.libraries
bpy.ops.wm.save_as_mainfile(filepath=str(base/'Dragon.blend'),compress=True,relative_remap=False)
print('SAVED',base/'Dragon.blend',len(s.objects),'OBJECTS',len(parts),'GROUPS',sum(i['verts']for i in parts),'VERTS',flush=True)
