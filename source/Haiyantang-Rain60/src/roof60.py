"""Relief-cut scallops, lotus roundels and rolled ceramic pantiles for the five roofs.
The earlier roof footprint, ridge curve and drip points are kept. The facing is an
interpretation in fired glaze, based on the existing eight-petal motif, not a claim
that a specific surviving tile has been matched. Units: metres.
"""
import bpy,math,numpy as np,random
from mathutils import Vector as V
from math import sin,cos,tau,pi,atan2,sqrt,exp
from rainlib import ma,mesh,Shape,basic,Graph
from domains import Blocks
from capillary import clear_liquid
from finish60 import lamp
rng=random.Random(841724)
def glazed():
    m=basic('R60 · 孔雀青 / 胎釉与雨膜',(.023,.087,.09),.214,0.,0.,0.,1.518)
    g=Graph(m.node_tree,-2671,1477);p=next(n for n in g.t.nodes if n.type=='BSDF_PRINCIPLED')
    pos=g.pos();add=g.plus;mul=g.times;r=g.invlerp
    nz=g.node('SeparateXYZ');geo=g.node('NewGeometry');g.set(nz.inputs[0],geo.outputs['Normal'])
    z=nz.outputs['Z']
    ob=g.node('ObjectInfo','各窑色差')
    base=g.noise(g.vec('MULTIPLY',pos,(.875,1.293,.637)),9.567,4.641,.196)
    flow=g.noise(g.vec('MULTIPLY',pos,(1.27,1.016,.371)),115.13,3.12,.09)
    pin=g.noise(pos,591.39,3.76,.11)
    pooled=g.noise(pos,34.568,4.73,.156)
    mix=g.mix((.00623,.0276,.034,1.),(.0251,.105,.112,1.),r(add(mul(base,.718),mul(ob.outputs['Random'],.217)),.223,.709))
    shade=g.mix(mix,(.048,.116,.097,1.),mul(.274,r(flow,.37,.685)),'MIX','饱色釉池')
    wet=r(add(add(mul(z,.27),mul(pooled,.77)),mul(flow,.347)),.334,.794)
    scuff=r(add(mul(pin,.724),mul(flow,.543)),.839,.94)
    g.set(p.inputs['Base Color'],g.mix(shade,(.097,.101,.053,1),mul(scuff,.274)))
    g.set(p.inputs['Roughness'],add(add(.158,mul(scuff,.13)),mul(.143,pooled)))
    g.set(p.inputs['Coat Weight'],add(.511,mul(.46,wet)))
    g.set(p.inputs['Coat IOR'],1.36)
    g.set(p.inputs['Coat Roughness'],add(add(.071,mul(scuff,.087)),mul(.08,flow)))
    g.bump(p.inputs['Normal'],base,.000683,.514,'低频胎骨')
    g.bump(p.inputs['Normal'],flow,.000224,.44,'微流釉')
    g.set(p.inputs['Coat Normal'],g.get(p.inputs['Normal']))
    g.bump(p.inputs['Normal'],pin,.000084,.332,'釉泡和微孔')
    g.bump(p.inputs['Coat Normal'],pin,.000045,.267,'雨洗表层')
    # Thicker glaze collects in the relief hollows. The mineral textures were previously
    # packed into the source scene. Their height is deliberately below the fired relief.
    def packed(token,v):
        im=next(im for im in bpy.data.images if im.name.startswith(token))
        node=g.node('TexImage',token);node.image=im;node.projection='BOX';node.projection_blend=.4
        g.set(node.inputs[0],v);return node.outputs[0]
    cr=g.vec('MULTIPLY',pos,(1.47,1.271,1.201))
    g.i=0;g.y=-2360.
    pit=packed('lichen_rock_disp',cr)
    stain=g.node('RGBToBW')
    g.set(stain.inputs[0],packed('lichen_rock_diff',cr))
    gray=stain.outputs[0]
    tarnish=r(add(mul(flow,.64),mul(r(gray,.169,.038),.65)),.641,1.21)
    unwashed=g.mix(shade,(.031,.063,.039,1.),mul(tarnish,.596))
    density=r(add(mul(flow,.653),mul(pin,.584)),.294,.883)
    paint=g.mix(unwashed,(.251,.344,.408,1.),add(.295,mul(density,.416)),'MULTIPLY')
    g.set(p.inputs['Base Color'],g.mix(paint,(.151,.117,.054,1.),mul(scuff,.213)))
    g.set(p.inputs['Roughness'],add(.267,add(mul(scuff,.106),mul(pooled,.207))))
    g.set(p.inputs['Specular IOR Level'],.373)
    g.set(p.inputs['Coat Roughness'],add(add(.132,mul(tarnish,.098)),mul(pin,.116)))
    g.set(p.inputs['Coat Weight'],add(.322,mul(.42,wet)))
    g.bump(p.inputs['Normal'],pit,.00149,.596,'烧结起伏')
    g.bump(p.inputs['Coat Normal'],pit,.00119,.441,'釉层微孔')
    g.bump(p.inputs['Coat Normal'],pin,.00033,.453,'釉色开片')
    # Minute discontinuities from firing, mineral spotting by the lower lip, and very
    # shallow directional runnels. Large and small detail use different spatial frequencies.
    g.i=0;g.y=-4060.
    warm=g.noise(g.vec('MULTIPLY',pos,(1.14,1.53,.637)),39.5,6,.364)
    chip=g.noise(g.vec('MULTIPLY',pos,(1.27,1.61,.742)),259.,4.1,.517)
    tooth=packed('worn_mossy_plasterwall_disp',g.vec('MULTIPLY',pos,(2.76,2.7,2.31)))
    fleck=r(add(mul(chip,.928),mul(flow,.421)),.866,.998)
    clear=g.mix(g.get(p.inputs['Base Color']),(.031,.134,.103,1.),mul(.293,r(warm,.365,.655)))
    stain=r(add(mul(.887,pin),mul(.671,chip)),.973,1.157)
    clear=g.mix(clear,(.176,.09,.028,1),mul(.221,stain))
    g.set(p.inputs['Base Color'],g.mix(clear,(.22,.31,.22,1),mul(fleck,.462),'MULTIPLY'))
    g.set(p.inputs['Coat Weight'],add(.48,mul(.37,wet)))
    g.set(p.inputs['Coat Roughness'],add(.079,add(mul(.274,fleck),mul(.13,warm))))
    g.bump(p.inputs['Normal'],tooth,.002276,.541,'烧制黏土与玻璃化釉面')
    g.bump(p.inputs['Coat Normal'],tooth,.00119,.433,'流釉微小起伏')
    g.bump(p.inputs['Coat Normal'],chip,.000521,.382,'釉内小孔')
    g.bump(p.inputs['Coat Normal'],stain,.000252,.339,'熔斑')
    return m
