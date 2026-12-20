"""Recess the castings behind the opening, shaping the first section of each wet jet
from inside the oral vault. Preserve the original timing, parabolic free span and receiver.
"""
import bpy,numpy as np,hashlib,math
from mathutils.bvhtree import BVHTree
from pathlib import Path
from domains import field
from brokenwater import unit,Z,G
from rainlib import basic
# In the mouth frame, mm. Setback, height at recessed seat, half width, half height.
CUT={'马':(38.,8.8,12.95,11.94),'牛':(70.,2.36,14.,13.96),'龙':(104.,.3,14.3,14.5),
     '鼠':(30.,5.1,12.3,9.24),'兔':(26.,4.55,11.57,8.25),'猴':(27.,1.,11.5,10.5),
     '虎':(62.,8.71,14.12,13.05),'羊':(57.,7.27,13.36,11.21),'猪':(81.,-.58,13.93,13.63),
     '狗':(81.,1.21,13.94,13.85),'鸡':(66.,4.35,13.13,12.77),'蛇':(103.,-1.27,13.54,13.67)}
def ease(t):
    u=np.clip(t,0.,1.)
    return u*u*(3.-2.*u)
def rise_at(z,V,d):
    Hspeed=np.linalg.norm(V[:2]);tm=d*.001/Hspeed
    rise=V[2]*tm*1000.-.5*G*tm*tm*1000.
    fade=1.-ease((d-3.)/80.)
    return rise+fade*((.18 if z in '兔鼠猴' else .84)-.113*d/(1.+np.exp(d/17.)))
def contacts(points,triangles):
    t=np.asarray(triangles,dtype='i4')
    b=BVHTree.FromPolygons(points.tolist(),t.tolist(),all_triangles=True)
    hits=[(i,j)for i,j in b.overlap(b)if i<j and not(set(t[i])&set(t[j]))]
    return len(hits)
def set_cast(o,q,X,D,eye,seat,tarnish):
    z=o.name[0];m=o.data
    dep,H,rw,rh=CUT[z]
    raw=field(m.vertices,'co',3,'f')
    idx=eye[z+'i'];ring=eye[z+'r'];lens=~ring
    assert len(idx)==890 and ring.sum()==528 and np.allclose(raw[idx],eye[z+'p'],atol=.0000008)
    n=unit(D+.425*Z);b=np.cross(n,X)
    v=(raw[idx]-q)*1000.
    x=v@X;t=v@n;y=v@b;r=np.hypot(x,y)
    R=r[ring];A=t[ring];dist=-A.min()
    # Turn the outer cylinder into the gently dished back of the cast instead of leaving
    # a bright cylindrical ferrule at the lip. Deep-recess values correspond to the original seat.
    u=x[ring]/R;w=y[ring]/R
    radius=(R-18.6)*.158
    size=1.+radius*(.59 if dep>54. else 1.)
    a=np.arctan2(w,u)
    size*=1.+.024*np.sin(3*a+.8)+.014*np.cos(5*a+.31)
    # A flared, almost flush inlet. Inner faces meet the bore directly below the irregular seat.
    delta=-dep+(A+1.)*.339-3.42*np.maximum(0.,R-19.42)-.863*(R-19.)**2*.099
    delta+=.593*np.cos(a+.25)*np.sin(a*2.-.35)
    yy=H+rh*w*size-.049*(A+1.)
    points=np.zeros_like(v)
    points[ring]=X*(rw*u*size)[:,None]+D*delta[:,None]+Z*yy[:,None]
    # A physical dark end wall is retained inside the cast. It never sits across the visible outlet.
    T=t[lens];mid=.5*(T.max()+T.min())
    wall=-dep-.317*dist+(T-mid)*.425
    points[lens]=X*(x[lens]*(rw/16.15))[:,None]+D*wall[:,None]+Z*(H+.045*dist+y[lens]*(rh/16.15))[:,None]
    # Give the buried throat a continuous channel in the lower casting. The falloff
    # ends inside the jaws. Sides, chin silhouette, upper lip, nostrils and teeth stay fixed.
    rel=(raw-q)*1000.
    side=rel@X;depth=rel@D;height=rel@Z
    gate=ease((depth+dep+13.)/23.)*(1.-ease((depth+dep*.80)/(dep*.72)))
    lateral=1.-ease((np.abs(side)-5.)/21.)
    lower=ease((height+48.)/35.)*(1.-ease((height+2.)/15.))
    move=gate*lateral*lower*({'马':13.2,'羊':10.5,'鼠':10.1,'兔':10.1,'猴':5.5}.get(z,5.1))
    raw[:,2]-=move*.001
    raw[idx]=q+points*.001
    m.vertices.foreach_set('co',raw.ravel())
    # Keep the metal dark brown and rough inside the mouth, with a quiet wet sheen at the seat.
    hit=np.zeros(len(raw),dtype=bool);hit[idx]=True
    lp=field(m.loops,'vertex_index');start=field(m.polygons,'loop_start')
    pick=hit[lp[start]]
    assert np.array_equal(np.repeat(pick,field(m.polygons,'loop_total')),hit[lp])
    remap=np.zeros(len(raw),dtype=np.int32);remap[idx]=np.arange(len(idx))
    tris=field(m.loop_triangles,'vertices',3)
    tri=remap[tris[hit[tris[:,0]]]]
    same=ring[tri[:,0]]==ring[tri[:,1]]
    assert same.all()
    for ids in (ring[tri[:,0]],lens[tri[:,0]]):
        if contacts(points,tri[ids]):print('CAST CONTACT',z,contacts(points,tri[ids]),flush=True)
    mi=field(m.polygons,'material_index');old=mi.copy()
    m.materials.append(seat);m.materials.append(tarnish)
    mi[pick]=len(m.materials)-1
    mi[pick&(old==next(i for i,a in enumerate(m.materials) if '铜管内膛'in a.name))]=len(m.materials)-2
    m.polygons.foreach_set('material_index',mi);m.update()
    o['喉部收口 · 毫米']=list(CUT[z])
    return [round(float((points[ring]@D).max()),3),round(float((points[lens]@D).max()),3)]
