"""Chisel the exposed hands in the stone. Keep each inherited contact centreline,
the postures, sockets and prop placement. Coordinates in this pass are mesh-local mm.
"""
import bpy,bmesh,numpy as np,math
from domains import Blocks
from mathutils import Vector as V
from math import pi,tau
def normalize(x):
    return x/np.maximum(np.linalg.norm(x,axis=-1,keepdims=True),1.e-10)
def smooth(t):
    t=np.clip(t,0.,1.);return t*t*(3-2*t)
def bell(x,w):
    return np.exp(-np.square(x/w))
def resample(p,t):
    e=np.vstack([p[0]*2.-p[1],p,p[-1]*2.-p[-2]])
    i=np.clip(np.floor(t).astype(int),0,len(p)-2);u=(t-i)[:,None]
    a,b,c,d=e[i],e[1+i],e[2+i],e[3+i]
    return b+.5*u*((c-a)+u*((2*a-5*b+4*c-d)+u*(3*b-a-3*c+d)))
def relax(p,n=2):
    out=p.copy()
    for _ in range(n):out[1:-1]=.27*out[:-2]+.46*out[1:-1]+.27*out[2:]
    return out
def series(q,k):
    a=q.v[q.start[k]:q.end[k]].astype('d')*1000.
    sides={99:9,88:8,110:10,81:9,90:10,392:8}[len(a)]
    ring=a.reshape(-1,sides,3)
    p=ring.mean(1)
    radius=np.median(np.linalg.norm(ring-p[:,None,:],axis=-1),axis=1)
    return p,radius