def localmesh(name,rings,material,front=True):
    """A single smooth shell from backed relief to skirt, without stacked caps or tubes.
    Rows start just outside the centre, turn round the lip, then return to the back."""
    a=np.asarray(rings,dtype=np.float32);nr,nc,_=a.shape
    front_center=a[0].mean(axis=0);end_center=a[-1].mean(axis=0)
    v=np.vstack([a.reshape(-1,3),front_center,end_center])
    top=nr*nc;last=top-nc
    # The circular path is counterclockwise in XZ, so the front normal points toward -Y.
    j=np.arange(nc);q=(j+1)%nc;f=[]
    for t in range(nr-1):
        k=t*nc;f.extend(np.stack((j+k,j+k+nc,q+k+nc,q+k),-1).tolist())
    f.extend(np.stack((j*0+top,j,q),-1).tolist())
    f.extend(np.stack((j*0+top+1,q+last,j+last),-1).tolist())
    if not front:f=[x[::-1]for x in f]
    me=bpy.data.meshes.new(name);me.from_pydata(v.tolist(),[],f);me.materials.append(material)
    me.polygons.foreach_set('use_smooth',np.ones(len(me.polygons),np.bool_));me.update()
    return me
def bell(v,w):
    return np.exp(-np.square(v/w))
def ease(t):
    f=np.clip(t,0.,1.);return f*f*(3.-2.*f)