def attr_set(data,name,values):
    a=data.attributes[name];kind='value'if values.ndim==1 else'vector'
    old=field(a.data,kind,1 if values.ndim==1 else values.shape[1],'f')
    old[:len(values)]=values
    a.data.foreach_set(kind,old.ravel())
def rebuild(src,X,D,V,Q):
    z=src['生肖'];m=src.data;dep,H,rw,rh=CUT[z]
    hero=z in '马兔牛'
    N=26 if hero else 18
    block=m.shape_keys.key_blocks;assert len(block)==5
    count=39 if hero else 22
    x=field(block[0].data,'co',3,'f').reshape(-1,3)
    t=field(m.attributes['飞行秒'].data,'value',1,'f')
    n=count*N
    assert np.isclose(np.ptp(t[:n].reshape(-1,N),axis=1),0).all()
    old=x[:n].astype('d').reshape(count,N,3)
    axis=old.mean(1)
    assert np.linalg.norm(axis[4])<1.e-6 and np.linalg.norm(Q-np.array(src.location))<1.e-6
    E=unit(np.cross(Z,V));Hspeed=np.linalg.norm(V[:2]);F=(V-Z*V[2])/Hspeed
    assert D@F>.992
    oldrad=np.linalg.norm(old[4]-axis[4],axis=-1).mean()
    # Redistribute the axial samples around the opening, leaving the rest of the stream intact.
    b=(12 if hero else 9) if dep>=55. else (9 if hero else 6)
    d0=-dep-12.5
    u=np.arange(count,dtype='d')
    stop=(axis@F)*1000.
    first_to_lip=np.linspace(d0,0.,b+1)
    arcfirst=stop[b]
    dist=stop.copy();dist[:b+1]=first_to_lip
    pull=1.-ease((u-b)/(count-b-4.5))
    dist[b+1:]=stop[b+1:]-arcfirst*pull[b+1:]
    assert np.min(np.diff(dist))>2.
    ax=dist[:,None]
    dep_in=ease((ax+dep)/dep)
    # Carry the flight tangent backwards through the opening. A slight contraction
    # inside avoids a sharp pressure bend at the upper lip.
    def flow_curve(d):return F*d+Z*rise_at(z,V,d)
    curve=flow_curve(ax)
    forward=unit(flow_curve(ax+.16)-flow_curve(ax-.16))
    B=np.cross(forward,E)
    phase=list(CUT).index(z)*1.709+.371
    k=1.-ease((ax-74.)/min(138.,dist[-3]-74.))
    # The stream starts slightly oval with fine fluting where it sheds the bronze. A small
    # unsteady, off-axis pressure component breaks the silhouette and the reflected sky.
    R0=(oldrad*1000.)+.51
    a=np.arange(N)[None,:]*math.tau/N
    olda=old[0]-axis[0]
    a+=math.atan2(float(olda[0]@unit(np.cross(V,E))),float(olda[0]@E))
    a=a+.072*np.sin(ax*.051+phase)
    u=np.cos(a);w=np.sin(a)
    reach=ease((ax+dep+6.)/(dep+5.))
    rbase=R0*(1.+.028*np.exp(-((ax+8.)/19.1)**2)-.057*np.exp(-((ax-63.)/44.)**2))
    rx=rw*1.098+(rbase*1.02-rw*1.098)*dep_in
    ry=rh*1.096+(rbase*.959-rh*1.096)*dep_in
    ry*=1.-(.15 if z in '兔鼠猴' else .058)*(1.-ease((ax+8.)/42.))
    var=1.+.024*np.sin(3.*a+.8)+.014*np.cos(5.*a+.31)
    var+=reach*(.048*np.sin(3.*a-.051*ax+phase)+.025*np.cos(7.*a+.037*ax)+.051*np.cos(2.*a+.062*ax+phase))
    var+=.04*reach*np.cos(4.*a+ax*.099+phase*.32)+.021*reach*np.sin(6.*a-ax*.213+phase)
    dr=E*(.227*np.sin(ax*.137+phase)*reach)+B*(.26*np.cos(ax*.081+phase)*reach)
    radial=(E*(u*rx*var)[...,None]+B[:,None,:]*(w*ry*var)[...,None])
    pts=.001*((curve+dr)[:,None,:]+radial)
    mix=k[...,None]
    assert pts.shape==old.shape
    base=old+(pts-old)*mix
    assert np.max(np.abs(base[-2:]-old[-2:]))<1.e-6
    # Shift flow coordinates as well. An upstream coordinate stays negative for shading,
    # but the gate clips the entire recessed throat on the same frame as the mouth.
    ph=ax*.001/Hspeed
    uv=field(m.attributes['水束流坐标'].data,'vector',3,'f')[:n].reshape(count,N,3)
    vv=np.stack((np.sum(radial*E,axis=-1)*.001,np.sum(radial*B[:,None,:],axis=-1)*.001,ph*.631+np.zeros_like(u)),axis=2)
    attr_set(m,'水束流坐标',(uv+(vv-uv)*mix).reshape(-1,3))
    attr_set(m,'飞行秒',np.repeat(np.maximum(0,ph.ravel()),N))
    # Relative shape-key offsets stay in the same local space as the rest of each stream.
    data=[field(q.data,'co',3,'f') for q in block]
    for r,vals in enumerate(data):
        if r==0:out=base
        else:
            off=vals[:n].reshape(count,N,3)-old
            pa=(.127*ax+3.*a+phase) if r<=2 else (.168*ax-2.*a+phase*.9)
            amp=.00068*reach[...,None]*(.78*unit(radial)+.30*(E if r<=2 else Z))*(1. if r<=2 else .57)
            twist=np.cos(pa) if r%2 else np.sin(pa)
            out=base+(1.-mix)*off+mix*amp*twist[...,None]
        assert np.isfinite(out).all()
        vals[:n]=out.reshape(-1,3)
    m.vertices.foreach_set('co',data[0].ravel())
    for j,q in enumerate(block):q.data.foreach_set('co',data[j].ravel())
    m.update()
    src['口内段长 · 毫米']=-d0
    pts1=np.arange(n,dtype='i4').reshape(count,N)
    a0=pts1[:-1].ravel();b0=np.roll(pts1,-1,axis=1)[:-1].ravel()
    tri=np.vstack((np.column_stack([a0,b0,b0+N]),np.column_stack([a0,b0+N,a0+N])))
    cross=[]
    offsets=np.array([v[:n]-data[0][:n] for v in data[1:]])
    for s in np.arange(8)*math.tau/8:
        for t in np.arange(4)*math.tau/4:
            co=data[0][:n]+np.einsum('i,ijk->jk',np.array([math.cos(s),math.sin(s),math.cos(t),math.sin(t)]),offsets)
            cross.append(contacts(co*1000.,tri))
    return dict(root_phases=len(cross),root_max_crossings=max(cross),inside_mm=-d0,rings=int(np.count_nonzero(k)),axis_z_mm=round(float(curve[b,2]),4),
                min_axial_mm=round(float(np.diff(dist).min()),4),unchanged_from_mm=round(float(dist[np.nonzero(k.ravel()==0.)[0][0]]),4))
