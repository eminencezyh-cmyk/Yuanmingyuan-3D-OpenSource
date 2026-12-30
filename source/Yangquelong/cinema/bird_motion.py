"""Peafowl performance for 晨光过廊. The performance is baked to Blender action
channels. The scene does not run this file, a driver expression or a handler.
Coordinates are in metres. The independent landmark solver is safe in CPython.
"""
from math import sin,cos,pi,radians,exp
from functools import lru_cache
import numpy as np
FRAMES=3600
# t (s), gaze yaw, beak inclination, forward extension, inquisitive cant,
# lateral displacement angle. Positive yaw faces the bird's right (+X).
COCK=[
(0,0,1,1,0,0),(1.1,3,1,2,1,0),(1.4,-17,2,4,-4,-2),(2.9,-19,5,8,0,-3),
(3.7,-7,-3,-6,1,0),(4.5,-5,-1,-4,0,0),(5.2,17,8,12,5,3),(6.8,21,15,17,3,4),
(7.4,5,-4,-2,1,1),(8,5,-5,-4,0,0),(8.6,-16,-2,1,-4,-3),(10.2,-16,1,4,-3,-2),
(10.8,-6,24,29,1,1),(11.1,-2,32,35,2,2),(11.7,8,4,10,0,1),(12.8,7,1,7,0,1),
(13.4,12,3,5,-1,2),(14,12,3,5,-1,2),(14.46,-16,7,12,-3,-3),(14.8,-18,9,13,-5,-3),
(15.42,-10,30,35,1,-2),(15.64,-8,32,37,2,-2),(16.18,-7,-4,1,2,0),(16.41,-6,-3,-2,1,0),
(16.78,-9,-1,1,0,0),(17.11,-10,0,1,0,0),(17.45,15,-5,-3,4,2),
(17.65,19,-6,-4,5,2),(18.17,18,-5,-3,5,2),(18.44,17,-3,-2,3,2),
(18.83,-7,7,8,-4,-2),(19.15,-8,7,7,-5,-2),(19.53,-4,1,3,-1,-1),
(19.84,-4,1,2,1,-1),(20.33,10,10,9,3,2),(21.25,13,7,7,2,3),
(21.75,-8,5,5,-3,-1),(22.29,-10,3,3,-3,-1),(22.54,-6,0,2,-1,0),
(23.08,47,-6,-5,5,6),(23.27,53,-5,-6,6,7),(23.69,52,-4,-5,5,7),
(24.01,47,-2,-3,2,6),(24.48,9,4,4,-3,2),(24.85,8,5,6,-4,2),
(25.75,-21,10,12,-5,-3),(27.23,-20,9,10,-4,-3),(27.7,5,-6,-4,2,0),
(29,6,-2,0,0,0),(30.37,20,9,12,5,4),(31.4,17,10,13,4,3),
(32.37,3,35,41,1,0),(32.61,3,34,40,1,0),(33.11,-9,3,5,-2,-2),
(34,-11,0,2,-2,-2),(34.57,-26,-4,-5,-6,-4),(35.7,-24,-1,-2,-3,-4),
(36.16,-6,6,5,1,-1),(37.55,-3,8,8,0,0),(38.2,16,14,19,3,4),
(38.87,23,19,21,4,5),(39.18,19,17,18,4,4),(39.67,12,0,4,2,2),
(40.28,8,-2,3,1,2),(40.61,23,-7,-5,4,3),(41,25,-6,-6,5,4),
(41.46,21,-3,-1,2,4),(41.9,-7,9,10,-4,-2),(42.28,-9,9,9,-5,-2),
(42.72,-3,0,3,0,0),(43.1,4,-4,-2,1,1),(44.52,7,1,4,1,1),
(45.16,21,16,18,3,2),(45.59,19,17,19,3,3),(46.23,-10,-4,-3,-3,-3),
(46.88,-12,-4,-3,-3,-3),(47.47,-23,3,7,-4,-3),(48.44,-22,5,7,-2,-3),
(49.2,4,14,21,1,1),(50.23,7,13,17,1,1),(50.87,18,-3,-5,4,4),
(52.56,14,0,-2,1,3),(53.22,3,16,20,0,0),(54.07,-6,1,5,-1,-2),
(55.15,-7,1,5,-1,-2),(55.55,-25,-4,-5,-5,-4),(57.16,-24,-2,-3,-4,-3),
(57.8,2,2,4,2,0),(58.11,3,1,4,1,0),(59.1,11,-2,-2,2,2),(60,10,0,0,1,2)]
HEN=[
(0,0,0,1,0,0),(1,1,5,3,0,0),(2,20,10,12,4,4),(3.5,22,12,14,3,4),
(4.14,4,-4,-5,0,0),(5.4,4,-3,-4,1,0),(6.07,-13,1,2,-3,-3),
(7.48,-16,3,4,-3,-3),(8.3,-6,26,24,2,-1),(8.71,-4,26,23,1,-1),
(9.27,12,2,1,4,2),(10.53,12,4,3,3,2),(11.04,25,-6,-6,4,4),
(12.56,24,-2,-5,4,4),(13.1,7,5,4,0,1),(14.27,4,6,6,0,0),
(15.61,-17,12,11,-5,-4),(16.56,-19,10,10,-3,-3),(17.1,-2,-3,-1,2,0),
(18.34,-3,1,2,0,0),(19.23,14,10,11,2,3),(20.87,17,6,6,3,3),
(21.56,25,-7,-8,6,5),(22.71,22,-5,-5,4,4),(23.27,12,2,2,1,2),
(24.7,15,5,4,3,3),(25.06,14,6,7,2,3),(25.62,6,26,28,1,1),
(25.91,2,31,33,1,0),(26.22,3,27,29,1,0),(26.64,-12,-3,-4,-3,-2),
(26.86,-14,-6,-6,-4,-3),(27.2,-11,-1,-2,-3,-2),(27.62,-10,0,0,-2,-2),
(27.96,-12,1,1,-2,-2),(28.33,13,-5,-4,5,2),(28.67,16,-5,-5,6,2),
(28.91,15,-5,-4,5,2),(29.19,12,-2,-2,3,2),(29.57,-11,8,6,-4,-2),
(29.86,-13,8,6,-5,-2),(30.31,-8,-3,0,-1,-1),(30.69,-5,1,2,0,-1),
(31.78,18,13,14,3,3),(33.37,19,14,13,2,3),(34,5,1,1,0,0),
(35.61,3,3,2,2,0),(36.46,-15,-4,-4,-5,-3),(38.25,-14,-3,-3,-3,-3),
(39.3,-3,10,12,0,-1),(39.75,16,5,4,3,2),(41.38,18,2,2,2,3),
(42.3,8,28,30,1,1),(42.65,6,30,31,1,1),(43.25,-13,-4,-4,-3,-3),
(44.89,-15,-3,-4,-2,-3),(45.5,2,3,3,0,0),(47.73,7,6,5,1,1),
(48.39,18,-4,-5,3,3),(50.12,15,-2,-2,4,3),(51.1,3,18,20,1,1),
(52.66,1,16,16,0,1),(53.11,-24,2,0,-4,-4),(54.44,-23,4,2,-4,-4),
(55.26,5,-6,-6,2,1),(56.9,7,0,1,2,2),(58.14,19,9,10,3,3),
(59.11,-5,1,1,0,0),(60,-7,4,3,-1,-1)]
BLINKS=((1.37,4.94,7.25,10.91,14.31,16.04,17.28,18.68,21.59,22.74,24.26,27.48,29.86,32.88,35.95,38.43,40.47,41.74,44.83,47.14,50.51,53.67,56.43,59.22),
        (1.66,3.85,6.75,9.11,11.81,14.86,16.91,19.13,21.23,24.42,26.41,28.15,29.36,31.93,34.74,36.05,39.54,42.17,44.96,47.65,50.91,53.07,55.68,58.73))