def lotus(r,theta):
    """Positive projection from the face of the eave. Eight cupped petals,
    an inner group of seeds, a pearl band and two reticulated bead mouldings."""
    R=r*1.e3;az=theta-.252
    def leaves(offset,rin,rout,w,k,skew,high):
        phi=(az+offset+pi/8.)%(tau/8.)-pi/8.
        x=R*np.cos(phi);u=(x-rin)/(rout-rin)
        s=np.clip(u,.00001,.99999);grow=np.sin(pi*s)**.685
        H=R*np.sin(phi)-skew*grow*np.sin(pi*s*1.53)
        W=w*grow*(.871+.282*s)
        side=H/np.maximum(W,1.e-5)
        upper=ease((1.-np.abs(side))/.245)
        lobe=np.sqrt(np.clip(1.-side*side,0,1))*upper
        vein=bell(side,.123)*(1.-ease((s-.782)/.183))
        flange=bell(side-.686,.198)+bell(side+.686,.199)
        return high*grow**k*upper*(.682*lobe+.481*flange+.185*vein)*ease(u*12)*ease((1.-u)*12)
    d=97.14-.671*(R/60)**2+.46*np.cos(4.*az)*bell(R-35.,14.8)
    d+=leaves(pi/8,18.,56.3,8.92,1.19,-.367,4.75)
    d+=leaves(0,9.43,59.5,11.57,.899,1.56,8.21)
    d+=7.75*bell(R,11.25)+2.432*bell(R-11.84,1.757)-.896*bell(R-14.126,1.06)
    # Small bosses grow out of the field. There are no detached beads or cuts through the rings.
    d+=1.963*bell(R-7.45,1.43)*(.5+.5*np.cos(8*az-.12))**1.788+1.195*bell(R,3.121)
    d+=4.029*bell(R-61.88,1.731)+.936*bell(R-65.223,.893)-.64*bell(R-59.156,.93)
    d+=1.177*bell(R-71.535,6.77)
    bead=np.arccos(np.cos(28*(theta-.072)))/28.
    dist=np.sqrt((R-71.43)**2+np.square(71.43*bead))
    d+=3.28*np.clip(1.-(dist/4.58)**2,0.,1.)**1.29
    d+=1.265*bell(R-77.118,.976)+5.463*bell(R-80.982,2.43)
    d+=.193*np.sin(13*theta+.192*R)*np.sin(4.*theta-.068*R)*(1.-bell(R,11.17))
    return d*.001
def make_round(mat,fine=True):
    n=672 if fine else 224;theta=np.arange(n)[None,:]*tau/n
    r=np.linspace(.00038,.0835,211 if fine else 91)[:,None]
    top=lotus(r,theta)
    # Smooth pressed detail across the radial lines before joining to the roll.
    for _ in range(3 if fine else 1):
        top=.68*top+.16*(np.roll(top,-1,axis=1)+np.roll(top,1,axis=1))
        top[1:-1]=.68*top[1:-1]+.16*(top[2:]+top[:-2])
    edge=[(.08439,.09691),(.08535,.09653),(.08657,.09587),(.08769,.09491),(.08847,.09377),
        (.08887,.0927),(.08913,.0914),(.08922,.0891),(.08916,.0843),(.08898,.0796),
        (.08849,.0675),(.08811,.0471),(.08704,.0265),(.08641,.0145),(.0858,.00892),
        (.0851,.00431),(.0832,.00142),(.08102,-.0008),(.07886,-.002),(.0753,-.00245),
        (.0718,-.00242),(.058,-.0024),(.031,-.0023),(.00622,-.0022)]
    r=np.vstack([r,np.array(edge)[:,:1]])
    depth=np.vstack([top,np.broadcast_to(np.array(edge)[:,1:2],(len(edge),n))])
    form=r*(1.+.00188*np.cos(3*theta+.7)+.00127*np.sin(8*theta+.754)+.00054*np.cos(19*theta+.151))
    # Round, slightly bevelled return, pressed to the leading end of the half-cylinder.
    y=-depth+.000097*np.cos(12*theta+37*r)*(1.-bell(r,.013))+.00011*np.sin(7*theta)*np.sin(43*r)
    ridge=(.00024*np.cos(8*theta+17*depth)+.000131*np.sin(27*theta+141*depth)+.000071*np.cos(49*theta-273*depth))
    form+=ridge*ease((r-.0673)/.018)
    y+=.000081*np.sin(19*theta+134.*r)*np.sin(11*theta-188.*r)*ease((r-.0047)/.018)
    return localmesh('莲花勾头 · 八出双轮 / '+str(n),np.stack([form*np.cos(theta),y,form*np.sin(theta)],-1),mat)

