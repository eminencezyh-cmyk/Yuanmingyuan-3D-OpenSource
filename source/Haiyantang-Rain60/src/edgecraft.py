"""Per-part finishing of the hall, both stair runs, galleries and animal portraits.
All units in metres. Preserve plumb lines, cornice returns, mouths and all existing animations.
Round transported cross-sections are resampled periodically. Corner cuts are limited by the actual
edge length in their own disconnected solid. No all-scene remeshing or global vertex merge.
"""
import bpy,math,collections,numpy as np
from math import pi,tau,acos,ceil
from functools import lru_cache
from domains import Blocks,field
@lru_cache(None)
def circle(ref,target):
    # Uniform trigonometric interpolation exactly reproduces circles and ellipses.
    f=np.arange(target)[:,None]/target
    q=f-np.arange(ref)[None,:]/ref
    W=1.+2*sum(np.cos(tau*j*q)for j in range(1,(ref+1)//2))
    if ref%2==0:W+=np.cos(pi*ref*q)
    return (W/ref).astype('f')
@lru_cache(None)
def cardinal(ref,target,cyclic=False,soft=0.):
    f=np.arange(target)*ref/target if cyclic else np.linspace(0.,ref-1,target)
    x=np.floor(f).astype(int);t=f-x
    ix=np.arange(target);M=np.zeros((target,ref))
    for j,v in enumerate([-.5*t*(1-t)**2,(1.-2.5*t*t+1.5*t**3),(.5*t+2.*t**2-1.5*t**3),-.5*(t*t)*(1.-t)]):
        k=x+j-1;k=k%ref if cyclic else np.clip(k,0,ref-1)
        M[ix,k]+=v
    if soft:
        A=M*(1.-2*soft)+soft*(np.roll(M,1,0)+np.roll(M,-1,0))
        if not cyclic:A[0]=M[0];A[-1]=M[-1]
        M=A
    return M.astype('f')
@lru_cache(None)
def shell(length,width,flipped):
    j=np.arange(width);q=(j+1)%width
    E=np.stack([j,q,q+width,j+width],axis=1).astype('i4')
    sides=(E[None,:,:]+np.arange(length-1,dtype='i4')[:,None,None]*width).reshape(-1,4)
    a=j[::-1];b=j+(length-1)*width
    if flipped:sides=sides[:,::-1];a=a[::-1];b=b[::-1]
    return np.concatenate([sides.ravel(),a,b]).astype('i4'),np.r_[np.full((length-1)*width,4,'i4'),width,width].astype('i4')
def formlist(code,label):
    if code in ('A04','A05','A06','A07','A08','A09','A10'):return .000186,48,1
    if code.startswith('A'):return .000268,36,0
    if code in ('F03','F04','F05','F06','F08') or '卷叶浮雕'in label:return .000217,44,1
    if code.startswith('F'):return .000324,40,0
    if code.startswith(('B','E','G')):return .000565,29,0
    if '收腰石座'in label or '衣缘细刻'in label:return .000202,36,0
    return .000356,28,0
def save(me,parts,chosen):
    # Keep the nonselected islands, including multi-material pieces, in source order.
    mask=np.zeros(len(parts.start),bool)
    for i,*_ in chosen:mask[i]=True
    keep=~mask[parts.id];left=~mask[parts.faces];lkeep=np.repeat(left,parts.sides)
    mapping=np.cumsum(keep,dtype='i4')-1
    verts=[parts.v[keep]];loops=[mapping[parts.lp[lkeep]]];sides=[parts.sides[left]]
    mat=[parts.mat[left]];smooth=[parts.smooth[left]]
    pos=len(verts[0])
    for i,new,flip in chosen:
        e,n=shell(len(new),new.shape[1],flip)
        loops.append(e+pos);sides.append(n);mat.append(np.full(len(n),parts.slot[i],dtype='i4'))
        smooth.append(np.ones(len(n),dtype=np.bool_))
        verts.append(new.reshape(-1,3));pos+=verts[-1].shape[0]
    verts=np.asarray(np.vstack(verts),dtype='f')
    loops=np.concatenate(loops).astype('i4');sides=np.concatenate(sides).astype('i4')
    starts=np.cumsum(sides,dtype='i4')-sides
    assert len(loops)==int(sides.sum())and np.all(np.isfinite(verts))and loops.max()<len(verts)and loops.min()>=0
    me.clear_geometry()
    me.vertices.add(len(verts));me.vertices.foreach_set('co',verts.ravel())
    me.loops.add(len(loops));me.loops.foreach_set('vertex_index',loops)
    me.polygons.add(len(sides));me.polygons.foreach_set('loop_start',starts)
    me.polygons.foreach_set('material_index',np.concatenate(mat).astype('i4'))
    me.polygons.foreach_set('use_smooth',np.concatenate(smooth))
    me.update(calc_edges=True)
def round_profiles(me,code,label):
    eps,lim,near=formlist(code,label)
    p=Blocks(me);n=p.caps;L=p.length
    valid=(n>=5)&(n<lim)&(p.open==0)&(p.shading==p.count)&(p.count==L-n+2)&(L%np.maximum(n,1)==0)
    valid&=(p.size.max(axis=1)>.0085)
    if not np.any(valid):return 0,0
    first=np.full(len(n),len(p.faces),'i4')
    np.minimum.at(first,p.faces,np.arange(len(p.faces)))
    high=np.zeros(len(n),'i4');low=np.full(len(n),2**30,'i4')
    np.maximum.at(high,p.faces,p.mat);np.minimum.at(low,p.faces,p.mat)
    chosen=[];oldcount=len(me.polygons)
    for k in np.where(valid&(high==low))[0]:
        a=int(n[k]);rows=int(L[k]//a)
        # Confirm the original indexing is a strip with contiguous rings, not an unrelated mesh.
        f=first[k]
        if p.sides[f]!=4 or rows<2:continue
        loci=p.lp[p.ls[f]:p.ls[f]+4]-p.start[k]
        if tuple(loci)==(0,1,a+1,a):flip=False
        elif tuple(loci)==(a,a+1,1,0):flip=True
        else:continue
        if p.faces[f+rows*a-a+1]!=k:continue
        raw=p.points(k).reshape(rows,a,3)
        ctr=raw.mean(1);rel=raw-ctr[:,None]
        power=np.linalg.norm(rel,axis=-1)
        radius=float(np.max(power));mean_r=power.mean(axis=1);R=float(max(mean_r))
        if R<.0014 or radius>1.69 or R<eps*3.6:continue
        # True circular and elliptical sections use trigonometric interpolation; shaped leaves
        # and fluted rings retain their lobe count with a softly rounded cardinal interpolant.
        ix=int(np.argmax(mean_r));ang=tau*np.arange(a)/a
        B=np.column_stack((np.sin(ang),np.cos(ang))).astype('f')
        mask=np.linalg.norm(rel[ix]-(2/a)*B@(B.T@rel[ix]),axis=-1)
        regular=np.max(mask)<.042*R
        if not regular and a<6:continue
        tips=max(mean_r[0],mean_r[-1])/R
        gradual=tips<.27 and rows>=5
        spot=regular and gradual and rows<=11
        if not regular and not near and not gradual:continue
        if rows>139:continue
        target=min(lim,max(a,ceil(pi/acos(1.-min(eps/R,.99)))))
        if near and R>.0057:target=max(target,min(16,2*a))
        if gradual and not regular:target=max(target,min(lim,2*a))
        target=min(lim,(target+1)//2*2)
        if target<=a and not (spot and R>.018 and rows<8):continue
        # Do not change sharp polygonal bases whose symmetry is part of the design.
        if rows==2 and (not regular or a==8 and R>.158):continue
        if not regular:target=min(target,2*a)
        if rows>=28 and R<.041:target=min(target,a+5)
        if code in ['G03','B04','B05','E03']and R<.023 and rows>5:target=min(target,a+4)
        w=circle(a,target)if regular else cardinal(a,target,True,.137)
        shell_v=ctr[:,None,:]+w@rel
        extra=1
        if (gradual and (R>.0091 or (near and R>.0057)) and rows<=13)or (not regular and gradual and rows<=19):extra=2
        if rows>2 and extra>1:
            # Preserve the two endpoints so the old mounting, seating and nozzle locations stay fixed.
            shell_v=(cardinal(rows,extra*(rows-1)+1,False,.036)@shell_v.reshape(rows,-1)).reshape(-1,target,3)
        # Numerical guard against a folded resample, a pinched end or height drift.
        if np.max(np.abs(shell_v))>1.e5:raise ValueError(me.name)
        if np.any(np.linalg.norm(shell_v-np.roll(shell_v,1,1),axis=-1)<2.e-7):continue
        if np.any(np.linalg.norm(np.diff(shell_v,axis=0),axis=-1)<2.e-7):continue
        maxmove=np.maximum(.0033,np.ptp(raw,axis=(0,1))*.16)
        if np.any(shell_v.min((0,1))<p.lo[k]-maxmove)or np.any(shell_v.max((0,1))>p.hi[k]+maxmove):continue
        chosen.append((k,shell_v,flip))
    if chosen:save(me,p,chosen)
    return len(chosen),len(me.polygons)-oldcount

def ease_boxes(ob,code):
    me=ob.data;replacing=('六联雕花石座'in ob.name or '砌池 · 青石池底'in ob.name)
    if replacing:
        for md in list(ob.modifiers):
            if md.type=='BEVEL':ob.modifiers.remove(md)
    if any(mod.type in ('BEVEL','SUBSURF','NODES')for mod in ob.modifiers):return 0
    p=Blocks(me);cl=p.length
    if not len(p.edge):return 0
    rect=(cl==8)&(p.count==6)&(p.open==0)&(p.shading==0)
    # Hard profile edges for raised panels may not be rectangular boxes. Protect sweeps and curves.
    pr=(p.shading==0)&(p.caps>4)&(p.length==p.caps*2)&(p.open==0)&(p.count==p.caps+2)
    include=rect|pr
    if not np.any(include):return 0
    a,b=p.edge.T;d=np.linalg.norm(p.v[a]-p.v[b],axis=1)
    mind=np.full(len(include),1.e6,'f');np.minimum.at(mind,p.id[a],d)
    include&=(mind>.0013)
    width=.00286 if code in ('A02','A03','A04','A09','A10','B04','B11')else .00142 if code in ('A05','A06','A07','A08')else .00384
    if replacing:width=.00467 if '六联'in ob.name else .0034
    val=np.where(include,np.minimum(width,np.where(rect,.152,.062)*mind),0.)
    if not np.any(val>0):return 0
    weights=np.minimum(1.,val[p.id[a]]/width).astype('f')
    attr=me.attributes.get('bevel_weight_edge')
    if not attr:attr=me.attributes.new(name='bevel_weight_edge',type='FLOAT',domain='EDGE')
    attr.data.foreach_set('value',weights)
    md=ob.modifiers.new('迎光小倒角 · 按分件限宽','BEVEL')
    md.width=width;md.segments=3 if code in ('A05','A06','A07','A08','F01','F02')else 2
    md.limit_method='WEIGHT';md.affect='EDGES';md.harden_normals=True;md.use_clamp_overlap=True;md.loop_slide=False
    md.face_strength_mode='FSTR_AFFECTED'
    if '六联雕花石座'in ob.name:
        # There are coincident internal edge pairs where individual stones meet.
        # Treat only the slab edges. The fine change of plane at each seam remains visible.
        attr.data.foreach_set('value',np.where(rect[p.id[a]],weights,0.).astype('f'))
    return int(np.sum(weights>0))
def badge(ob):
    # Leave the nozzle bore unobstructed. The weights protect eyelids, incised trim, horns
    # and the water passage from the rounding of the surface nets.
    m=ob.data
    if len(m.uv_layers)or m.shape_keys or ob.modifiers:return
    p=Blocks(m);normal=field(m.polygons,'normal',3,'f')
    edge=field(m.loops,'edge_index')
    ids=np.repeat(np.arange(len(p.sides),dtype='i4'),p.sides)
    lo=np.full(len(p.edge),len(p.sides),'i4');hi=np.zeros(len(p.edge),'i4')
    np.minimum.at(lo,edge,ids);np.maximum.at(hi,edge,ids)
    assert np.all(lo<len(p.sides))
    dots=(normal[lo]*normal[hi]).sum(1)
    hardness=np.clip((.578-dots)*2.83,0.,1.)*.883
    sharp=np.where((p.edgeuse!=2)|(p.sides[lo]>4)|(p.sides[hi]>4),.943,hardness)
    # The field of the main casting is already sculpted. Keep the fine chased marks.
    tiny=p.size.max(axis=1)<.0061
    sharp=np.where(tiny[p.id[p.edge[:,0]]],np.maximum(sharp,.481),sharp)
    attr=m.attributes.get('crease_edge') or m.attributes.new(name='crease_edge',type='FLOAT',domain='EDGE')
    attr.data.foreach_set('value',sharp.astype('f'))
    sub=ob.modifiers.new('铜铸体 · 护口缘曲面','SUBSURF');sub.levels=1;sub.render_levels=1
    sub.use_limit_surface=True;sub.quality=3
    return int(np.sum(sharp>.2))
def apply(s,new,root):
    # Unique geometry is edited exactly once. All linked copies retain a local modifier stack.
    changed=set();curves=extra=boxes=0;heads=protected=0;buckets=collections.Counter()
    for ob in list(s.objects):
        if ob.type!='MESH'or ob.hide_render or not ob.users_collection:continue
        group=ob.users_collection[0].name;code=group[:3];me=ob.data
        if group.startswith('Z')and '紫红铜兽首'in ob.name:
            c=badge(ob);assert c is not None
            heads+=1;protected+=c;continue
        if not (group.startswith(('A','B','E01','E02','E03','E04','F','G01','G02','G03'))or '收腰石座'in ob.name or '衣缘细刻'in ob.name):continue
        if not len(me.polygons)or me.uv_layers or me.shape_keys or ob.vertex_groups or me.has_custom_normals:continue
        if any(x.name not in ('sharp_face','material_index','position','bevel_weight_edge')and not x.name.startswith('.')for x in me.attributes):continue
        if any(md.type in ('NODES','SUBSURF')for md in ob.modifiers):continue
        if me.name not in changed:
            changed.add(me.name)
            initial=len(me.polygons)
            count,faces=round_profiles(me,code,ob.name)
            curves+=count;extra+=faces
            if count:
                me['转折与圆雕细化']=count
                me['原始面数']=initial
                buckets[code]+=faces
        boxes+=ease_boxes(ob,code)
    assert heads==12
    print('RETOUCHED',len(changed),curves,extra,boxes,heads,protected,flush=True)
    return dict(examined_data=len(changed),rounded_components=curves,new_profile_polygons=extra,bevel_candidates=boxes,
                portraits=heads,protected_edges=protected,by_group=dict(sorted(buckets.items())))
