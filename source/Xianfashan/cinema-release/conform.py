"""Turn the reviewed camera order into a native Blender timeline.
Only the first six camera clips and their cut-dependent exposure keys move.
Animated environmental motion (pond and wind) stays on the continuous 60 Hz clock.
"""
from pathlib import Path
import bpy, json, os, sys, time, hashlib, ctypes
from mathutils import Vector
from math import *
here=Path(__file__).resolve().parent
sys.path[:0]=[str(here),str(here.parent/'src')]
s=bpy.context.scene

def shift(ad,off):
    if not ad or not ad.action:return
    bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
    for curve in bag.fcurves:
        assert curve.data_path in ('location','rotation_euler','dof.focus_distance')
        for k in curve.keyframe_points:
            l=k.handle_left.copy();r=k.handle_right.copy()
            k.co.x+=off
            k.handle_left=(l.x+off,l.y);k.handle_right=(r.x+off,r.y)
        curve.update()

def timeline(source):
    marks={m.camera['镜号']:m for m in s.timeline_markers}
    assert sorted(marks)==list(range(1,23))
    order=sorted(source,key=lambda a:(a['id']!=6,a['id']))
    cursor=1
    for j,a in enumerate(order,1):
        i=a['id'];m=marks[i];cam=m.camera
        d=cursor-a['first']
        a.update(edit=j,source_first=a['first'],source_last=a['last'])
        if d:
            for k in ('first','mid','last'):a[k]+=d
            for ob in (cam,cam.data):shift(ob.animation_data,d)
            m.frame+=d
        cam['原起帧']=a['source_first'];cam['原止帧']=a['source_last']
        cam['起帧']=a['first'];cam['止帧']=a['last'];cam['成片顺序']=j
        m.name=f"{j:02d}  {a['name']}"
        assert m.frame==cursor and a['first']==cursor
        cursor=a['last']+1
    assert cursor==3601
    ad=s.animation_data
    bag=ad.action.layers[0].strips[0].channelbag(ad.action_slot)
    curves=[cv for cv in bag.fcurves if cv.data_path=='cycles.film_exposure']
    assert len(curves)==1
    cv=curves[0]
    for r,k in zip(order,cv.keyframe_points):
        k.co=(r['first'],2.**r['exposureEV']);k.interpolation='CONSTANT'
    cv.update()
    s.camera=marks[6].camera;s.frame_set(1)
    assert s.camera['镜号']==6
    return order

def verify(order,full=False):
    cameras=[];worst=0.;n=0;foc=0.
    for a in order:
        lens=a['lens']
        for f,pose in zip((a['first'],a['mid'],a['last']),a['poses']):
            s.frame_set(f)
            assert s.camera['镜号']==a['id'] and abs(s.camera.data.lens-lens)<1e-4,(s.camera.name,a['id'],f)
            err=(s.camera.location-Vector(pose['eye'])).length
            worst=max(worst,err)
            foc=max(foc,abs(s.camera.data.dof.focus_distance-pose['focus']))
            assert err<.001 and foc<.001
            assert abs(log2(s.cycles.film_exposure)-a['exposureEV'])<.001,(f,s.cycles.film_exposure,a)
            n+=1
        if a['id'] in [1,5,13,18]:
            assert len(s.camera.data.background_images)>0 and s.camera.data.background_images[0].image
            cameras.append(a['id'])
    assert cameras==[1,5,13,18]
    assert s.render.fps==60 and s.render.fps_base==1
    assert s.render.resolution_x==1920 and s.render.resolution_y==1080
    assert s.frame_start==1 and s.frame_end==3600 and len(s.timeline_markers)==22
    assert s.render.resolution_percentage==100 and s.render.use_motion_blur
    assert not any(im.source=='FILE' and im.users and not im.packed_file for im in bpy.data.images)
    assert not any(x.library for x in bpy.data.objects)
    moved=0
    if full:
        # Evaluate all key channels without walking the entire 5,300-object dependency graph 3,600 times.
        by_id={m.camera['镜号']:m.camera for m in s.timeline_markers}
        for r in order:
            cam=by_id[r['id']]
            curves={}
            for ob in (cam,cam.data):
                a=ob.animation_data
                for fc in a.action.layers[0].strips[0].channelbag(a.action_slot).fcurves:
                    curves[(fc.data_path,fc.array_index)]=fc
            assert len(curves)==7
            prev=None;segments=[]
            for f in range(r['first'],r['last']+1):
                pos=Vector([curves[('location',k)].evaluate(f)for k in range(3)])
                ang=Vector([curves[('rotation_euler',k)].evaluate(f)for k in range(3)])
                focus=curves[('dof.focus_distance',0)].evaluate(f)
                assert all(isfinite(q)for q in (*pos,*ang,focus)) and focus>0.
                if prev:
                    ds=(pos-prev[0]).length;da=(ang-prev[1]).length
                    assert ds<.28 and da<.071 and ds>1e-6,(r['id'],f,ds,da)
                    segments.append((ds,da));moved+=1
                prev=(pos,ang)
            r['track_m']=round(sum(a for a,b in segments),5)
            r['peak_speed_m_s']=round(max(a for a,b in segments)*60.,5)
            r['peak_angular_rate_deg_s']=round(max(b for a,b in segments)*60.*180/pi,5)
        assert moved==3600-22
    s.camera=next(m.camera for m in s.timeline_markers if m.frame==1)
    s.frame_set(1)
    return dict(views=n,frame_pairs=moved,reference_camera_ids=cameras,max_camera_delta_m=worst,max_focus_delta_m=foc)

