"""Wind-combed facial down and corneal detail for the two native peafowl.
Call enhance(scene) once before bird_motion.animate(scene). No drivers or maps.
"""
import bpy,numpy as np
from math import pi,cos,sin,sqrt,radians
from random import Random

def _principled(mat):
    return next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')

def _grade(mat,iris=False):
    # Pigment follows the undeformed face, never world space. The iris field
    # uses a continuous unit vector instead of an angular coordinate seam.
    g=mat.node_tree;p=_principled(mat)
    def node(t,x,y):
        a=g.nodes.new('ShaderNode'+t);a.location=(p.location.x+x,p.location.y+y);return a
    def link(a,b):g.links.new(a,b)
    a=node('Attribute',-980,-440)
    a.attribute_name='IrisRay' if iris else 'DownRest'
    tex=node('TexNoise',-738,-430)
    tex.inputs['Scale'].default_value=14.7 if iris else 1731.
    tex.inputs['Detail'].default_value=2.45
    tex.inputs['Roughness'].default_value=.58
    link(a.outputs['Vector'],tex.inputs['Vector'])
    v=tex.outputs['Fac']
    def ramp(y,light,dark):
        r=node('ValToRGB',-479,y)
        for q,k,c in zip(r.color_ramp.elements,(.246,.746),(dark,light)):
            q.position=k;q.color=(*c,1.)
        link(v,r.inputs[0])
        return r.outputs[0]
    if iris:
        col=ramp(-289,(.292,.107,.026),(.042,.013,.0057))
        p.inputs['Coat Weight'].default_value=.39
        p.inputs['Coat Roughness'].default_value=.158
        rough=(.31,.202);scale=.000021;amt=.135
    else:
        base=tuple(p.inputs['Base Color'].default_value[:3])
        if '黑色素' in mat.name:base=(.0151,.0173,.0197)
        col=ramp(-289,tuple(v*1.19 for v in base),tuple(v*.705 for v in base))
        rough=(.722,.546) if '眼周' in mat.name else (.646,.445)
        scale=.000059;amt=.225
    link(col,p.inputs['Base Color'])
    link(ramp(-605,(rough[0],)*3,(rough[1],)*3),p.inputs['Roughness'])
    bump=node('Bump',-205,-697)
    bump.inputs['Distance'].default_value=scale;bump.inputs['Strength'].default_value=amt
    link(v,bump.inputs['Height']);link(bump.outputs[0],p.inputs['Normal'])
    p.inputs['Metallic'].default_value=0.
    p.inputs['Specular IOR Level'].default_value=.373 if iris else .28

def _down_material():
    ma=bpy.data.materials.new('孔雀　颊绒与喉羽')
    ma.use_nodes=True;ma.diffuse_color=(.054,.092,.134,1.)
    g=ma.node_tree;p=_principled(ma)
    a=g.nodes.new('ShaderNodeVertexColor');a.layer_name='Velvet';a.location=(p.location.x-278,p.location.y)
    g.links.new(a.outputs['Color'],p.inputs['Base Color'])
    p.inputs['Roughness'].default_value=.611
    p.inputs['Specular IOR Level'].default_value=.263
    p.inputs['Sheen Weight'].default_value=.084
    return ma

