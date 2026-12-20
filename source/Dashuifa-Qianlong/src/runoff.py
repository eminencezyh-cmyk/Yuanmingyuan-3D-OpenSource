"""Secondary motion after the collision at the sides of the stag.
Coat the bronze at the 12 incoming contacts. Form a narrow mobile ribbon,
keep it on the measured mesh until the undercut, then let it break away.
These are derived film and drop paths, not new fountain nozzles.
"""
import math,json,random,bpy
import numpy as np
from math import sin,cos,pi,tau,sqrt
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import common as g
from hydraulics import objmesh,mode,Drops,spray_network,prng,G,Threads
def tree(o):
    pts=[o.matrix_world@v.co for v in o.data.vertices]
    topo=[p.vertices[:] for p in o.data.polygons]
    return BVHTree.FromPolygons(pts,topo)
def choose(code):
    return g.group(next(n for n in g.cols if n.startswith(code)))
def cling(trunk,base,hit,vel,R,beads,tails):
    U=R.uniform
    s=1 if hit.y>0 else -1
    phase=U(-pi,pi)
    w0=U(.031,.047)
    def on_skin(x,z):
        origin=V((x,s*1.003,z))
        p,n,i,d=trunk.ray_cast(origin,V((0,-s,0)),1.086)
        return p
    path=[];strips=[];wr=[]
    for k in range(83):
        y=k*.0113
        advance=(1.-math.exp(-14.083*y))
        z=hit.z-y
        x=hit.x+advance*(.047*vel.x/vel.length+.014*sin(11.63*y+phase)+.005*sin(27.3*y+phase*1.7))
        centre=on_skin(x,z)
        if centre is None:break
        if path:
            step=centre-path[-1]
            if abs(step.y)>.029 or (step.y*s<-.011 and k>13) or step.length>.04:break
        width=w0*(.466+.84*advance)*(.939+.261*sin(12.6*y+phase)+.106*sin(49.31*y+phase))*math.exp(-1.54*y)
        sides=[];n=9
        for j in range(n):
            t=2*j/(n-1)-1
            q=on_skin(x+t*width,z)
            if q is None or abs(q.y-centre.y)>.029:break
            sides.append(q)
        if len(sides)!=n:
            if k>11:break
            # Narrow the contact patch at a silhouette.
            sides=[centre.lerp(q,.346)for q in (sides+[centre]*n)[:n]]
        path.append(centre);strips.append(sides);wr.append(width)
    if len(path)<8:raise AssertionError(('insufficient runoff',tuple(hit),len(path)))
    spin=V((0,s,0))
    # Edge beads are nudged outward. A low relief corrugation passes along the wet surface.
    pts=[];faces=[];delta=[[],[],[],[]]
    for j,row in enumerate(strips):
        for side in (1,-1):
            for k,q in enumerate(row[::side]):
                frac=k/(n-1);r=sin(pi*frac)
                h=(.00208+.00167*r+.00084*sin(25.117*frac+phase+.762*j))if side>0 else -.00108
                pts.append(q+spin*h)
                for m in range(4):
                    phi=j*(.447 if m<2 else 1.035)+phase+pi/2*(m%2)+frac*2.15
                    d=spin*(cos(phi)*(.000984 if m<2 else .000465))if side>0 else V((0,0,0))
                    delta[m].append(d)
        if j:
            st=2*n*(j-1)
            for k in range(n*2):
                a=st+k;b=st+(k+1)%(n*2)
                faces.append((a,b,b+2*n,a+2*n)[::s])
    # Match the two caps to each side of the body.
    faces.append(tuple(range(n*2))[::-s])
    faces.append(tuple(range(len(pts)-2*n,len(pts)))[::s])
    # Small trickles on the margins detach just before the underside.
    for idx in (0,n-1):
        pp=[row[idx]+spin*.0018 for row in strips]
        rr=[max(.0009,(.0033+.00117*cos(i*1.633+phase))*(1-.354*i/len(pp)))for i,p in enumerate(pp)]
        tails.add(pp,rr,g.film,6,tt=list(np.arange(len(pp))*.0096),fluct=.485,guide=spin,wave=3.761)
    for j in range(49):
        idx=R.randrange(max(1,int(.48*len(path))),len(path))
        pt=path[idx]+spin*.005
        d=V((U(-.151,.153),s*U(.046,.361),U(-1.469,-.737)))
        h=math.sqrt(d.z**2+2*G*(pt.z-g.POOL_Z))
        life=(h+d.z)/G
        # End secondary droplets at the bearing stone if their free path meets it.
        last=pt
        for step in range(1,13):
            x1=life*step/12
            p1=pt+d*x1-V((0.,0.,.5*G*x1*x1))
            vec=p1-last
            touch,_,_,distance=base.ray_cast(last,vec.normalized(),vec.length)
            if touch is not None:
                life*=((step-1)+distance/vec.length)/12;break
            last=p1
        beads.add(pt,d,max(.013,life),U(.00163,.0051),U(1.37,4.668))
    return pts,faces,delta,dict(start=list(path[0]),end=list(path[-1]),start_error_m=float((path[0]-hit).length),stations=len(path),width_max_m=max(wr)*2)