def rot(x=0.,y=0.,z=0.):
    # Absolute z-up orientation, in degrees.
    a,b,c=map(radians,(x,y,z));sx,cx=sin(a),cos(a);sy,cy=sin(b),cos(b);sz,cz=sin(c),cos(c)
    return np.array(((cy*cz-sx*sy*sz,-sz*cx,sy*cz+sx*cy*sz),
                     (cy*sz+sx*sy*cz,cz*cx,sy*sz-sx*cy*cz),
                     (-cx*sy,sx,cx*cy)))
def body_space(h):
    return ((4.95,-1.78,.02),rot(z=-41),.875,-14) if h else ((-4.92,-2.05,.02),rot(z=54),1.,9)
# Every segment has an anatomical pivot, an independent delta orientation and a parent.
PARENT=(-1,0,1,2,3,4,5,1,7,0,1,1)
NAMES=('足根','胸骨','颈根','颈中','颈上','枕骨','冠轴','尾根','羽帘','羽梢','左翼','右翼')
@lru_cache(None)
def rests(h):
    H=np.array((.009,-.319,.748) if h else (-.016,-.241,.796))
    b=H+rot(z=body_space(h)[3])@[0,.012,.027]
    return np.asarray([(0,0,0),(0,.006,.282),(0,-.166,.499),
        (0,-.245,.594) if h else (0,-.224,.602),(.005,-.275,.662) if h else (-.008,-.241,.683),
        H,b,(0,.211,.401),(0,.541,.282),(0,1.15,.023),(-.091,-.049,.477),(.091,-.049,.477)])
