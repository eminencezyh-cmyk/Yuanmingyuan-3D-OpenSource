"""Flow-dependent absorption and entrained air at the impact surface in the 58 small cups.
Embed a per-vertex impact centre for the moving surface. No separate flat foam layers.
"""
import bpy,numpy as np,math
from math import tau,pi
from rainlib import Graph,ma
from domains import Blocks,field
from brokenwater import assign
def apply(s,new,root):
    ob=bpy.data.objects['积水 · 盆心卷气与交叠波纹'];m=ob.data
    grain=Blocks(m);containers=np.flatnonzero(np.isin(grain.length,[96*30,48*14]))
    assert len(containers)==58
    centers=np.array([grain.points(k).reshape(-1,96 if grain.length[k]==2880 else 48,3)[-1].mean(0)for k in containers])
    shapes=Blocks(bpy.data.objects['澄流 · 束腰、分丝与自由跌落'].data)
    targets={}
    for k,n in enumerate(shapes.length):
        if n not in [48*28,23*14,76*20]:continue
        angle={48*28:28,23*14:14,76*20:20}[int(n)]
        last=shapes.points(k)[-angle:].mean(0)
        closest=np.linalg.norm(centers-last,axis=1)
        j=int(np.argmin(closest))
        if closest[j]>.366:continue
        targets[j]=last
    assert 41<len(targets)<=54,len(targets)
    # Keep individual bubbles at their original positions. The new shader applies to liquid only.
    points=np.zeros((len(m.vertices),3),'f');height=np.zeros(len(m.vertices),'f')
    for j,k in enumerate(containers):
        edge=grain.points(k).reshape(-1,96 if grain.length[k]==2880 else 48,3)[4]
        goal=targets.get(j)
        if goal is None:continue
        sl=slice(grain.start[k],grain.end[k])
        points[sl]=goal
        height[sl]=np.clip((grain.v[sl,2]-float(np.mean(edge[:,2]))+.026)/.033,0.,1.)
    assign(m,'水钵冲击中心',points,True);assign(m,'积泡高度',height)
    fluid=ma('H60 · 浅水 / 冲击')
    g=Graph(fluid.node_tree,-3337,-2152);p=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED')
    at=g.pos();key=g.node('Attribute','每段水帘的实际终点');key.attribute_name='水钵冲击中心'
    h=g.node('Attribute','积水朝上的自由表面');h.attribute_name='积泡高度'
    delta=g.vec('MULTIPLY',g.vec('SUBTRACT',at,key.outputs['Vector']),(1.,1.,0.))
    radial=g.vec('DISTANCE',delta,(0.,0.,0.))
    tm=g.node('Value','水面行波');tm.outputs[0].driver_add('default_value').driver.expression='(frame-1)/60.'
    t=tm.outputs[0]
    phase=g.plus(g.times(radial,99.63),g.times(t,-25.1))
    def froth(scale,speed,label):
        wave=g.node('TexNoise',label);wave.noise_dimensions='4D';g.set(wave.inputs['Vector'],at)
        g.set(wave.inputs['W'],g.plus(g.times(t,speed),g.times(radial,-2.518)))
        g.set(wave.inputs['Scale'],scale);g.set(wave.inputs['Detail'],2.35);g.set(wave.inputs['Roughness'],.622)
        return wave.outputs[0]
    clusters=froth(27.59,3.66,'挟气团');pinpricks=froth(163.18,6.229,'泡核')
    phase=g.plus(phase,g.times(clusters,1.751))
    ripple=g.times(g.math('SINE',phase),g.times(h.outputs['Fac'],g.times(g.invlerp(radial,.316,.07),g.invlerp(radial,.023,.106))))
    cover=g.plus(g.times(.652,clusters),g.times(.348,pinpricks))
    radius=g.plus(radial,g.times(g.plus(cover,-.5),.323))
    strong=g.times(h.outputs['Fac'],g.invlerp(radius,.151,.036))
    salt=g.invlerp(g.plus(g.times(.374,clusters),g.times(.626,pinpricks)),.423,.623)
    amount=g.times(strong,g.plus(.038,g.times(.889,salt)))
    x=p.inputs;g.set(x['Transmission Weight'],g.plus(.997,g.times(-.722,amount)))
    g.set(x['Roughness'],g.plus(.023,g.times(.143,amount)))
    g.set(x['Emission Strength'],g.times(.0892,amount))
    g.bump(x['Normal'],ripple,.00291,.622,'冲击圈 · 向外传开的薄脊')
    g.bump(x['Normal'],g.times(strong,pinpricks),.00376,.819,'微泡的碎高光')
    bubble=ma('H60 · 碎泡')
    b=next(n for n in bubble.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    b.inputs['Roughness'].default_value=.074;b.inputs['Transmission Weight'].default_value=.728
    return dict(bowls=len(containers),impact_points=len(targets),envelope='0.043–0.164 m, perturbed',wave_speed=.252)