def frame(c,side,guide):
    t=normalize(np.gradient(c,axis=0))
    n=normalize(np.cross(t,side))
    if n[len(c)//2]@guide<0:n=-n
    b=normalize(np.cross(t,n))
    return t,n,b
def sculpt(p,rad,j,spread,kind,hero,guard=False):
    # Follow a nail along the outside of the terminal phalanx. Neither its
    # raised plate nor the incised margin is a separate overlapping object.
    thumb=j==4
    sides=(36 if hero else 24);rings=52 if hero else 34
    if thumb or kind=='rest':rings+=6
    n=len(p);x=np.linspace(0.,1.,rings)
    distance=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    fit=np.interp(x*distance[-1],distance,np.arange(n))
    p0=relax(p,6 if guard else (1 if kind=='rest'else 2))
    # exact base and end centres, same prop and wrist references
    center=resample(p0,fit)
    rr=resample(rad[:,None],fit)[:,0]
    if thumb:
        guide=p[n//2]-.5*(p[0]+p[-1])
        plane=normalize(np.cross(p[n//2]-p[0],p[-1]-p[0]))
        if np.linalg.norm(plane)<.6:plane=spread
    else:
        guide=p[n//2]-.5*(p[0]+p[-1]) if kind=='grip' else np.array([.0,0.,1. if kind=='rest' else -1.])
        plane=spread
    tan,D,B=frame(center,plane,guide)
    assert np.min(np.linalg.norm(D,axis=1))>.99
    # The tip stays round while the bearing surface flattens on the object side.
    radius=rr*(.961 if kind=='grip' else .955)
    base=float(np.median(radius))
    cap=8 if hero else 6
    v=np.linspace(.0,.5*pi-.039,cap+1)[1:]
    axis=rad[-2]*.715-1.22
    extension=axis*np.sin(v)
    center=np.concatenate((center,center[-1]+extension[:,None]*tan[-1]),axis=0)
    D=np.vstack((D,np.tile(D[-1],(cap,1))));B=np.vstack((B,np.tile(B[-1],(cap,1))))
    radius=np.r_[radius,radius[-1]*np.cos(v)][:,None]
    arc=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(center,axis=0),axis=1))]
    L=arc[-1]
    t=(arc/L)[:,None]
    beta=2.*pi*np.arange(sides)[None,:]/sides
    ct=np.cos(beta);st=np.sin(beta)
    across=np.arctan2(st,ct)*base
    dorsal=smooth((ct+.08)/.54)
    outside=smooth((ct+.45)/.9)
    mid=.451 if thumb else [.398,.425,.406,.372][j]
    distal=.711 if thumb else [.704,.694,.713,.662][j]
    a=t+.028*st+.008*np.cos(3*beta+.38*j)
    # Slight ridge above the flexion cuts and paired, shallow tool marks.
    ridge=(1.34 if thumb else 1.15)*bell(a-mid,.096)+.77*bell(a-distal,.066)
    taper=(.48 if thumb else .64)*bell(t-.558,.128)+.48*bell(t-.777,.108)
    irregular=.13*np.sin(t*14.7+.85*j+2.7*beta)
    profile=(ridge*(.54+outside*.48)-taper*(.23+.69*outside)+irregular)
    start=smooth((t-.03)/.158);end=smooth((1.-t)/.091)
    r=radius+profile*start*end
    # Readable planar facets from the chisel, with a round transition on both sides.
    squared=1.+.098*smooth((t-.17)/.21)*end*(np.sin(2.*beta)**2)
    f=(a-mid+.011*np.cos(beta*3.))*L
    f2=(a-distal+.007*np.sin(2*beta))*L
    crease=(1.48*bell(f,1.52)+.61*bell(f+3.55,1.18)+1.14*bell(f2,1.45)+.41*bell(f2-3.18,1.1))
    crease*=bell(across,base*1.17)*dorsal
    # Sculpt a flowing U-shaped nail fold in the actual ring surface.
    width=base*(.621 if thumb else .569)
    length=min(base*.792,L*.101)
    offset=L-arc[:,None]-length-2.23
    cros=across+.44*np.sin(3*t+j)
    dist=((np.abs(cros/width)**3.07+np.abs((offset+.42*np.sin(beta))/length)**3.07)**(1/3.07)-1.)*width
    surface=smooth((.61-dist)/1.46)*dorsal
    nail=(.26*surface+(.73*ct-.61)*surface-1.24*bell(dist,1.029)*dorsal)
    # Deliberate stone joins at each palm are internal to the relief.
    across_scale=(1.-(.014+.024*j if j<4 else .007)*bell(t-.695,.243))
    dx=ct*r*squared-crease+nail*end
    dy=st*r*squared*across_scale
    dx+=.71*bell(t-.251,.124)*dorsal*bell(across,base*.75)
    dx-=.16*r*bell(t-.82,.102)*bell(across,base*.84)*surface
    pts=center[:,None,:]+D[:,None,:]*dx[:,:,None]+B[:,None,:]*dy[:,:,None]
    # Fold prevention on the concave side. For a tube along an arclength
    # parameter, the remaining longitudinal scale is 1 - curvature dot offset.
    # Respect a safety margin only on tight bends, leaving the nail side intact.
    if guard:
        kappa=np.gradient(tan,axis=0)/np.maximum(.12,np.linalg.norm(np.gradient(center[:rings],axis=0),axis=1))[:,None]
        curvature=np.vstack((kappa,np.zeros((cap,3))))
        delta=pts-center[:,None,:]
        reach=np.sum(delta*curvature[:,None,:],axis=2)
        corrected=(.441+.235*np.tanh((reach-.441)/.235))/np.maximum(reach,.001)
        corr=np.where(reach>.441,corrected,1.)
        corr=np.minimum.reduce([corr,np.r_[corr[1:],corr[-1:]],np.r_[corr[:1],corr[:-1]]])
        corr=relax(corr,2).clip(.28,1.)
        pts=center[:,None,:]+delta*corr[:,:,None]
    assert np.isfinite(pts).all()
    return pts,float(np.linalg.norm(center[0]-p[0])),float(np.linalg.norm(center[rings-1]-p[-1]))
def strap(p,rad):
    x=np.linspace(0,len(p)-1,2*len(p)-1)
    rows=resample(p,x)
    t=normalize(np.gradient(rows,axis=0))
    u=np.cross(t[0],np.array([1.,0.,.0]))
    d=[]
    for a in t:
        u=normalize(u-a*(a@u));d.append(u)
    D=np.array(d);B=np.cross(t,D)
    ang=2.*pi*np.arange(24)[None,:]/24.
    # A slightly flattened strap with a small recessed border.
    f=(1.+.054*np.sin(2.*ang)**2-.068*bell(np.abs(np.cos(ang))-.706,.148))
    x=np.cos(ang)*f*7.242;y=np.sin(ang)*f*6.882
    return rows[:,None,:]+D[:,None,:]*x[:,:,None]+B[:,None,:]*y[:,:,None]
def rows_into(bm,arr,slot):
    z,n,_=arr.shape
    points=[bm.verts.new(q) for q in (arr.reshape(-1,3)*.001).tolist()]
    def make(v):
        f=bm.faces.new(v);f.smooth=True;f.material_index=slot
    make(points[:n][::-1])
    for a in range(0,n*(z-1),n):
        for i in range(n):
            k=a+i;l=a+((i+1)%n)
            make((points[k],points[l],points[l+n],points[k+n]))
    make(points[-n:])
    return len(points)
def apply(s,new,root):
    report={};total=0;allanchors=[]
    for ob in [o for o in s.objects if '汉白玉交领宽袍坐像'in o.name]:
        name=ob.name[0]
        assert not ob.animation_data and not ob.data.shape_keys
        if name in '蛇狗':
            report[name]=dict(gesture='sleeves',fingers=0)
            continue
        me=ob.data;q=Blocks(me);before=len(me.vertices)
        lengths=q.length.tolist();groups=[]
        for a in range(len(lengths)-9):
            if lengths[a:a+10]==[99,40]*4+[110,40]:groups.append((a,'grip'))
            if lengths[a:a+10]==[88,40]*4+[81,40]:groups.append((a,'rest'))
            if lengths[a:a+10]==[88,40]*4+[90,40]:groups.append((a,'support'))
        assert len(groups)==2,(name,groups,lengths[-42:])
        remove=set();patches=[];metadata=[];nails=0
        for a,kind in groups:
            hand=[series(q,k)for k in range(a,a+10,2)]
            spread=normalize(np.mean(hand[0][0][1:7]-hand[3][0][1:7],axis=0))
            for j,(p,rad) in enumerate(hand):
                guard=(name,nails) in {('虎',6),('虎',7),('羊',0),('羊',1),('羊',4),('猪',4)}
                arr,base,tip=sculpt(p,rad,j,spread,kind,name in '马牛兔龙',guard)
                assert base<.001 and tip<.001
                allanchors.extend((base,tip))
                patches.append((arr,int(q.slot[a+j*2])))
                metadata.append([kind,j,len(arr),arr.shape[1],p[0].round(4).tolist(),p[-1].round(4).tolist()])
                nails+=1
            remove.update(range(a,a+10))
        if name=='马':
            assert lengths[-2:]==[392,392]
            for k in [len(lengths)-2,len(lengths)-1]:
                patches.append((strap(*series(q,k)),int(q.slot[k])));remove.add(k)
        rm=np.flatnonzero(np.isin(q.id,list(remove)))
        bm=bmesh.new()
        bm.from_mesh(me);bm.verts.ensure_lookup_table()
        bmesh.ops.delete(bm,geom=[bm.verts[int(i)] for i in rm],context='VERTS')
        # Compact empty BMesh slots first. Splitting into independent index ranges
        # makes the rings directly selectable in Edit Mode on the saved figure.
        bm.to_mesh(me);bm.free();me.update()
        bm=bmesh.new();bm.from_mesh(me)
        order=len(bm.verts);count=0
        for arr,slot in patches:count+=rows_into(bm,arr,slot)
        bm.normal_update();bm.to_mesh(me);bm.free();me.update()
        assert len(me.vertices)==before-len(rm)+count
        now=Blocks(me)
        assert order==now.start[-len(patches)] and now.length[-len(patches):].tolist()==[a.shape[0]*a.shape[1] for a,b in patches],(name,order,now.start[-16:],now.length[-16:])
        ob['手部复核']='原持物与腕口不改。按四指和拇指原轴重刻指节、指甲及关节折痕。'
        ob['手部起点']=order
        import json
        ob['指轴记录']=json.dumps(metadata,separators=(',',':'))
        total+=count
        report[name]=dict(gesture=[g[1] for g in groups],fingers=nails,vertices=count,spans=len(patches))
        print('HANDS',name,report[name],flush=True)
    assert len(report)==12 and sum(t['fingers']for t in report.values())==100
    return dict(by_sign=report,total_digits=100,new_vertices=total,controls=len(allanchors),
                original_axis_end_max_delta_mm=round(max(allanchors),7),tolerance_mm=.001)