def make_point(mat,fine=True):
    # One half of the projecting, heart-shaped drip. Lateral highlights continue around
    # its return. The small radius at the bottom is where the original wet line was measured.
    handles=[[(0,-.1516),(.004,-.1516),(.0059,-.1466),(.0097,-.1421)],
         [(.0097,-.1421),(.0261,-.1229),(.0547,-.1008),(.0752,-.0799)],
         [(.0752,-.0799),(.0944,-.0607),(.1042,-.0404),(.1133,-.0165)],
         [(.1133,-.0165),(.116,-.008),(.121,.0046),(.116,.0095)],
         [(.116,.0095),(.113,.0135),(.0811,.0191),(.063,.02)],
         [(.063,.02),(.044,.0209),(.023,.015),(0,.015)]]
    steps=[7,38,27,13,17,18] if fine else [5,18,14,9,11,11];outline=[]
    for points,n in zip(handles,steps):
        a,b,c,d=np.array(points)
        for t in np.arange(n)/n:
            u=1.-t;outline.append(u*u*u*a+3*u*u*t*b+3*u*t*t*c+t*t*t*d)
    outline.append(np.asarray(handles[-1][-1]))
    ring=np.asarray(outline+[(v*np.array([-1.,1.]))for v in outline[-2:0:-1]])
    mid=np.array([0.,-.043]);outer=ring-mid
    levels=107 if fine else 60
    u=np.linspace(.002,.931,levels)[:,None]
    def coordinates(u):
        x=u*outer[None,:,0]
        z=mid[1]+u*outer[None,:,1]
        return x,z
    x,z=coordinates(u)
    # A modeled teardrop bud with a shallow centre and a narrow, curving twin-line border.
    depth=np.zeros_like(x)+.08647+.00108*u+.004461*bell(u-.841,.049)-.000897*bell(u-.773,.027)
    depth=depth+.00197*bell(u-.687,.027)+.001049*bell(u-.933,.023)
    for w,k,y,h in [(.028,.102,-.100,.00692),(.049,.084,-.075,.00414)]:
        t=np.clip((z-y)/k,1.e-6,1.-1.e-6)
        sw=np.sin(pi*t)**.741
        cen=sw*w*(.681+.58*t)
        centre=np.abs(x)-cen
        r=(.00007+.01251*sw)
        depth+=h*sw*bell(centre,r)+.00095*sw*bell(centre-.0012,.0036)
    depth+=.00357*bell(x,.0033)*ease((z+.114)/.026)*ease((.011-z)/.02)
    depth+=.0041*bell(np.hypot(x+.00071,z+.094),.00841)+.0013*bell(np.hypot(x+.0004,z+.111),.00291)
    depth+=.000177*np.cos(79*x+3.34)*np.cos(52.1*z)
    edges=[(.946,.0889),(.968,.08806),(.982,.08668),(.991,.08471),(.995,.08112),(.9987,.07573),
           (1.,.06513),(1.,.0522),(.997,.0311),(.996,.0121),(.994,.0028),(.989,-.0041),
           (.978,-.0076),(.961,-.00944),(.914,-.01081),(.748,-.01103),(.322,-.0115),(.079,-.0117)]
    u=np.vstack([u,np.array(edges)[:,:1]]);x,z=coordinates(u)
    d=np.vstack([depth,np.broadcast_to(np.array(edges)[:,1:2],(len(edges),len(ring)))])
    return localmesh('滴水 · 重瓣卷梢 / '+str(len(ring)),np.stack([x,-d,z],-1),mat)
