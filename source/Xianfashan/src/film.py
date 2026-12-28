"""Native marker cuts, animated cameras and viewing setup. No script runs on opening the file."""
from math import *
import bpy,sys
from mathutils import Vector
import craft as C
from craft import SC
from camera_book import FPS,TITLE,plan,shot_pose,timing
from evidence import DOC,ROOT,read,sha
CAST='09　画中游 · 摄影机'
def move_camera(record):
    n=record['id']
    label=f"{n:02d}　{record['name']}"
    data=bpy.data.cameras.new(label)
    data.lens=record['lens'];data.clip_start=.027;data.clip_end=66000.
    data.sensor_width=36.;data.sensor_fit='HORIZONTAL';data.display_size=.287
    data.show_passepartout=True;data.passepartout_alpha=1.
    dof=data.dof;dof.use_dof=True;dof.aperture_fstop=record['aperture'];dof.aperture_blades=9
    dof.aperture_rotation=radians(13.2);dof.aperture_ratio=1.
    camera=bpy.data.objects.new(label,data);C.layer(CAST).objects.link(camera)
    camera['镜号']=n;camera['起帧']=record['first'];camera['止帧']=record['last']
    camera['参考铜版图']=record['plate'];camera['摄法']=record['note']
    camera.rotation_mode='XYZ'
    marker=SC.timeline_markers.new(label,frame=record['first']);marker.camera=camera
    # Supply two frames of motion on both sides of a cut, so shutter time at the cut has handles.
    # Camera keys every five frames leave a small number of handles the artist can edit.
    keys=sorted(set(range(record['first'],record['last']+1,5))|{record['first']-2,record['last'],record['last']+2})
    prev=None
    for f in keys:
        setting=shot_pose(record,f)
        rx,ry,rz=setting['angle']
        if prev is not None:
            rz+=tau*round((prev-rz)/tau)
        prev=rz
        camera.location=setting['eye']
        camera.rotation_euler=(rx,ry,rz)
        dof.focus_distance=setting['focus']
        camera.keyframe_insert(data_path='location',frame=f,group='机位')
        camera.keyframe_insert(data_path='rotation_euler',frame=f,group='俯仰与水平角')
        data.keyframe_insert(data_path='dof.focus_distance',frame=f,group='焦平面')
    # Match the tangent at every key instead of letting automatic end handles slow or speed up at cuts.
    # A centred derivative remains continuous across five-frame spans and sub-frame shutter samples.
    eps=.08333333333
    derivatives={}
    def value(p,channel,axis):
        return p['eye'][axis] if channel=='location' else (p['angle'][axis] if channel=='rotation_euler' else p['focus'])
    for f in keys:derivatives[f]=(shot_pose(record,f-eps),shot_pose(record,f+eps))
    for ob in [camera,data]:
        aa=ob.animation_data
        bag=aa.action.layers[0].strips[0].channelbag(aa.action_slot)
        for cv in bag.fcurves:
            channel=cv.data_path;axis=cv.array_index
            for j,k in enumerate(cv.keyframe_points):
                f=keys[j];P,Q=derivatives[f]
                delta=value(Q,channel,axis)-value(P,channel,axis)
                if channel=='rotation_euler':delta=(delta+pi)%tau-pi
                speed=delta/(eps*2)
                left=(f-keys[j-1])/3. if j else .61
                right=(keys[j+1]-f)/3. if j<len(keys)-1 else .61
                k.interpolation='BEZIER';k.handle_left_type='FREE';k.handle_right_type='FREE'
                k.handle_left=(f-left,k.co.y-left*speed);k.handle_right=(f+right,k.co.y+right*speed)
            cv.update()
    camera.animation_data.action.name=label+' · 运镜'
    data.animation_data.action.name=label+' · 跟焦'
    return camera
def build():
    S=plan();SC.frame_start=1;SC.frame_end=S[-1]['last'];SC.render.fps=FPS;SC.render.fps_base=1.
    SC.timeline_markers.clear()
    cams=[move_camera(p)for p in S]
    SC.camera=cams[0];SC.frame_set(1)
    SC.render.use_motion_blur=True;SC.render.motion_blur_shutter=.412
    SC.render.filepath='//frames/Xianfashan_'
    SC.render.use_persistent_data=True
    SC.render.use_file_extension=True
    SC['片名']=TITLE+' · 线法山与湖东线法画'
    SC['说明']='以乾隆铜版画第十七至二十图为主的景观推拟。尺寸和依据见工程资料。'
    SC['场地原点']='八角亭中心垂足，东为 +Y，北为 -X，单位为米'
    SC['移入大水法工程_m']=[0.,142.1,0.];SC['移入海晏堂工程_m']=[0.,286.25,0.]
    SC['剪辑']='22 个分镜，每秒 60 帧。时间线上的摄影机标记可以移动或替换。'
    C.step('Sequence',shots=len(cams),fps=SC.render.fps,frames=SC.frame_end)