@lru_cache(maxsize=2)
def book(h):
    return np.array(HEN if h else COCK,dtype='d')
def cue(h,t):
    a=book(h)
    k=max(0,min(len(a)-2,int(a[:,0].searchsorted(t))-1))
    u,v=a[k],a[k+1];r=max(0.,min(1.,(t-u[0])/(v[0]-u[0])))
    r=r*r*(3.-2.*r)
    return u[1:]*(1-r)+v[1:]*r
def shake(t,a,w,f):
    x=t-a
    return exp(-(x/w)**2)*sin(2*pi*f*x)
def pose(h,frame):
    t=(frame-1)/60.;k=t+(.862 if h else 0.)
    yaw,dip,bow,cant,side=cue(h,t)
    dy,dd,db,dc,ds=cue(h,t-.075)
    by,bd,bb,_,bs=cue(h,t-.21)
    pulse=sin(k*2.89+.22*sin(1.889*k))+.13*sin(5.78*k+.51)
    sway=sin(k*2.27)+.39*sin(k*3.16)
    y0=body_space(h)[3]
    # Breath lifts shoulder girdle while contact pads remain motionless.
    body=rot(.31*pulse+bb*.057,.11*sway+.11*bs,.047*by+.11*sway)
    lift=np.array((.00081*sway+bs*.00049,-.00083*pulse-bb*.00017,.00188*pulse-bb*.00012))
    gaze=rot(dip+.34*sin(k*4.51),cant+.51*sway,yaw+.45*sin(k*3.99)+y0)@rot(z=-y0)
    neck1=rot(.72*db+.09*bb+.43*pulse,.88*ds+.20*sway,.176*dy)
    neck2=rot(1.31*bow+.30*sway,1.02*side,.46*yaw)
    neck3=rot(.69*bow+.12*dip,.53*side+.18*cant,.76*yaw)
    # Crest lags behind the skull, rebounds and quietens after a turn.
    crest=gaze@rot((dd-dip)*.33+.5*sin(6.29*k),(dy-yaw)*.51+.69*sin(4.2*k),(dy-yaw)*.23)
    # The train follows the rump first, then the vanes, then the trailing tips.
    # Slow sidewise ripple plus two brief adjustments, no cyclic tail wag.
    ruffle=lambda u:sum(shake(u,c,.27,4.7) for c in ((9.6,25.18,29.86,41.8,53.6) if h else (6.93,16.22,20.59,23.7,32.94,38.67,46.18,56.77)))
    pulse1=ruffle(t);pulse2=ruffle(t-.104);pulse3=ruffle(t-.218)
    f,_,j,_,a=cue(h,t-.36)
    tail=rot(.15*pulse+.053*bb+1.72*pulse1,-.21*bs+.85*pulse1,.21*sway-.246*bs+.69*pulse1)
    blade=rot(.24*sin(2.83*k)+.026*j+1.73*pulse2,.85*pulse2,.36*sin(k*2.29)-.24*a+1.2*pulse2)
    tip=rot(z=.34*sin(k*2.31)+.74*pulse3-.09*a)
    wing=abs(pulse1)*2.8+1.43*exp(-((t-(25.23 if h else 38.55))/.41)**2)
    left=body@rot(-wing*.77,.22*pulse+wing,-.21*wing)
    right=body@rot(-wing*.56,-.26*pulse-wing*.71,.22*wing)
    rest=rests(h)
    orient=(np.eye(3),body,neck1,neck2,neck3,gaze,crest,tail,blade,tip,left,right)
    p=[rest[0]]
    for i in range(1,len(rest)):
        j=PARENT[i]
        v=p[j]+orient[j]@(rest[i]-rest[j])
        if i==1:v+=lift
        if i==9:v+=np.array((.002*sin(1.67*k)+pulse3*.005,0.,.00075*abs(pulse3)))
        p.append(v)
    return orient,p
