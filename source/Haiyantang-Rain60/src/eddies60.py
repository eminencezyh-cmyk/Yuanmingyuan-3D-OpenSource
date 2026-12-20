"""Small free-surface cascades. An overflow separates into lobes at the lip.
The broad sheets narrow, turn and split with elevation loss. Detached water uses ballistic particles.
"""
from math import sin,cos,pi,tau,sqrt
import math,bpy,numpy as np,random,collections
from domains import Blocks,field
from brokenwater import Water,unit,Mist,G,Z,liquid
from rainlib import Graph
from finish60 import lamp
R=random.Random(63201213);U=R.uniform

def foam_response(m):
    g=Graph(m.node_tree,-3324,-1896)
    p=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED');coord=g.pos()
    advect=g.node('CombineXYZ','顺落程带走的泡沫')
    advect.inputs[2].driver_add('default_value').driver.expression='(frame-1)*.023183'
    pos=g.vec('ADD',coord,advect.outputs[0])
    curl=g.noise(g.vec('MULTIPLY',pos,(1.5,1.5,.529)),72.72,3.17,.1832)
    spots=g.noise(g.vec('MULTIPLY',pos,(1.1,1.1,.833)),207.8,2.6,.28)
    air=g.invlerp(g.plus(g.times(.629,curl),g.times(.371,spots)),.494,.687)
    g.set(p.inputs['Transmission Weight'],g.plus(.993,g.times(-.54,air)))
    g.set(p.inputs['Roughness'],g.plus(.018,g.times(.143,air)))
    g.set(p.inputs['Emission Strength'],g.times(.063,air))
    g.bump(p.inputs['Normal'],spots,.001174,.608,'细小气泡的散光')

def split(old,width,thickness,out,bulk,foamy,splashes,main):
    q=old.mean(1).astype(float);a=q[0];b=q[-1];h=a[2]-b[2]
    vec=unit((b-a)*(1.-Z));side=np.cross(Z,vec)
    # A short overflow is partly laminar. Small transverse differences separate the lips further down.
    vz=.17 if h>.08 else .39;life=(vz+sqrt(vz*vz+2*G*h))/G
    if h<.075:life=max(life,.142);vz=(.5*G*life**2-h)/life
    speed=(b-a)/life+.5*G*life*Z
    active=h>.094
    if not active:slices=[-1.,1.]
    elif width>.071 and R.random()<.655:slices=[-1.,U(-.661,-.193),U(.116,.625),1.]
    elif R.random()<.866:slices=[-1.,U(-.44,.454),1.]
    else:slices=[-1.,1.]
    basephase=U(0.,tau);roll=U(-.426,.426);drift=U(-.0117,.0117)
    for k,(lo,hi) in enumerate(zip(slices,slices[1:])):
        shade=U(-.007,.007);middle=.5*(lo+hi)
        N=34 if main else 22
        step=63 if main else 41
        u=np.linspace(-.032,1.038,step)[:,None];w=np.clip(u,0.,1.)
        t=u*life;ang=np.arange(N)[None,:]*tau/N;ct=np.cos(ang);st=np.sin(ang)
        tangent=unit(speed-G*t*Z);up=np.cross(tangent,side)
        factor=np.sqrt(np.linalg.norm(speed)/np.linalg.norm(speed-G*t*Z,axis=-1))[:,None]
        v0=U(-.11,.13);phase=basephase+U(-.69,.69)
        swell=width*middle*(1.+w*U(.005,.382))
        swell+=w*(.0033*np.sin(12*w+basephase)+drift)
        burst=np.sin(w*pi)*w
        extra=middle*shade*w+v0*burst*.12
        mid=a+t*speed-.5*G*t*t*Z+side*swell+up*extra
        # The long ridge tapers as the sheet accelerates; collapse into a rounder jet at its end.
        beta=roll*w+U(-.43,.43)*w*np.sin(5.14*w+phase)+.118*np.cos(12.*w+phase)
        e1=np.cos(beta)*side+np.sin(beta)*up;e2=np.cross(tangent,e1)
        wide=width*.5*(hi-lo)*(1.045-w*U(.148,.374))*(factor**.591)
        wide*=1.+.099*np.cos(10*w+phase)*(.75+.25*w)+.11*w*np.sin(17*w+2*phase)
        fat=thickness*(factor**.987)*(.951+.104*np.sin(21*w+phase))
        scale=1.+.079*np.cos(3*ang+.13+phase+w*8)+.071*w*np.sin(6*ang+7.416*w+phase)
        aa=wide*ct*scale
        bb=fat*st*scale*(1.+.277*ct**4+.124*np.cos(2*ct+phase))
        bb+=fat*(.14+.52*w)*np.sin(5.41*ct+6.97*w+phase)*np.cos(4.2*w-ct+phase)
        pts=mid[:,None,:]+e1[:,None,:]*aa[...,None]+e2[:,None,:]*bb[...,None]
        env=(.147+.853*w)
        de=env*(.0035+.071*wide);dep=env*(.0009+.227*fat)
        major=e1[:,None,:]*(de*(.618+.469*ct))[...,None]+e2[:,None,:]*(dep*(.984+.38*st))[...,None]
        minor=e1[:,None,:]*(de*(.267+.152*ct))[...,None]+e2[:,None,:]*(dep*(.798+.293*st))[...,None]
        out.wave(pts,foamy if k==1 and len(slices)>3 else bulk,[(major,phase+.682*ct+.739*np.sin(5.12*w)),
                 (minor,basephase+1.782*k+2.07*ct+.25*np.sin(9.8*w+phase))],t)
        if not active:continue
        # Each stream sheds droplets at its own edge. All visible drop lifetimes end inside the receiving bowl.
        for j in range(31 if main else 12):
            z=R.randrange(4,step-6);idx=0 if R.random()<.5 else N//2
            loc=pts[z,idx]
            vel=speed-G*t[z]*Z+U(-.184,.157)*side+U(-.204,.176)*vec+U(-.359,.271)*Z
            time=(vel[2]+sqrt(max(0.,vel[2]**2+2*G*(loc[2]-b[2]))))/G
            splashes.drop(loc,vel,time*U(.87,1.),.000634+R.random()**1.87*.0022,U(1.126,2.99))
        splashes.impact(b+Z*.0316+middle*side*width,17 if main else 9,.053,.065,.00297,.516)
    return len(slices)-1