def linked(me,c,name,origin,rotation=0):
    ob=bpy.data.objects.new(name,me);c.objects.link(ob);ob.location=origin;ob.rotation_euler[2]=rotation
    return ob
def roofshape(kind):
    width,depth,h=[(13.612,12.338,2.373),(7.467,8.706,1.968),(10.537,11.016,2.621)][kind]
    return width*.5,depth*.5,h
def strip_old(ob):
    group=Blocks(ob.data);code=np.asarray(group.codes)
    disc=(code=='03a')&(group.length==20)&(group.caps==10)&(group.size.max(axis=1)<.191)
    drop=(code=='03a')&(group.length==14)&(group.caps==7)&(group.size.max(axis=1)<.291)
    rolls=np.isin(code,['03d','03e'])&(group.open>0)&(group.length%6==0)
    bosses=(code=='03b')&(group.length==24)&(group.caps==6)&(group.size.max(axis=1)<.073)
    mask=disc|drop|rolls|bosses
    qty=[int(cond.sum())for cond in [disc,drop,rolls,bosses]]
    assert qty[0]==qty[2] and qty[0]-qty[1]in(2,4),qty
    group.erase(mask)
    return qty
def shape(a,b,h,hip,sg,end):
    cut=min(b*.81,a-.758)if hip else 0.
    full=b if end else a;run=cut if end else b
    n=max(4,round(2*full/.241));S=2.*full/n
    yaw=(sg*pi*.5 if end else (0 if sg<0 else pi))
    tangent=np.array([0.,1.,0.])if end else np.array([1.,0.,0.])
    outside=np.array([sg,0.,0.])if end else np.array([0.,sg,0.])
    def height(X,t):
        u=sg*(a-cut*t)if end else X
        return h*(t*.495+.505*t**1.83)+(.253 if hip else .049)*(np.abs(u)/a)**6*(1.-t)**2
    def pos(X,t):
        u,v=(sg*(a-cut*t),X)if end else(X,sg*b*(1.-t))
        return np.array((u,v,height(X,t)))
    def cap(X):
        return max(.001,1.-abs(X)/b)if end else (max(.001,min(1.,(a-abs(X))/cut))if hip else 1.)
    return full,run,n,S,yaw,tangent,outside,height,pos,cap