def readme(order):
    old=next(t for t in bpy.data.texts if t.name.startswith('00'))
    title="""画中游    ·    线法山与湖东线法画
长春园西洋楼第十七至二十景   /   建筑、山水与透视布景

先用小键盘 0 退出取景框。再次按 0 回到当前机位。F12 可渲染单帧。
建议先看第 1、578、923、1433、1868、2190、2813、3150、3308 和 3495 帧。
影院版已将环山全景放到开场。标记上的序号按播放顺序排列，摄影机名称保留旧机号。
在时间线上跳到相邻标记，可以切换 22 个运镜。每个镜头有独立的跟焦曲线。
帧率 60 fps，画面 1920 × 1080，共 3600 帧。本场景仅含三维画面，片名、景名、音乐与环境声另放在剪辑工程。

图像、场地与推拟
沿用原模型的坐标，八角亭在原点上方，东向为 +Y，北向为 -X，单位为米。
主要依据乾隆西洋楼铜版图的最后四景和已归档图样。机号 01、05、13、18 保留对图背景。
在摄影机属性打开背景图像可查看版画，背景图本身不进入渲染。
近景石峰保留贯穿孔洞。西门的花苞与叶脉、东门的回口瓶、翼兽花纹、釉色、植物分布属于美术推拟。
湖东有十面浅景墙与一面山景画屏。画屏表面沿用原项目为此场景创作的 ImageGen 画，背后木架和榫接方式属推拟。
从第 3076 帧开始沿正面向街心推进。第 3226 帧后观察布景侧面，再看画屏背面与支撑。
为使正面的路与山景衔接，画屏材质按视线角度调整正面补光。背景图像不构成历史证据。

使用说明
实体视图中使用简化树形。大纲中 07 和 08 是渲染用地被和树木，查看完整植被时请同时关闭预览集合。
F12 会调用默认渲染配置。机器支持时可以在系统偏好中启用适合的 Cycles 设备。
本文件不依赖外部脚本、贴图下载或网络连接。内置 01 至 07 为基础工程的档案和许可，旧帧号请按下表还原。

成片镜头   成片起止帧    原机位   原帧号       焦距       取景
"""
    for r in order:
        title+=f"{r['edit']:02d}    {r['first']:04d}–{r['last']:04d}     {r['id']:02d}    {r['source_first']:04d}–{r['source_last']:04d}    {r['lens']:g} mm    {r['name']}\n"
    old.clear();old.write(title)
    s['剪辑提示']='从第 1 帧播放。第 6 号俯视摄影机在第 1–180 帧，随后走向西门、八角亭、东门与方河。'
    s['片名']='画中游 · 线法山与湖东线法画'
    for sp in [a.spaces.active for screen in bpy.data.screens for a in screen.areas if a.type=='VIEW_3D']:
        sp.region_3d.view_perspective='CAMERA';sp.region_3d.view_location=(0.,-3.,4.9)
        sp.region_3d.view_distance=56.;sp.region_3d.view_camera_zoom=5.
        sp.region_3d.view_camera_offset=(0.,0.)
        if not sp.use_local_camera:sp.camera=s.camera

def main():
    args=sys.argv[sys.argv.index('--')+1:];dst=Path(args[0])
    if '--verify' in args:
        data=json.loads(dst.read_text(encoding='utf8'))
        data['reopened']=verify(data['shots'],True)
        data['reopened'].update(frame=s.frame_current,active=s.camera.name,objects=len(s.objects),version=bpy.app.version_string,
               samples=s.cycles.samples,threshold=s.cycles.adaptive_threshold)
        dst.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
        print('REOPENED',data['reopened'],flush=True)
        return
    assert bpy.app.background and bpy.data.filepath
    if dst.suffix!='.blend' or dst.exists() or dst.with_suffix('.json').exists():
        raise FileExistsError("Use a new .blend name with no matching JSON file")
    orig=Path(bpy.data.filepath)
    assert orig.resolve()!=dst.resolve() and dst.suffix=='.blend'
    data=json.loads(orig.with_suffix('.json').read_text(encoding='utf8'))
    order=timeline(data['shots'])
    data['shots']=order
    data['checked']=verify(order,True)
    print('CHECKED',data['checked'],flush=True)
    readme(order)
    s.render.filepath='//frames/Xianfashan_'
    s.cycles.use_adaptive_sampling=True;s.cycles.adaptive_min_samples=6
    s.cycles.use_denoising=True;s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.samples=64;s.cycles.adaptive_threshold=.0155
    s.cycles.use_animated_seed=False;s.cycles.seed=37
    s.render.image_settings.compression=16
    bpy.context.preferences.filepaths.save_version=0
    assert 'FINISHED'in bpy.ops.wm.save_as_mainfile(filepath=str(dst),compress=True,check_existing=False,relative_remap=False)
    with dst.open('rb')as fin:data['master']=hashlib.file_digest(fin,'sha256').hexdigest()
    data['bytes']=dst.stat().st_size
    dst.with_suffix('.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf8')
    print('CONFORMED',dst,data['master'],flush=True)
if __name__=='__main__':
    guard=ctypes.windll.kernel32.SetThreadExecutionState if sys.platform=='win32'else lambda x:None
    guard(0x80000001)
    try:main()
    finally:guard(0x80000000)