def apply(s,new,root):
    orig=bpy.data.objects['澄流 · 束腰、分丝与自由跌落'];me=orig.data;layout=Blocks(me)
    col=orig.users_collection[0]
    assert len(layout.start)==127 and len(me.shape_keys.key_blocks)==5
    basis=layout.v;movement=[field(key.data,'co',3,'f')-basis for key in list(me.shape_keys.key_blocks)[1:]]
    water=liquid('阶水 · 跌水 / 收窄的水脊',.00353,.024,.154)
    ripple=liquid('阶水 · 跌水 / 碎丝水气',.00304,.032,.247)
    foam_response(ripple)
    out=Water();partials=total=kept=0;splash=Mist()
    for k,n in enumerate(layout.length):
        points=layout.points(k);tag=me.materials[int(layout.slot[k])]
        if n not in (48*28,23*14):
            angular={76*20:20,38*8:8,24*8:8,17*6:6}.get(int(n))
            if angular is None:raise ValueError(('unknown profile',k,n))
            # The far lion's 23 x 14 stream is handled separately below.
            out.add(points.reshape(-1,angular,3).tolist(),tag,True,True)
            for i,arr in enumerate(movement):out.bands[i].append(arr[layout.start[k]:layout.end[k]])
            kept+=1
            continue
        main=n==48*28;angular=28 if main else 14
        raw=points.reshape(-1,angular,3)
        if raw[0,:,2].mean()>6.58:
            out.add(raw.tolist(),tag,True,True)
            for i,arr in enumerate(movement):out.bands[i].append(arr[layout.start[k]:layout.end[k]])
            kept+=1;continue
        a,b=raw[0].mean(0),raw[-1].mean(0);side=unit(np.cross(Z,b-a));forward=unit(raw[1].mean(0)-a)
        flat=unit(np.cross(forward,side))
        wide=float(np.ptp((raw[0]-a)@side)*.5);thick=float(np.ptp((raw[0]-a)@flat)*.5)
        assert .029<=wide<.138 and .003<thick<.039,(wide,thick)
        total+=split(raw,wide,thick,out,water,ripple,splash,main);partials+=1
    assert partials==52 and kept==75,(partials,kept)
    o=out.finish(col,'阶水 · 分股、侧卷与落水处的碎丝')
    spray=splash.emit(col,'阶水 · 脱离射流的边珠')
    orig.hide_render=True;orig.hide_viewport=True
    obj=bpy.data.objects.get('阶钵 · 檐间的反光')
    if obj:obj.data.energy=39.7
    return dict(drops=len(splash.path),lobes=total,rapids=partials,retained=kept,vertices=len(o.data.vertices))
