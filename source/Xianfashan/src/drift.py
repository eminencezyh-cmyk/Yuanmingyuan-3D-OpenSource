"""An eddy at the west landing. The leaf samples the very same morph targets and animation as the water.
No drivers or scripts are required when the blend is opened.
"""
from __future__ import annotations
from math import *
import bpy,random,numpy as np
from mathutils import Vector,Matrix
import palette as P, craft as C
from craft import Batch
from layout import WATER_Z
def leafskin():
    m,g,b,o=P.start('水际　微卷的落叶','fallen','b89b34',.341,0.,.418)
    p=g.node('TexCoord',-1271,206).outputs['Object']
    c=g.noise(p,38.5,4.498,-1034,422,.717,.536).outputs[0]
    variation=g.ramp(c,[(.243,'4f552a'),(.411,'88882c'),(.558,'b4a438'),(.707,'ae7029'),(.81,'5e3f27')],-768,732)
    n=g.noise(p,849.,3.378,-922,-187,.618).outputs[0]
    age=g.ramp(n,[(.191,(.349,.269,.146,1.)),(.489,(.713,.751,.626,1.)),(.776,(1.402,1.237,1.036,1.))],-538,322)
    base=g.mix(variation,age,.716,-211,476,'MULTIPLY')
    bump=g.bump(n,.371,.00019,13,-227)
    g.hook(bump,b.inputs['Normal']);g.hook(base,b.inputs['Base Color'])
    tr=g.node('BsdfTranslucent',497,703);g.hook(base,tr.inputs['Color'])
    mx=g.node('MixShader',1133,622);mx.inputs[0].default_value=.182
    g.hook(b.outputs[0],mx.inputs[1]);g.hook(tr.outputs[0],mx.inputs[2]);g.hook(mx.outputs[0],o.inputs[0])
    P.surface('riblet','水际　主叶脉','d8b05c',.391,.22,bump=.000081,coat=.174)
    P.surface('ribDark','水际　叶柄','7b5230',.511,.37,bump=.000114,coat=.182)
def geometry(name,layer):
    # Scalloping and asymmetry occur along the actual lamina outline. The lowest part dips under water.
    r=random.Random(4020)
    def plane(t,side):
        x=.1493*(t-.512)
        j=max(.00059,sin(t*pi))
        a=.02142*(j**.749)*(1.132-.419*t)
        arc=.0051*sin(t*4.42-1.21)+.00284*t**2
        tip=.01072*t**6+.00413*(1.-t)**4
        k=.041*sin(23.*pi*t+.741*side)+.016*sin(51.*pi*t+.321*side)
        y=arc+side*a*(1.+.052*side+k*abs(side)**4)
        z=tip-.00094+.0011*sin(2.593*pi*t)*j+(.0038+.0013*sin(7.42*pi*t+.42))*side*side*j
        z+=.00226*side*sin(6.21*t-.38)*j+.00155*cos(19.626*t)*side**3*j
        z+=.00063*exp(-abs(side)*27)*j
        return (x,y,z)
    b=Batch();n=118;m=10
    # A thin watertight skin; a distinct upper and lower side catch the waterline differently.
    rows=[]
    for i in range(n+1):
        t=i/n
        q=[plane(t,2*j/m-1.)for j in range(m+1)]
        rows.append(q+[(x,y,z-.000149)for x,y,z in q[::-1]])
    b.skin(rows,'fallen',True,ends=True,flip=True)
    def spine(t,z=.000114):
        x,y,v=plane(t,0.)
        return (x,y,v+z)
    b.pipe([spine(i/46)for i in range(47)],[.000619-.000551*i/46 for i in range(47)],'riblet',8)
    p=spine(.0)
    b.pipe([(-.1,-.009,.001),(-.091,-.0088,.003),(-.0821,-.0064,.004),p],[.000526,.000617,.000719,.000722],'ribDark',9)
    for sign in (-1.,1.):
        for j in range(11):
            t=.078+.069*j+r.uniform(-.019,.019)
            q=[];end=r.uniform(.732,.982)
            for i in range(8):
                u=i/7
                x,y,z=plane(t+.143*u+.014*u*u,sign*u*end)
                q.append((x,y,z+.000107))
            b.pipe(q,[.000211-.000168*i/7 for i in range(8)],'riblet',6)
    o=b.flush(name,layer)
    o['制作']='叶身、主脉与二十二条次脉。根部与叶腹略浸入水，叶尖翘出水面。'
    return o