def _face(o,h,down):
    me=o.data
    assert not o.vertex_groups and not me.shape_keys
    mats=list(me.materials)
    rest=np.array((.009,-.319,.748) if h else (-.016,-.241,.796))
    a=radians(-14 if h else 9)
    R=np.array(((cos(a),-sin(a),0.),(sin(a),cos(a),0.),(0,0,1)))
    nv=len(me.vertices);source=np.empty((nv,3),'f')
    me.vertices.foreach_get('co',source.ravel())
    points=(source-rest)@R
    rng=Random(37377+int(h))
    uniform=rng.uniform
    fx=[];added=[];color=[]
    # Coordinates below are relative to the skull. Use the actual incident
    # surface for the follicles so no tufts float at a steep grazing angle.
    def vane(tip,base,w,shade,side,bend=.00032,curve=0.,n=3,ruff=False):
        x,y,z=base;u,v,t=tip
        dy=v-y;dz=t-z;length=sqrt(dy*dy+dz*dz)+1.e-12
        wy=-dz/length;wz=dy/length
        bright=uniform(.838,1.17)
        rgb=tuple(int(shade[i:i+2],16)/255.*bright for i in (0,2,4))
        for m in range(n):
            q=m/(n-1)
            width=w*(.49+.89*q-1.346*q*q)
            push=curve*4*q*(1.-q)
            xx=x+q*(u-x)+side*bend*4*q*(1.-q)
            yy=y+dy*q+wy*push
            zz=z+dz*q+wz*push
            c=tuple(min(.997,vv*(.735+.32*q+.098*sin(q*pi))) for vv in rgb)+(1.,)
            for s in (-1,1):
                raised=width*s
                added.append((xx,yy+wy*raised,zz+wz*raised))
                color.append(c)
            if m:
                j=nv+len(added)-4
                f=(j,j+2,j+3,j+1)
                fx.append(f if side>0 else f[::-1])
    def strip(B,y,t):
        i=max(0,min(len(B)-2,int(np.searchsorted(B[:,0,1],y)-1)))
        u=min(1.,max(0.,(y-B[i,0,1])/(B[i+1,0,1]-B[i,0,1])))
        k=min(8,int(9*t));w=t*9-k
        return (B[i,k]*(1.-w)+B[i,k+1]*w)*(1.-u)+(B[i+1,k]*(1.-w)+B[i+1,k+1]*w)*u
    def safe(y,z):return ((y+.0137)/.01018)**2+((z-.0057)/.00924)**2>1.055
    # Eye masks are the three or four parametric ribbons following the
    # 79 x 64 skull rings. Keep the feathers out of the exposed cornea.
    shells=points[:79*64].reshape(79,64,3)
    idx=79*64
    ivory=('ded9ca','dbd5c5','e7e2d6','d6d4c8','ebe7d7')
    dark=('22252a','282932','292929','303037','24252e')
    throat=('182336','132037','172738','14212e','101a29') if not h else ('66523f','715c47','6d5137','574333')
    for side in (-1,1):
        patches=[]
        for rows,off,shade,interior,margin in (([(37,.00061,ivory,98,86)] if h else [])+
                 [(43,.0009,dark,698,180),(37,.00142,ivory,360,273),(49,.00146,ivory,489,280)]):
            B=points[idx:idx+rows*10].reshape(rows,10,3)
            idx+=rows*10
            assert B[:,:,0].mean()*side>0 and np.ptp(B[:,:,1])>.056, (o.name,idx)
            # Relax the line of the stripe by a few tenths of a millimetre.
            for j,row in enumerate(B):
                lo,hi=uniform(-.000235,.000235),uniform(-.000243,.000243)
                for k,pt in enumerate(row):
                    t=k/9
                    pt[2]+=(lo*(1-t)+hi*t)*min(1.,j/3,(rows-1-j)/3)
                    pt[0]-=side*(.00032 if off>.00065 else .00014)
            patches.append((B,shade,interior,margin))
        for B,palette,count,margin in patches:
            # Small overlapping locks fan rearward from the beak. Dark and
            # pale sections have separate root fields, with splayed fringes.
            a,b=B[0,0,1],B[-1,0,1]
            for kind,n in ((0,count),(-1,margin),(1,margin)):
                for j in range(n):
                    y=a+.00045+(b-a-.0011)*(j+uniform(.02,.98))/n
                    t=uniform(.027,.976) if kind==0 else (uniform(.874,1.) if kind==1 else uniform(0.,.126))
                    v=strip(B,y,t);x,y,z=v
                    d=uniform(.00083,.00273) if kind else uniform(.00108,.00364)
                    dx=strip(B,min(y+d,b),t)
                    xx,yy,zz=dx
                    flare=kind*uniform(.000145,.00096) if kind else uniform(-.00032,.00032)
                    yy=max(yy,y+.00028)
                    zz+=flare
                    if not (safe(y,z) and safe(yy,zz) and safe((y+yy)*.5,(z+zz)*.5)):continue
                    v=(x-side*.00008,y,z)
                    dest=(xx+side*uniform(.000028,.000299),yy,zz)
                    vane(dest,v,uniform(.000119,.000372),rng.choice(palette),side,
                         uniform(.000142,.000486),uniform(-.000122,.000122))
        # The eye and lashes sit between this set of ribbons and the next.
        idx+=(17*28+2)+3*(19*30+2)+2*19*8+12*3*5
        # Tiny shoulder-to-throat feathers grow out of the real cheek rings
        # and arc inward towards the thinner top of the neck.
        for i in range(1140):
            row=uniform(13.,66.)
            d=row-int(row);row=int(row)
            angle=uniform(1.975,2.937)
            k=(angle*64/(2*pi))%64.
            l=int(k);f=k-l
            def pt(m):return shells[m,l*side]*(1.-f)+shells[m,(l+1)*side]*f
            p=pt(row)*(1.-d)+pt(row+1)*d
            x,y,z=p
            if z>-.010 or not safe(y,z):continue
            # Follow the round mandible first. At the throat the strands
            # merge into a short blue-black or fawn gorget over the junction.
            target=.0255*sqrt(max(.032,1.-(y/.035)**2))
            length=uniform(.00334,.0094)+max(0.,-z-.019)*.35
            v=(x-side*.000145,y,z)
            tx=side*(abs(x)*.52+max(target,abs(x)-.005)*.48+uniform(.00023,.00164))
            dest=(tx,y+uniform(.00144,.0045)-y*.083,z-length)
            vane(dest,v,uniform(.00022,.000698),rng.choice(throat),side,
                 uniform(.00044,.001154),uniform(-.000373,.000373),4)
        # Fine broken glints on top edge of the brow, between crown and mask.
        for j in range(330):
            m=rng.randrange(13,67);k=rng.randrange(7,13)
            u=uniform(.1,.9);x,y,z=shells[m,side*k]*(1-u)+shells[m+1,side*k]*u
            if (z<.012 or not safe(y,z)):continue
            xx,yy,zz=shells[m+2,side*k]
            dest=(xx+side*.00039,yy+uniform(.00001,.00113),zz+uniform(-.00036,.00023))
            vane(dest,(x,y,z),uniform(.00018,.000348),rng.choice(throat if h else ('09507c','09557f','105883','10456c')),side,.00042)
    assert len(added)<75000
    # Build once, preserving every incoming triangle, face material and smooth
    # flag. The original face object then participates in the ordinary FK bind.
    poly=[tuple(p.vertices) for p in me.polygons]
    mi=np.empty(len(poly),'i');smooth=np.empty(len(poly),'?')
    me.polygons.foreach_get('material_index',mi)
    me.polygons.foreach_get('use_smooth',smooth)
    new=bpy.data.meshes.new(me.name+' · 微羽')
    joined=np.vstack((points,np.array(added)))
    new.from_pydata((joined@R.T+rest).tolist(),[],poly+fx,shade_flat=False)
    for ma in mats+[down]:new.materials.append(ma)
    new.polygons.foreach_set('material_index',np.concatenate((mi,np.full(len(fx),len(mats),'i'))))
    new.polygons.foreach_set('use_smooth',np.concatenate((smooth,np.ones(len(fx),'?'))))
    col=new.color_attributes.new(name='Velvet',type='BYTE_COLOR',domain='POINT')
    col.data.foreach_set('color_srgb',np.vstack((np.ones((nv,4)),np.array(color))).astype('f').ravel())
    at=new.attributes.new(name='DownRest',type='FLOAT_VECTOR',domain='POINT')
    at.data.foreach_set('vector',joined.astype('f').ravel())
    # Continuous fibre coordinates form a radial, asymmetric iris pattern
    # that follows the head and stays fixed while the eyeball is deforming.
    a=joined[:,1]+.01378;b=joined[:,2]-.0057
    r=np.maximum(.0004,np.hypot(a,b))
    vec=np.column_stack((a/r,b/r,r*36))
    at=new.attributes.new(name='IrisRay',type='FLOAT_VECTOR',domain='POINT')
    at.data.foreach_set('vector',vec.astype('f').ravel())
    new.update()
    assert not new.validate(verbose=False,clean_customdata=False)
    o.data=new
    name=me.name
    if not me.users:bpy.data.meshes.remove(me)
    new.name=name
    return len(added)

def enhance(scene):
    """Add fixed local-space follicle geometry before the native armature bind."""
    down=_down_material()
    stats={}
    for h in (False,True):
        name=('雌' if h else '雄')+'孔雀 · 眼、喙与冠轴'
        o=scene.objects[name]
        stats[name]=_face(o,h,down)
        if not h:
            for ma in o.data.materials:
                if any(x in ma.name for x in ('黑色素眼纹','眼周裸皮','喙甲','褐金虹膜','眼睑')):
                    _grade(ma,'虹膜' in ma.name)
    print('PLUMAGE',stats,flush=True)
    return stats