def stage(records):
    bpy.context.view_layer.update()
    stag=next(o for o in g.s.objects if o.name.startswith('D01') and '铜铸身躯' in o.name)
    rock=next(o for o in g.s.objects if o.name.startswith('D01') and '池底承砖' in o.name)
    trunk=tree(stag);base=tree(rock)
    state=prng.getstate()
    ret=[];network=spray_network(g.drop)
    for code,indices in [('W02',range(2,12)),('W03',range(12,14))]:
        choose(code)
        beads=Drops();tails=Threads()
        points=[];faces=[];waves=[[],[],[],[]]
        for n in indices:
            prng.seed(7774+817*n)
            R=random.Random(1771+n*163)
            item=next(r for r in records if r['id']=='D%02d'%n)
            pts,ff,dd,meta=cling(trunk,base,V(item['impact']),V(item['velocity']),R,beads,tails)
            meta['id']=item['id'];ret.append(meta)
            k=len(points)
            points.extend(pts);faces.extend([tuple(i+k for i in f)for f in ff])
            for a,b in zip(waves,dd):a.extend(b)
        nm='十犬' if code=='W02' else '两翼卷尾兽'
        o=objmesh(nm+' · 鹿身贴流与收水边',points,faces,g.film,True,(-11.25,0,1.59))
        for m,v in enumerate(waves):
            formula=('cos'if m%2==0 else'sin')+'(-frame*%.6f)'%(.8745 if m<2 else 1.47984)
            mode(o,('沿身流'if m<2 else'细脉')+(' · 甲'if m%2==0 else ' · 乙'),v,formula)
        tails.finish(nm+' · 鹿腹两侧水珠',speed=.974)
        beads.emit(nm+' · 鹿身沥水',network)
    prng.setstate(state)
    assert len(ret)==12
    print('CONTACT SKIN',len(ret),'lines',min(r['stations']for r in ret),max(r['stations']for r in ret),'stations, largest step to target',max(r['start_error_m']for r in ret),flush=True)
    (g.W/'runoff.json').write_text(json.dumps(ret,ensure_ascii=False,indent=2),encoding='utf8')
    return ret

def falling(records):
    """Stretch out the descending drops of each lotus by its local instantaneous velocity."""
    state=prng.getstate();network=spray_network(g.lace)
    n=0
    for ix,(tower,part) in enumerate([('T03',False),('T03',True),('T13',False),('T13',True)]):
        choose('W%02d'%(7+ix));spray=Drops()
        prng.seed(2663+ix)
        R=random.Random(44891+ix);U=R.uniform
        for rec in records:
            if not rec['id'].startswith(tower)or part!=('-C' in rec['id']):continue
            big='-L' in rec['id']
            pos=V(rec['source']);v=V(rec['velocity']);stop=rec['duration'];r=rec['radius']
            for k in range(339 if big else 293 if part else 93):
                # A spray separates at or after the vertex and remains under gravity after release.
                u=U(.245,.756) if part else U(.409,.823)
                t=u*stop
                fall=V((0,0,-G))
                dv=V((U(-1.,1.),U(-1.,1.),0))*U(.032,.195)
                p=pos+v*t+fall*(t*t*.5)+dv*U(.101,.671)
                vel=v+fall*t+dv
                vel.z+=U(-.213,.109)
                life=(vel.z+sqrt(vel.z**2+2*G*(p.z-g.POOL_Z)))/G
                stretch=U(1.487,4.682)*(.971+(1.331 if part else .689)*u)
                spray.add(p,vel,life,r*U(.083,.227)*(1.43 if part else 1.),stretch,t)
        n+=len(spray.p)
        spray.emit(('西塔' if tower=='T03'else '东塔')+('宝顶 · 高处落珠'if part else'莲花 · 风中回珠'),network)
    prng.setstate(state)
    print('FALLING LOTUS DROPS',n,flush=True)