def travel(n,f):
    t=(f-2640.)/60.
    x=2.215+.137*sin(t*.214-.422)+.182*sin(t*.081+.42)+.014*sin(t*.511)
    y=95.647+.122*sin(t*.108-.38)+.106*sin(t*.276-.544)
    spin=2.156+.553*sin(t*.297+.23)+.19*sin(t*.934)
    return x,y,spin
def sampler(water,xs,ys):
    m=water.data;keys=m.shape_keys
    state=keys.animation_data
    channels=state.action.layers[0].strips[0].channelbag(state.action_slot)
    lookup={a.data_path:a for a in channels.fcurves}
    actions=[lookup[k.path_from_id('value')]for k in list(keys.key_blocks)[1:]]
    nearby={}
    def corner(i,j):
        k=int(i+len(xs)*j)
        if k not in nearby:
            home=np.array(m.vertices[k].co,dtype='d')
            var=np.array([tuple(n.data[k].co)for n in list(keys.key_blocks)[1:]],dtype='d')-home
            nearby[k]=home,var
        return nearby[k]
    def value(f,x,y,angle):
        i=int(np.searchsorted(xs,x))-1;j=int(np.searchsorted(ys,y))-1
        a=float((x-xs[i])/(xs[i+1]-xs[i]));b=float((y-ys[j])/(ys[j+1]-ys[j]))
        weights=np.asarray([q.evaluate(f)for q in actions])
        def point(col,row):
            home,var=corner(i+col,j+row)
            return Vector(home+weights@var)
        tl,tr,bl,br=point(0,0),point(1,0),point(0,1),point(1,1)
        # Blender may choose either diagonal of this near-planar water cell. Bilinear
        # interpolation lies between those choices. Bound the possible height difference.
        pos=(tl*(1.-a)+tr*a)*(1.-b)+(bl*(1.-a)+br*a)*b
        dx=(tr-tl)*(1.-b)+(br-bl)*b
        dy=(bl-tl)*(1.-a)+(br-tr)*a
        normal=dx.cross(dy).normalized()
        forward=(dx.normalized()*cos(angle)+dy.normalized()*sin(angle)).normalized()
        side=normal.cross(forward).normalized()
        matrix=Matrix([forward,side,normal]).transposed()
        return pos,matrix.to_quaternion(),float(abs(tl.z-tr.z-bl.z+br.z)*.25)
    return value
def build(water,xs,ys,group):
    leafskin()
    obj=geometry('曲阶 · 随波漂移的一枚叶',group)
    obj.rotation_mode='QUATERNION'
    place=sampler(water,xs,ys)
    frames=sorted(set(range(1,3601,6))|set(range(2510,2771,2))|{3600})
    prev=None;maximum=0.
    for f in frames:
        p,q,bound=place(f,*travel(0,f))
        maximum=max(maximum,bound)
        if prev and q.dot(prev)<0:q.negate()
        prev=q.copy()
        obj.location=p;obj.rotation_quaternion=q
        obj.keyframe_insert(data_path='location',frame=f,group='水面位移')
        obj.keyframe_insert(data_path='rotation_quaternion',frame=f,group='随水旋转')
    obj['取样间隔_s']=.1;obj['定位']='方河水面的四角双线性插值。近摄时每两帧重新定位。'
    obj['四角高度界_mm']=round(maximum*1000.,4)
    obj.animation_data.action.name='浮叶 · 水面与朝向'
    C.step('Leaf',maximum_local_quad_warp_mm=round(maximum*1000.,5),keys=len(frames))