def assembly(kind,sg,end,rolls,beds):
    a,b,h=roofshape(kind);hip=kind==2
    full,run,n,S,yaw,tangent,outside,H,pos,cap=shape(a,b,h,hip,sg,end)
    rev=(sg>0 and not end) or (sg<0 and end)
    roof=Shape();discs=[];points=[];total=0
    for i in range(n):
        x=-full+(i+.5)*S;upper=cap(x)
        if upper<.016:continue
        hero=hip and not end and sg<0 and i>=31
        count=max(1,round(upper*run/.394));total+=count
        # Each change in the spacing between rows is a real rolled headlap. It is rounded on both sides.
        t0=[];lip=[]
        for j in range(count):
            t=j/count*upper
            if j:
                for off,k in [(-.047,.0006),(-.014,.001),(-.005,.0064),(.002,.0123),(.008,.0133),(.022,.01308)] if hero else [(-.017,.0011),(-.004,.00413),(.004,.01314),(.031,.013)]:
                    t0.append((j+off)/count*upper);lip.append(k)
            else:
                t0+=[-.0234/run,-.0167/run,0.];lip+=[.0088,.01137,.01151]
        t0.append(upper);lip.append(.00181)
        t=np.array(t0)[:,None];l=np.array(lip)[:,None]
        alpha=np.linspace(-pi/2.,pi/2.,49 if hero else 17)[None,:]
        hor=(.323*S+.041*l)*np.sin(alpha);up=(.091+l)*np.cos(alpha)-.01068
        # Hand finishing is subtle enough to keep long reflections intact.
        up+=.00029*np.cos(6*alpha+.37*i+4*t)+.000311*np.sin(t*run*18+3.1*i)*np.cos(alpha)
        hor=hor+.000423*np.sin(t*run*5.+2.7*i)
        p=pos(x,0.)+tangent*hor[...,None]-outside*(t*run)[...,None]
        p[:,:,2]=H(x,np.clip(t,0,1))+up
        # The return closes inside the substrate. No extra cylinders are left beneath the new eave.
        end1=p[:,[-1,0],:].copy();end1[:,:,2]-=.0163
        data=np.concatenate([p,end1],1)
        # CCW vertices on each arch progress left to right. The top faces outward.
        roof.add(data.tolist(),rolls[(i*19+(sg+1)//2+i//9)%len(rolls)],True,True,rev)
        discs.append((pos(x,0.)+np.array([0.,0.,.012]),yaw,i))
        if i==n-1:continue
        gap=x+S*.5
        points.append((pos(gap,0.),yaw,i))
        # Glazed pan between two consecutive tubes. It wraps under the cover instead of
        # leaving the old flat substrate exposed between all courses.
        maximum=min(cap(gap),cap(x),cap(x+S))
        if maximum<.016:continue
        ratio=maximum/upper
        ts=np.minimum(maximum,np.maximum(t,0.)*ratio)
        yt=ts*run+np.minimum(0.,t*run)
        aa=np.linspace(-1.,1.,21 if hero else 7)[None,:]
        xx=aa*S*.418;u0=gap+xx
        elev=H(u0,ts)+.0053+.0247*aa*aa+l*.39
        ps=pos(gap,0.)+tangent*xx[...,None]-outside*yt[...,None];ps[:,:,2]=elev
        under=ps[:,[-1,0],:].copy();under[:,:,2]-=.0423
        roof.add(np.concatenate([ps,under],1).tolist(),beds,True,True,rev)
    return roof,discs,points,total

def surface_bvh(me):
    from mathutils.bvhtree import BVHTree
    return BVHTree.FromPolygons([v.co for v in me.vertices],[tuple(f.vertices)for f in me.polygons],all_triangles=False)
def glaze_drops(collection,medallions,points):
    water=clear_liquid('雨后 · 琉璃上的小珠',.018)
    lookup={};Q=Shape();count=0
    for oid,o in enumerate([*medallions,*points]):
        if o.data.name not in lookup:lookup[o.data.name]=surface_bvh(o.data)
        bvh=lookup[o.data.name];disk=oid<len(medallions)
        for i in range(39 if disk else 33):
            if disk:
                a=rng.uniform(0.,tau);r=rng.uniform(.0211,.0856)
                x,z=r*cos(a),r*sin(a)
            else:
                z=rng.uniform(-.135,.008);x=rng.uniform(-1,1)*(.146+z)*.742
            c,n,ix,dist=bvh.ray_cast((x,-.152,z),(0.,1.,0.),.097)
            if c is None or n.y>-.424:continue
            radius=.000278+rng.random()**2.672*.00189
            if i%19==0:radius*=1.28
            if radius>.00102:k,t=24,13
            else:k,t=12,7
            Q.sphere(o.matrix_world@(c-.003*radius*n),(radius,radius*rng.uniform(.87,1.32),radius*.713),water,k,t,n)
            count+=1
    o=Q.flush(collection,'覆瓦 · 附着水珠与弧形高光');o.visible_shadow=False
    return count
def apply(s,new,root=None):
    # Retain the archived close-up objects in their old collection, disabled in both viewport and Cycles.
    for ob in list(s.objects):
        if ob.name.startswith(('南翼檐口 · 十枚莲纹瓦当','檐底 · 附水细珠','琉璃 · 零星积水痕')):ob.hide_viewport=True;ob.hide_render=True
    mat=glazed();discs=[make_round(mat,False),make_round(mat,True)]
    points=[make_point(mat,False),make_point(mat,True)]
    rollmat=[mat,mat,mat,mat,mat]
    near=[];nearpoint=[]
    stock={};previous={};qty=[0,0,0];collections={}
    for ob in list(s.objects):
        if ob.type!='MESH' or not any(c.name.startswith('A10')for c in ob.users_collection):continue
        kind=2 if '翼楼'in ob.name else 1 if '次间'in ob.name else 0
        label=ob.name.split(' · ')[0]
        co=new('R60 · '+label+' / 筒瓦、瓦当与滴水')
        collections[label]=co
        if kind not in previous:previous[kind]=strip_old(ob)
        heads=pendants=0
        for end in ([False,True]if kind==2 else[False]):
            for sg in (-1,1):
                key=(kind,end,sg)
                no=('北' if sg<0 else'南')if end else ('西' if sg<0 else '东')
                name=label+' · '+no+'坡'
                if key not in stock:
                    tiles,rr,tt,joints=assembly(kind,sg,end,rollmat,mat)
                    roll=tiles.flush(co,name+' · 叠筒与底瓦',ob.location)
                    stock[key]=(roll.data,rr,tt,joints)
                else:
                    data,rr,tt,joints=stock[key];roll=linked(data,co,name+' · 叠筒与底瓦',ob.location)
                qty[0]+=joints
                for series,catalog,code,nearby in [(rr,discs,'莲勾头',near),(tt,points,'滴水',nearpoint)]:
                    for pos,yaw,i in series:
                        hero=label=='南翼楼' and sg<0 and not end and i>=31
                        w=linked(catalog[int(hero)],co,name+' · '+code+' '+str(i+1).zfill(2),V(pos)+ob.location,yaw)
                        if hero:nearby.append(w)
                        if code=='滴水':pendants+=1
                        else:heads+=1
        print('ROOF',label,heads,pendants,previous[kind],flush=True)
        assert [heads,pendants]==previous[kind][:2]
        qty[1]+=heads;qty[2]+=pendants
        ob['瓦件']='旧瓦面已重建。保留原结构屋底、山墙、脊饰与鸱尾。'
    assert len(collections)==5 and len(near)==13 and len(nearpoint)==12,(list(collections),len(near),len(nearpoint))
    s.frame_set(1);bpy.context.view_layer.update()
    drops=glaze_drops(collections['南翼楼'],near,nearpoint)
    # Compensate for a very small, hard source at grazing angles. Preserve the soft sky reflection.
    wet=bpy.data.collections.new('檐滴 · 云隙反光接收面')
    for ob in list(s.objects):
        if ob.name.startswith(('莲瓦 ','雨水沿瓦口聚拢','覆瓦 · 附着水珠')):wet.objects.link(ob)
    for ob in list(s.objects):
        if ob.name=='檐头 · 侧逆光':ob.data.energy*=1.315
        if ob.name.startswith('檐尖 · ')and ob.type=='LIGHT':
            ob.light_linking.receiver_collection=wet
            ob.visible_transmission=True
            if ob.name in ('檐尖 · 高窗','檐尖 · 天隙'):ob.data.energy*=1.213
    # A soft bounce from the rain-washed sill, aimed obliquely at the edge.
    patch=lamp(collections['南翼楼'],'檐下反光 · 近景瓦当',(23.724,.488,11.42),(23.52,1.17,11.245),(.765,.899,.966),2.31,.449,.294,True,91)
    bounce=lamp(collections['南翼楼'],'檐下反光 · 清水下缘',(23.395,1.014,10.866),(23.54,1.181,11.123),(.695,.81,.936),.114,.389,.09,True,72)
    return dict(roof_units=len(collections),crowns=qty[1],pendants=qty[2],pantile_courses=qty[0],dew=drops,
            angular_detail=[224,672],hero_faces=len(discs[1].polygons),hero_drop_faces=len(points[1].polygons),
            relief='Continuous rounded relief. No overlaid caps. Reuses existing roof span, rise, material palette and drainage centres.')