def apply(s,new,root):
    eye=np.load(Path(__file__).with_name('spouts.npz'))
    # The parent build is verified by refine.py. The public copy has no soundtrack.
    with Path(__file__).with_name('spouts.npz').open('rb') as file:
        assert hashlib.file_digest(file,'sha256').hexdigest() == '8a35a1ee2a9906dbd5c81e32df5fcfbb4fda3fb5db3e3752a5a2a58531cca3fc'
    seat=basic('H60 · 喉内沉铜',(.012,.006,.004),.48,.38)
    tarnish=basic('H60 · 内口铜锈',(.048,.021,.011),.42,.74)
    report={}
    heads={o.name[0]:o for o in s.objects if '紫红铜兽首' in o.name}
    for src in sorted([o for o in s.objects if '飞行时间 s'in o],key=lambda ob:ob.name):
        z=src['生肖'];o=heads[z];Q=np.array(src['起点'])
        q=Q-np.array(o.matrix_world.translation)
        D=unit(q-Z*q[2]);X=unit(np.cross(Z,D))
        T=src['飞行时间 s'];V=(np.array(src['落点'])-Q)/T+.5*G*T*Z
        dep,_,rw,rh=CUT[z]
        CUT[z]=(dep,float(round(rise_at(z,V,-dep),4)),rw,rh)
        front=set_cast(o,q,X,D,eye,seat,tarnish)
        report[z]=dict(fore_edge_mm=front[0],wall_mm=front[1],profile_mm=CUT[z],**rebuild(src,X,D,V,Q))
        assert -report[z]['inside_mm']<front[0]<-24.
        print('BORE',z,report[z],flush=True)
    assert set(report)==set(CUT)
    from nostrils60 import resculpt
    noses=resculpt(s)
    return dict(nostrils=noses,mouthpieces=len(report),flow_basis='throat to free jet',by_sign=report)
