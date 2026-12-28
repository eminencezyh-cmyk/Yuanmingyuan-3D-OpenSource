"""Camera variants for the last reveal and the key inserts. Keep original source timing, no retiming."""
from math import *
import bpy
import craft as C
from camera_book import plan,shot_pose
import film

def book(variant):
    a=plan()
    a[2].update(lens=43.85,target=[(-.186,-62.636,13.108),(.018,-62.59,13.434)])
    a[4].update(lens=43.25,target=[(0.,0.,9.305),(0.,0.,9.868)],eye=[(0.,-56.44,3.294),(0.,-51.48,5.234)],
                note='借夹墙两端的瓶顶作前景，沿中轴略微升起，交代山亭的重檐和上山的弯道。')
    a[13]['lens']=43.1
    a[18].update(lens=30.66,target=[(-13.728,254.55,4.358),(-14.097,254.55,4.537)])
    a[19].update(lens=36.3,eye=[(.132,251.719,1.404),(.027,256.813,1.526)],target=[(0.,281.13,2.347),(0.,282.415,2.254)],drift=(0.,0.,.044))
    a[20].update(lens=27.75,eye=[(23.914,271.187,15.168),(16.977,283.382,13.144)],target=[(.793,271.657,2.815),(-1.234,271.014,2.836)],drift=(1.42,.342,-.265),
                 note='贴着南翼从侧面滑向画背，分景墙先错开，随后露出后立面的斜撑与木架。')
    if variant=='arc':
        a[20].update(lens=26.,eye=[(23.55,268.11,15.13),(14.77,288.175,13.558)],target=[(-.21,271.035,2.482),(-1.94,274.457,2.822)],drift=(1.596,1.367,-.13),bias=(-.188,.739,.036))
    if variant=='back':
        a[20].update(lens=27.4,eye=[(20.814,280.561,13.85),(13.778,290.674,12.522)],target=[(0.,274.06,2.351),(-1.294,273.237,2.457)],drift=(.761,.581,-.231))
    if variant=='side':
        a[20].update(lens=25.2,eye=[(24.745,263.192,14.831),(21.346,277.195,12.422)],target=[(0.,267.06,2.351),(-1.294,270.237,2.457)],drift=(.988,.231,.156))
    return a

def rekey(s,a):
    i=a['id'];marker=next(v for v in s.timeline_markers if v.camera['镜号']==i)
    o=marker.camera;d=o.data
    back=[b.image for b in d.background_images if b.image]
    credit={key:o[key] for key in ('对图方法','图源','图号') if key in o.keys()}
    s.timeline_markers.remove(marker)
    bpy.data.objects.remove(o,do_unlink=True)
    if d.users==0:bpy.data.cameras.remove(d)
    new=film.move_camera(a)
    for img in back:
        c=new.data.background_images.new();c.image=img
        c.frame_method='FIT';c.display_depth='FRONT';c.alpha=.437;c.show_background_image=True
    new.data.show_background_images=False
    for k,v in credit.items():new[k]=v

def set_ev(s):
    # Only at film cuts. Within a shot the exposure stays constant.
    lifts={4:.229,7:.315,8:.048,10:.36,11:.061,12:.185,15:.176,16:.132,17:.161,21:.218,22:.658}
    for shot in plan():
        f=shot['first'];g=lifts.get(shot['id'],0.)
        s.cycles.film_exposure=2.**g
        s.keyframe_insert(data_path='cycles.film_exposure',frame=f,group='切镜曝光')
    ad=s.animation_data
    for curve in ad.action.layers[0].strips[0].channelbag(ad.action_slot).fcurves:
        if curve.data_path=='cycles.film_exposure':
            for k in curve.keyframe_points:k.interpolation='CONSTANT'
            curve.update()
    s['分镜亮度调整']='逆光处单独调整曝光，镜头内部恒定。'

def apply(variant):
    s=bpy.context.scene
    shots=book(variant)
    for i in (3,5,14,19,20,21):rekey(s,shots[i-1])
    assert len(s.timeline_markers)==22
    set_ev(s)
    overview=[]
    for p in shots:
        rec={k:p[k] for k in ('id','name','first','mid','last','lens','aperture','seconds','note','plate')}
        rec['poses']=[]
        for f in (p['first'],p['mid'],p['last']):
            s.frame_set(f)
            assert s.camera['镜号']==p['id'],(f,p['id'],s.camera.name)
            eye,aim=shot_pose(p,f)['eye'],shot_pose(p,f)['target']
            delta=max(abs(x-y)for x,y in zip(s.camera.location,eye))
            assert delta<.012,(f,delta)
            rec['poses'].append(dict(eye=list(s.camera.location),target=list(aim),focus=s.camera.data.dof.focus_distance))
        rec['exposureEV']=round(log2(s.cycles.film_exposure),4)
        overview.append(rec)
    return overview
