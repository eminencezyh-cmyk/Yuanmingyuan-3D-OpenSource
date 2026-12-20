"""Aerated parts of each splash. Position comes from the first impact ledger.
The free surfaces under these broken arcs are animated independently in flow.pools.
No projected image, noise decal, collision script or baked particle cache is used.
"""
import math,random
from math import sin,cos,pi,tau
from mathutils import Vector as V
import numpy as np
import common as g
from hydraulics import objmesh,mode,Drops,spray_network,prng,G
def group_for(side,strength):
    if not side:
        return 'W06'if strength==.812 else 'W04'if strength==1.54 else 'W01'
    if side<0:return 'W08'if strength==.716 else'W07'
    return 'W10'if strength==.716 else'W09'
def build(hits):
    state=prng.getstate()
    prng.seed(164219)
    R=random.Random(17591786);U=R.uniform
    batches={}
    for side,data in hits.items():
        for x,y,k in data:
            if k<=.24:continue # the return from the deer's chest is a drip, not a jet
            batches.setdefault(group_for(side,k),[]).append((x,y,k))
    network=spray_network(g.aerated)
    total=0;cells=0
    for code,sites in batches.items():
        key=next(n for n in g.cols if n.startswith(code))
        g.group(key);drops=Drops()
        pts=[];faces=[];md=[[],[],[],[]];mask=[]
        for x,y,k in sites:
            cells+=1
            # The lip at the point of entry is interrupted. At the large returns
            # several individual spouts fall across a broader wet footprint.
            disk=(.092+.195*k) if k!=.91 else .134
            if k==.812: disk=.218
            if code in ('W08','W10'):disk=.187
            count=5 if k>1.2 else 3
            if code=='W06':count=2
            seed=U(0,tau)
            for j in range(count):
                phase=U(0,tau)
                A=seed+tau*(j+U(.02,.29))/count
                extent=tau*U(.42,.954)/count
                scale=disk*U(.594,1.024)
                crest=scale*U(.139,.438)
                alpha=U(-.192,.281)
                N=R.randint(12,20)
                base=len(pts)
                # The strip folds back below the water. The front and rear
                # positions of every return share a seam under the surface.
                for i in range(N):
                    t=i/(N-1);a=A+t*extent
                    x1=cos(a);y1=sin(a)
                    footprint=scale*(.81+.087*sin(7*a+phase)+.065*cos(11*a)+U(-.034,.043))
                    gate=sin(pi*t)**.61
                    h=crest*gate*(.698+.239*cos(a*7+phase)+.208*sin(a*17+seed)+U(.013,.335))
                    pop=h*(1.+.44*(i%4==1))
                    shape=[(.187,-.037),(.246,.014+h*.284),(.428+alpha*.21,pop),(.584,h*.259+.006),
                           (.774,.012+gate*.003),(1.016,-.013),(.684,-.042),(.261,-.044)]
                    for n,(factor,z) in enumerate(shape):
                        d=footprint*factor
                        u=phase+6.71*t+d*22.81;v=phase*.219-10.73*t+9.24*d
                        tall=0 if z<0 else min(1.,gate*(.33+z*7.41))
                        pts.append((x+x1*d,y+y1*d,g.POOL_Z+z))
                        for m in range(4):
                            wave=(u if m<2 else v)+pi/2*(m%2)
                            off=tall*scale*(.097 if m<2 else .036)*cos(wave)
                            md[m].append((x1*off,y1*off,tall*scale*sin(wave)*(.088 if m<2 else .041)))
                # Across the angular span the strip is closed with two end caps.
                for i in range(N-1):
                    for k0 in range(8):
                        q=base+8*i+k0;b=base+8*i+(k0+1)%8
                        faces.append((q,b,b+8,q+8))
                        mask.append(0 if k0 in (0,4,5,6,7) else 1)
                faces.extend([tuple(base+n for n in reversed(range(8))),tuple(base+(N-1)*8+n for n in range(8))])
                mask.extend([0,0])
            num=int((73 if k<.9 else 103)*max(.6,k))
            for i in range(num):
                a=U(0,tau)
                q=V((cos(a),sin(a),0))
                loc=V((x,y,g.POOL_Z+U(-.0007,.016)))+q*(disk*U(.049,.681))
                rise=U(.009,.126)**1.25*(1.12*k+.47)
                vz=math.sqrt(2.*G*rise)
                w=V((0.,0.,vz))+q*(U(.261,1.69)*min(1.14,k+.274))
                drops.add(loc,w,2*vz/G*U(.836,1.057),U(.0023,.0097)*min(1.2,k+.419),U(1.,2.564))
        total+=len(drops.p)
        o=objmesh(code+' · 飞泉落处碎浪',pts,faces,g.film,True,sites[0][0:2]+(g.POOL_Z,))
        o.data.materials.append(g.mats[g.aerated])
        o.data.polygons.foreach_set('material_index',np.asarray(mask,dtype='i'))
        for j in range(4):
            speed=.6849 if j<2 else 1.09173
            formula=('cos'if j%2==0 else 'sin')+'(frame*%.7f)'%speed
            mode(o,('水裙'if j<2 else '碎浪')+(' · 同相'if j%2==0 else' · 正交'),md[j],formula)
        o['受水处']=len(sites)
        drops.emit(code+' · 卷入气泡的落水飞珠',network)
    prng.setstate(state)
    print('IMPACT LIPS',cells,total,'AIR-LADEN DROPS',flush=True)