def landmarks(hen,frame):
    """World space tuple positions. eye is the eye on the west-facing side."""
    h=bool(hen)
    R,pts=pose(h,frame);origin,base,scale,y0=body_space(h)
    def world(vec):return tuple(float(v)for v in origin+base@vec*scale)
    def at(i,vec):return world(pts[i]+R[i]@(vec-rests(h)[i]))
    def skull(x,y,z):return world(pts[5]+R[5]@rot(z=y0)@[x,y,z])
    s=1. if h else -1.
    return dict(head=world(pts[5]),eye=skull(s*.03415,-.01413,.00604),eye_far=skull(-s*.03415,-.01413,.00604),
                bill=skull(0,-.088,-.0135),crest=at(6,rests(h)[5]+rot(z=y0)@[0,.078 if h else .057,.076 if h else .098]),
                body=at(1,np.array((0,.06,.39))),tail=at(8,np.array((0,.598,.29))) if h else at(9,np.array((.081,1.58,.018))),
                forward=tuple(float(v) for v in base@R[5]@rot(z=y0)@[0,-1,0]))

def _ramp(x,a,b):
    u=np.clip((x-a)/(b-a),0.,1.)
    return u*u*(3.-2.*u)
def _weights(ob,h):
    v=np.empty(len(ob.data.vertices)*3,dtype='f')
    ob.data.vertices.foreach_get('co',v)
    p=v.reshape(-1,3);x,y,z=p.T
    zero=np.zeros(len(p),dtype='f')
    one=zero+1.
    if '眨眼' in ob.name:
        return {5:one}
    if '眼、喙' in ob.name or '冠羽与头羽' in ob.name:
        xx,yy,zz=((p-rests(h)[5])@rot(z=body_space(h)[3])).T
        crest=_ramp(np.hypot(zz-.028,yy-.012),.008,.047)*_ramp(zz,.011,.026)*_ramp(yy,.021,.039)
        crest=np.maximum(crest,_ramp(zz,.034,.059))
        return {5:one-crest,6:crest}
    # Blend adjacent pairs through the contiguous throat and neck, including
    # the sculpted mantle. Skin and feathers share the same displacement field.
    end=_ramp(y,.29,.53)
    mid=_ramp(y,.468,.739)
    tip=_ramp(y,.697,1.118)
    if '长羽' in ob.name or '长覆羽轴' in ob.name or '尾屏眼斑' in ob.name or '拖尾' in ob.name:
        # Grounded fringes stay free to slide sideways but never rotate into the
        # floor. Transfer low filaments to the horizontal tip control.
        tip=np.maximum(tip,1.-_ramp(z,.005,.061))
        return {1:1.-end,7:end*(1.-mid)*(1.-tip),8:end*mid*(1.-tip),9:end*tip}
    fore=_ramp(-y,.079,.173)
    a=_ramp(z,.454,.57)*fore
    b=_ramp(z,.548,.644 if h else .655)*fore
    c=_ramp(z,.61 if h else .63,.693 if h else .72)*fore
    d=_ramp(z,.675 if h else .707,.724 if h else .767)*fore
    wing=_ramp(np.abs(x),.072,.121)*_ramp(y,-.155,-.052)*(1.-_ramp(y,.238,.416))*_ramp(z,.20,.267)
    leg=1.-_ramp(z,.183,.293)
    wings=wing*(1.-a)*(1.-end)*(1.-leg)
    free=(1.-a)*(1.-end)*(1.-leg)-wings
    return {0:leg,1:free,2:(a-b)*(1.-leg),3:(b-c)*(1.-leg),4:(c-d)*(1.-leg),5:d*(1.-leg),
            7:end*(1.-mid)*(1.-leg),8:end*mid*(1.-leg),10:wings*(x<0),11:wings*(x>=0)}