def plates():
    # The reference is a viewport aid only. The film is rendered entirely from scene geometry.
    records=read(DOC/'plates.json')['pages']
    by_id={m.camera['镜号']:m.camera for m in SC.timeline_markers}
    for r,n in zip(records,[1,5,13,18]):
        path=ROOT/r['file']
        assert sha(path)==r['sha256']
        f=bpy.data.images.load(str(path),check_existing=True)
        f.name='铜版图 %d · 对图用'%r['plate']
        f.pack();f.filepath='//'+r['file']
        cam=by_id[n]
        frame=cam.data.background_images.new();frame.image=f
        frame.frame_method='FIT';frame.display_depth='FRONT';frame.alpha=.437
        frame.show_background_image=True
        cam.data.show_background_images=False
        cam['对图方法']='相机数据 > 背景图像。仅供视图比较，渲染时不输出。'
        cam['图源']=read(DOC/'plates.json')['credit_url']
        cam['图号']=r['plate']
    C.step('Engravings',plates=4,display_by_default=False)
def ready(a,counts):
    plates()
    records=timing()
    assert len(records)==22
    if not a.frame and not a.camera:SC.frame_set(1)
    chosen=next(q for q in records if q['first']<=SC.frame_current<=q['last'])
    assert SC.camera['镜号']==chosen['id']
    message='''画中游  /  线法山与湖东线法画
圆明园长春园 · 乾隆后期意象

欢迎从西端走向方河。按小键盘 0 可在镜头和自由视角之间切换。
时间线上有 22 台摄影机。拖动时间线或直接输入下方帧号，F12 渲染当前镜头。
拍摄为 60 秒、每秒 60 帧。默认 2560 × 1440，图像序列放在工程旁的 frames 文件夹。

建筑、地形、石头、瓦件、湖水及东岸分景墙均为可编辑三维几何。
最尽头的远山用一面沿山脊裁开的画墙表现。移到侧面会看到撑木。
主场景的单位为米。山顶八角亭下方为原点。东为 +Y，北为 −X。
这是史料约束下的推拟。多份地样不能互相替代，颜色与装饰细部有艺术判断。
随附资料记录了各个取值、来源及局限。画墙上的原创新绘布景使用了 ImageGen。

视窗与渲染
实体预览只保留轻量树形和建筑本体。渲染时使用完整树木、山石和细草。
如需看清景观植栽，请在大纲中启用 07、08 的视图显示，关闭“预览”集合。
按镜号可以在摄影机自定义属性中找到起止帧、版画编号和摄法。
01、05、13、18 号机位带有对应铜版图。选中相机，在数据属性打开背景图像即可对图。
各图完整保留原始纵横比，默认关掉。重合度只供研究，历史平面与构件另见尺寸说明。

分镜
'''
    for r in records:
        message+=f"{r['id']:02d}   {r['first']:04d}–{r['last']:04d}   {r['name']}  /  {r['lens']:g} mm    {r['note']}"+chr(10)
    txt=bpy.data.texts.new('00　请先阅读 · 画中游');txt.write(message)
    txt.use_fake_user=True
    for path,label in [(DOC/'research.md','01　史料与取值说明'),(DOC/'sources.md','02　参考资料'),(DOC/'measurements.csv','03　尺寸表'),(DOC/'backdrop.md','04　远山画墙说明'),(DOC/'workshop.md','05　学习造景与镜头'),(DOC/'Relief-LICENSE.md','06　地形原作许可'),(DOC/'ATTRIBUTION.md','07　地形上游素材出处')]:
        if path.is_file():
            t=bpy.data.texts.new(label);t.write(path.read_text(encoding='utf-8-sig'));t.use_fake_user=True
    for screen in bpy.data.screens:
        for area in screen.areas:
            sp=area.spaces.active
            if area.type=='VIEW_3D':
                sp.clip_start=.047;sp.clip_end=66000.;sp.lens=42.
                sp.shading.type='SOLID';sp.shading.color_type='MATERIAL'
                sp.shading.light='STUDIO';sp.shading.show_cavity=True
                sp.shading.cavity_type='BOTH'
                if hasattr(sp.shading,'show_shadows'):sp.shading.show_shadows=True
                sp.overlay.show_overlays=False
                sp.region_3d.view_location=(0.,-56.11,5.41)
                sp.region_3d.view_distance=38.
                sp.region_3d.view_perspective='CAMERA'
                sp.region_3d.view_camera_zoom=8.3
                sp.region_3d.view_camera_offset=(.0,.0)
            elif area.type=='TEXT_EDITOR':
                sp.text=txt;sp.show_word_wrap=True
    if bpy.context.view_layer:
        for obj in bpy.context.selected_objects:obj.select_set(False)
        SC.camera.select_set(True);bpy.context.view_layer.objects.active=SC.camera
    C.step('Opening camera',frame=SC.frame_current,camera=SC.camera.name,objects=counts['objects'])