def _skin(ob,h,rig):
    weights=_weights(ob,h)
    assert np.max(np.abs(sum(weights.values())-1.))<.00001,ob.name
    # Quantize to one part in 1024 for grouped VertexGroup.add calls. Blender
    # normalises at evaluation. No envelopes, heat solve or add-on dependencies.
    for group,v in weights.items():
        q=np.rint(v*1024).astype(np.int16)
        assert q.min()>=0,(ob.name,group,q.min())
        ii=np.flatnonzero(q)
        if not len(ii):continue
        ix=ii[np.argsort(q[ii],kind='stable')]
        vg=ob.vertex_groups.new(name=NAMES[group])
        for a in np.split(ix,np.flatnonzero(np.diff(q[ix]))+1):
            vg.add(a.tolist(),float(q[a[0]])/1024.,'REPLACE')
    mod=ob.modifiers.new('骨骼 · 羽衣随动','ARMATURE');mod.object=rig
    mod.use_vertex_groups=True;mod.use_bone_envelopes=False;mod.use_deform_preserve_volume=True
def _bind(ob,h):
    import bpy
    name=('雌' if h else '雄')+'孔雀 · 动作骨架'
    coll=ob.users_collection[0]
    data=bpy.data.armatures.new(name)
    rig=bpy.data.objects.new(name,data)
    coll.objects.link(rig)
    rig.matrix_world=ob.matrix_world.copy()
    rig.hide_render=True;rig.display_type='WIRE';rig.show_in_front=True
    data.display_type='STICK'
    bpy.context.view_layer.objects.active=rig
    rig.select_set(True)
    bpy.ops.object.mode_set(mode='EDIT')
    bones=[]
    rest=rests(h)
    for i,n in enumerate(NAMES):
        b=data.edit_bones.new(n);b.head=rest[i];b.tail=rest[i]+(0,.037 if i in (5,6) else .083,0)
        b.roll=0.
        if i:b.parent=bones[PARENT[i]]
        bones.append(b)
    bpy.ops.object.mode_set(mode='OBJECT')
    rig.select_set(False)
    return rig
def _bag(ob,title):
    import bpy
    a=bpy.data.actions.new(title)
    ad=ob.animation_data_create()
    slot=a.slots.new(id_type=ob.id_type,name=ob.name)
    ad.action=a
    ad.action_slot=slot
    layer=a.layers.new('主动作')
    return layer.strips.new(type='KEYFRAME').channelbag(slot,ensure=True)
def _write(bag,path,dates,data,group=None):
    for j,vals in enumerate(data.T):
        c=bag.fcurves.new(data_path=path,index=j)
        pts=c.keyframe_points;pts.add(len(vals))
        pts.foreach_set('co',np.column_stack((dates,vals)).astype('f').ravel())
        # Exact end samples. Linear segments hold quaternion interpolation
        # stable on the one-frame angular accents, without Bezier overshoot.
        for k in pts:k.interpolation='LINEAR'
        c.update()
def _keys(rig,h):
    from mathutils import Matrix
    bag=_bag(rig,rig.name+' · 顾盼与理羽')
    dates=sorted(set([*range(1,FRAMES+1,3),FRAMES]+[f for lo,hi in ((14,25),(37,43),(25,31)) for f in range(60*lo+1,60*hi+1)]))
    q=np.zeros((len(dates),len(NAMES),4),'f')
    xyz=np.zeros((len(dates),2,3),'f')
    for u,f in enumerate(dates):
        R,p=pose(h,f)
        for i in range(1,len(NAMES)):
            M=R[PARENT[i]].T@R[i]
            qq=Matrix(M.tolist()).to_quaternion()
            q[u,i]=tuple(qq)
            if u and np.dot(q[u-1,i],q[u,i])<0:q[u,i]*=-1.
        xyz[u,0]=p[1]-rests(h)[1]
        xyz[u,1]=p[9]-rests(h)[9]
    for i,n in enumerate(NAMES):
        if not i:continue
        b=rig.pose.bones[n];b.rotation_mode='QUATERNION'
        _write(bag,b.path_from_id('rotation_quaternion'),dates,q[:,i])
        if i in (1,9):_write(bag,b.path_from_id('location'),dates,xyz[:,int(i==9)])
def _lids(ob,h):
    import bpy
    # A pair of curved lower lids and shorter upper lids. The lid edges rise
    # over the cornea on concentric meridians, closing toward the upper third.
    name=('雌' if h else '雄')+'孔雀 · 眨眼'
    me=bpy.data.meshes.new(name)
    oo=bpy.data.objects.new(name,me)
    ob.users_collection[0].objects.link(oo)
    oo.matrix_world=ob.matrix_world.copy()
    bed=next(m for m in ob.data.materials if '眼睑' in m.name)
    me.materials.append(bed)
    faces=[];U=32;V=13
    def lid(f):
        vertices=[]
        for side in (-1,1):
            for edge in (-1,1):
                for i in range(U+1):
                    a=1.546*(2*i/U-1);k=cos(a)
                    for j in range(V+1):
                        s=j/V
                        join=.235+(.009 if edge<0 else -.009)
                        b=edge*(1.51-.052*s)*(1.-f*s)+join*f*s
                        v=max(0.,cos(b))*k
                        y=-.0136+.00894*sin(a)
                        z=.0057+.00786*k*sin(b)+.00062*sin(a)
                        x=side*(.02998+.00272*k+.00372*v+.00012*v*(edge<0))
                        vertices.append(tuple(rests(h)[5]+rot(z=body_space(h)[3])@[x,y,z]))
                        if f==0 and i and j:
                            t=len(vertices)-1
                            tri=(t-V-2,t-1,t,t-V-1)
                            faces.append(tri if side*edge<0 else tri[::-1])
        return vertices
    me.from_pydata(lid(0.),[],faces)
    me.polygons.foreach_set('use_smooth',np.ones(len(faces),'?'))
    me.update()
    oo.shape_key_add(name='睁眼',from_mix=False)
    block=[]
    for j in range(1,5):
        key=oo.shape_key_add(name=('初合','眯眼','将合','合眼')[j-1],from_mix=False)
        key.data.foreach_set('co',np.asarray(lid(j/4.),'f').ravel());block.append(key)
    bag=_bag(me.shape_keys,name+' · 瞬膜')
    dates=[1];values=[[0.]*4]
    for i,t in enumerate(BLINKS[int(h)]):
        mid=1+round(t*60)
        for j,weight in enumerate((0,1,2,3,4,4,3,2,1,0)):
            dates.append(mid-4+j*(1+(i%7==5)*.22))
            values.append([float(a==weight) for a in (1,2,3,4)])
    dates.append(FRAMES);values.append([0.]*4)
    for i,k in enumerate(block):
        _write(bag,k.path_from_id('value'),dates,np.asarray(values)[:,i:i+1])
    return oo
def animate(scene):
    """Attach two native FK rigs and blink meshes and return their objects."""
    import bpy
    assert bpy.context.mode=='OBJECT'
    assert scene.render.fps==60 and abs(scene.render.fps_base-1.)<.0001
    active=bpy.context.view_layer.objects.active
    frame=scene.frame_current
    rigs=[]
    bpy.context.view_layer.update()
    for h in (False,True):
        tag=('雌' if h else '雄')+'孔雀 · '
        objects=[o for o in scene.objects if o.type=='MESH' and o.name.startswith(tag)]
        assert len(objects)==(5 if h else 9),(tag,[o.name for o in objects])
        assert not any(o.vertex_groups or o.animation_data for o in objects)
        face=next(o for o in objects if '眼、喙与冠轴' in o.name)
        rig=_bind(face,h)
        objects.append(_lids(face,h))
        for o in objects:_skin(o,h,rig)
        _keys(rig,h)
        rigs.append(rig)
        print('PEAFOWL',tag,[len(o.data.vertices) for o in objects],flush=True)
    bpy.context.view_layer.objects.active=active
    scene.frame_set(frame)
    return rigs
