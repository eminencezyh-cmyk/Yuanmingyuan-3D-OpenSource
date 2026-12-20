"""Structural tree work for the two parterres and the upper marble court."""
import bpy, math, random
from mathutils import Vector as V
from math import sin,cos,pi,tau,sqrt,atan2,ceil,floor
from functools import partial
import common as G
from common import (add,cube,rod,orb,cyl,frieze,skin,lathe,line,frame,group,
                    prism,flush,stone,limestone,cream,deep,lite,slate,dark,
                    grey,bronze,bronzelight,gold,oxide,patina,bark,teal,
                    jade,celadon,eavegold,lerp)
R=random.Random(17831759)
U=R.uniform
W=R.choice
Z=V((0,0,1))
X=V((1,0,0))
Y=V((0,1,0))
M={}

def setup():
    if M:return
    for k,h in [('柏荫','283A20'),('柏阴枝','374929'),('侧柏','465D35'),
                ('柏新叶','5F7444'),('柏嫩梢','71884C'),('柏浅梢','838E4F'),
                ('槐荫','283F1F'),('槐叶','425E2F'),('槐叶半明','596D35'),
                ('槐向阳叶','768944'),('槐新叶','8D993F'),
                ('草青','5F732F'),('草深','45582A'),('草尖','8A9040'),
                ('松下草','354422'),('野花','D7C8AB'),('菊蕊','B27836'),
                ('粉红','CB7068'),('藕粉','E4A991'),('绣红','922F3B'),
                ('象牙','E3D1B4'),('牡丹叶','234D28'),('牡丹青','456027')]:
        M[k]=G.material('E03  '+k,h,.71,0,9)

def polar(a,r=1,h=0):
    return V((r*cos(a),r*sin(a),h))
def polarpt(x,y,z,r,a):
    return (x+r*cos(a),y+r*sin(a),z)
def bead(p,z,r,m,k=24):
    line([(p[0]+r*cos(tau*i/k),p[1]+r*sin(tau*i/k),z) for i in range(k+1)],.014,m,5)
def stemline(path,r,mat,n=6):
    # Polyline swept from a butt to a tapered tip. Very short branches use
    # one underslung edge so leaves can overlap the junction naturally.
    line([V(p) for p in path],r,mat,n)

# ------------------ floor plan, mortared joints, edge returns -----------------
def normal(v,fallback=Z):
    return v.normalized() if v.length_squared>1.e-12 else fallback
def bowed(foot,tip,axis,w,mat,raise_=0.17,broad=False):
    """Double-curved leaf with a convex midrib and a drooping cuticle."""
    v=tip-foot
    n=normal(v.cross(axis),X);q=normal(n.cross(v),Z)
    w1=w*U(.84,1.148)
    if broad:
        # A wider leaf is resolved using a lower pair and an upper pair of lobes.
        a=foot+v*.268+q*(raise_*w*.83)
        b=foot+v*.614+q*(raise_*w*1.34)
        body=[foot,a-n*w*.747,b-n*w1,tip,b+n*w*.972,a+n*w1*.712,b+q*w*.289]
        add(body,[(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)],mat,True)
    else:
        c=foot+v*U(.367,.582)+q*(w*raise_)
        add([foot,c-n*w1,tip,c+n*w,c+q*w*.34],[(0,1,4),(1,2,4),(2,3,4),(3,0,4)],mat,True)
def cedar_frond(a,b,n,w,mat,dense=False):
    """Curved rachis, independently bent side sprays and relief along the midrib."""
    v=b-a
    right=normal(v.cross(n),X);out=normal(right.cross(v),n)
    twist=right*(w*U(-.371,.348))
    pts=[];uv=[]
    side=R.random()<.5
    scale=U(.86,1.057)
    for i,t in enumerate((0.,.391,.743,1.)):
        q=a+v*t+twist*(t*t)
        off=(.426,.971,.887,.382)[i]
        for j in (-1,0,1):
            loft=(.103+.221*sin(t*pi)) if j==0 else U(-.124,.116)
            pts.append(q+right*(j*w*off*scale)+out*(w*loft)+v*(.024*j*t))
            uv.append((.5+(-.5 if side else .5)*j,t))
    uv_records.append((len(G.pts),uv))
    add(pts,[(k,k+1,k+4,k+3) for k in (0,1,3,4,6,7)],spray_index[mat],True)
    if dense:
        for side in (-1,1):
            base=a+v*.271+right*(.068*side*w)+out*.13*w
            d=a+v*U(.626,.903)+twist*.58+right*side*w*U(.484,.703)+out*w*.51
            bowed(base,d,out,w*U(.079,.139),mat)
def juniper(seed=0,potted=False,tiers=3):
    """Clipped juniper, individually curved shoots over an open radial armature.

    The tree is never sealed with a sphere or cone. Short overlapping sprays
    carry the silhouette. The leader, whorls and branch junctions remain visible
    through the small gaps when the viewer moves around the tree.
    """
    local=R.getstate();R.seed(175900+seed)
    if not potted:
        dims=[(.664,1.368,.948),(1.317,2.102,.877),(2.075,3.662,.826)]
        if tiers==4:
            dims=[(.615,1.219,1.081),(1.082,1.948,.988),(1.834,2.708,.86),(2.609,4.334,.765)]
        trunk=.101
        if tiers==9:
            # Eight separately clipped horizontal canopies. The last, ninth shoot is a pointed ovoid.
            dims=[(1.748,3.066,1.735),(3.588,4.579,1.238),(5.133,5.983,1.046),
                  (6.679,7.471,.949),(8.236,9.017,.894),(9.892,10.576,.833),
                  (11.372,12.051,.694),(12.849,13.574,.595),(13.926,15.385,.492)]
            trunk=.133
    else:
        dims=[(.124,.65,.539),(.568,1.118,.488),(1.013,1.598,.427),(1.521,2.168,.401)]
        trunk=.053
        if tiers==31:
            dims=[(.228,.596,.479),(.827,1.127,.437),(1.336,2.018,.338)]
            trunk=.038
    height=dims[-1][1]
    sway=U(-.058,.051);seed0=U(-pi,pi)
    def axis(h):
        a=h/height
        return V((sway*a+sin(a*pi*1.114)*.018,.028*sin(pi*a*1.819),h))
    # Flared bole and shallow radial roots. The visible trunk is intentionally
    # short, as in the side views.
    prof=[(-.067,1.821),(.033,1.62),(.133,1.214),(.464,.918),
          (height*.331,.839),(height*.611,.61),(height*.857,.371),(height*.956,.086)]
    rr=[]
    for h,r in prof:
        rr.append([axis(h)+polar(tau*i/10,trunk*r*(1+.077*sin(tau*i*3/10+seed0))) for i in range(10)])
    skin(rr,bark,True,True,True)
    if not potted:
        for i in range(7):
            v=polar(seed0+i*tau/7)
            stemline([axis(.163),v*.15+Z*.049,v*U(.272,.389)-Z*.011],[.049,.059,.011],bark,5)
    baseM=[M['柏荫'],M['柏阴枝'],M['侧柏'],M['柏新叶'],M['柏嫩梢'],M['柏浅梢']]
    for k,(lo,hi,radius) in enumerate(dims):
        crown=k==len(dims)-1;H=hi-lo
        first=len(G.pts)
        if tiers==9:radius*=1.076 if k<3 else 1.054
        # Slightly inclined annular seams leave a narrow view of the branch stems.
        def shape(t):
            u=t**.879 if crown else t**.884
            if tiers==9 and not crown:
                toe=.135+.865*sin(.5*pi*min(1.,max(.0,t)/.183))**.684
                return radius*toe*max(.001,1.-max(0.,(t-.173)/.827)**1.854)**.511
            if tiers==31 and not crown:
                return radius*(.056+.944*sin(pi*t*.603)**.571)*max(.005,1.-t**7.54)**.25
            f=max(.001,sin(pi*u))**(.804 if crown else .447)
            return radius*f*((1.209-.496*t) if crown else (.878+.225*t))
        def shoot(t,a):
            h=lo+t*H+.026*sin(3*a+seed0+1.263*k)+.014*cos(5*a-1.061*k)
            r=shape(t)*(.995+.016*sin(7*a+seed0)+.032*cos(3*a+2.19*k))
            return axis(h)+polar(a,r)
        main=10 if potted else 14
        for i in range(main):
            a=tau*(i+U(-.182,.176))/main+seed0
            p=axis(lo+.114*H)
            bend=polar(a+.31,radius*.341,H*U(.023,.128))
            mid=p+bend
            end=shoot(.381,a)
            branch=mid.lerp(end,.569)-Z*.044
            r=trunk*U(.196,.332)
            stemline([p,mid,branch,end],[r,r*.898,r*.607,r*.218],bark,5)
            for j in (-1,1):
                nxt=shoot(.727 if j==1 else .204,a+j*.174)
                stemline([branch,branch.lerp(nxt,.62)-Z*.023,nxt],[r*.61,r*.38,r*.091],bark,4)
                # Ramified inner foliage under the bright growing tips.
                vi=nxt-branch
                for f in (0.,.55):
                    origin=branch+vi*f
                    cedar_frond(origin,origin+vi*.643+polar(a+j*.37,.143,.084),polar(a),radius*.136,baseM[W((0,1,1,2))])
        rows=(7 if crown else 5) if not potted else (5 if crown else 4)
        sectors=round(26+5*radius) if tiers==9 else 23 if not potted else 14
        if tiers==31:rows=7 if crown else 5;sectors=22
        if tiers==9:
            stops=([0.,.127,.243,.376,.514,.65,.777,.869,.941,1.] if crown else
                   [0.,.026,.067,.114,.193,.342,.504,.668,.811,.908,.97,1.])
            rows=len(stops)-1;sectors=round(25+18*radius)
        for row in range(rows):
            t0=row/rows;t1=(row+1)/rows
            if tiers==9:t0,t1=stops[row:row+2]
            r=shape(.5*(t0+t1))
            n=max(round(sectors*.48),round(sectors*r/radius))
            for i in range(n):
                a=tau*(i+.527*(row%2)+U(-.131,.131))/n+seed0+k*.218
                o=polar(a)
                q0=shoot(t0,a+.038)
                q1=shoot(min(.998,t1+(.004 if tiers==9 else .019)),a-.036)
                mid=shoot((t0+t1)*.5,a)
                rise=normal(q1-q0);nrm=normal(polar(a+pi/2).cross(rise))
                span=max(.131,(q1-q0).length)
                wide=.814*max(.078,tau*r/n)
                foot=q0-nrm*U(.048,.128)-rise*(span*(.051 if tiers==9 and not row else .243))
                tip=q1+nrm*U(.023,.074)+rise*(span*(.022 if tiers==9 and not row else .148))
                # Dark overlapping interior fans and brighter offset branches.
                u=R.random()+.323*(row/rows)+.041*min(4,k)
                index=1 if u<.18 else 2 if u<.753 else 3 if u<1.257 else 4
                if tiers==9 and row>=1 and R.random()<.763:index=min(5,index+1)
                cedar_frond(foot,tip,nrm,wide*U(.77,1.14),baseM[index],not potted and row%2==1)
                for j in (-1,1):
                    v=polar(a+pi/2,wide*j)
                    c=mid-v*.061-nrm*.078-rise*.061
                    d=mid+v*U(.331,.926)+rise*span*U(.204,.676)+nrm*U(.047,.107)
                    color=min(5,max(1,index+W((-1,0,0,0,1,1))))
                    cedar_frond(c,d,nrm,wide*U(.296,.536),baseM[color],False)
                    if not potted and row%2==0:
                        # Thin shoot raised above the coarser base of the spray.
                        e=mid+v*U(.148,.632)+rise*(span*U(-.087,.59))
                        bowed(e,e+(d-e)*.496+o*U(.029,.082)+Z*.038,nrm,wide*U(.061,.116),baseM[min(5,color+1)])
        if tiers in (9,31):
            # A gardener shears the stems at the crown edge. Keep a few short outer tips,
            # leaving an open understorey and the irregular branches within.
            import numpy as np
            pp=np.asarray(G.pts[first:],dtype='f')
            centre=np.array(axis((hi+lo)*.5)[:2])
            delta=pp[:,:2]-centre
            az=np.arctan2(delta[:,1],delta[:,0])
            hv=pp[:,2]
            wiggle=np.sin(az*4.197+seed0)*.014+np.cos(az*9+hv*7.713)*.008
            lower=lo+wiggle
            upper=hi+.018+wiggle
            hv[:]=np.minimum(upper,hv)
            hv[:]=np.maximum(lower-.047,hv)
            rel=np.clip((hv-lo)/H,.002,.993)
            if crown:
                bound=(np.sin(pi*rel**.879)**.75*(1.214-.449*rel)) * radius
            elif tiers==9:
                bound=radius*np.maximum(.001,1.-np.maximum(0.,(rel-.201)/.824)**1.854)**.511
            else:bound=radius*(.942+.086*np.sin(pi*rel))
            cap=bound+( .025 if tiers==31 else .037)+wiggle
            d=np.linalg.norm(delta,axis=1)
            ratio=np.minimum(1.,cap/np.maximum(d,.00001))
            pp[:,:2]=centre+delta*ratio[:,None]
            G.pts[first:]=[tuple(row)for row in pp]
    R.setstate(local)


uv_records=[]
spray_index={}
def atlas_uv(object_data):
    """Only sprays use this atlas. Bole and woody branches have metre coordinates."""
    if uv_records:
        import numpy as np
        vertex_uv=np.zeros((len(object_data.vertices),2),dtype=np.float32)
        for start,uv in uv_records:
            vertex_uv[start:start+len(uv)]=uv
        corner_id=np.empty(len(object_data.loops),dtype=np.int32)
        object_data.loops.foreach_get('vertex_index',corner_id)
        surface=object_data.uv_layers.new(name='圆柏细梢')
        surface.data.foreach_set('uv',vertex_uv[corner_id].ravel())
        uv_records.clear()
def scale_leaf_atlas():
    im=bpy.data.images.load(str(G.ROOT/'assets'/'cedar-coverage.png'),check_existing=True)
    im.colorspace_settings.name='Non-Color'
    return im
def twig_materials():
    if spray_index:return
    atlas=scale_leaf_atlas()
    for label in ('柏荫','柏阴枝','侧柏','柏新叶','柏嫩梢','柏浅梢'):
        h=G.specs[G.mats[M[label]].name][0]
        idx=G.material('E04  圆柏细梢 · '+label,h,.721,0,0);spray_index[M[label]]=idx
        ma=G.mats[idx];nt=ma.node_tree
        p=nt.nodes.get('Principled BSDF');p.location=(50,410)
        p.inputs['Specular IOR Level'].default_value=.218
        target=next(n for n in nt.nodes if n.type=='OUTPUT_MATERIAL')
        target.location=(818,312)
        nt.links.remove(next(e for e in nt.links if e.to_node==target))
        def new(node_type,x,y):
            n=nt.nodes.new('ShaderNode'+node_type);n.location=(x,y);return n
        im=new('TexImage',-1048,297);im.image=atlas
        im.interpolation='Linear';im.extension='CLIP'
        col=new('MixRGB',-731,393);col.blend_type='MULTIPLY'
        col.inputs[0].default_value=1
        col.inputs[1].default_value=(*(c*2.177 for c in G.rgb(h)),1.)
        nt.links.new(im.outputs['Color'],col.inputs[2])
        rand=new('ObjectInfo',-956,-178);var=new('MapRange',-633,-158)
        var.inputs[3].default_value=.839;var.inputs[4].default_value=1.237
        nt.links.new(rand.outputs['Random'],var.inputs[0])
        v=new('VectorMath',-317,469);v.operation='SCALE'
        nt.links.new(col.outputs[0],v.inputs[0]);nt.links.new(var.outputs[0],v.inputs['Scale'])
        nt.links.new(v.outputs[0],p.inputs['Base Color'])
        tr=new('BsdfTranslucent',37,603);nt.links.new(v.outputs[0],tr.inputs['Color'])
        veil=new('MixShader',318,544);veil.inputs[0].default_value=.217
        nt.links.new(p.outputs[0],veil.inputs[1]);nt.links.new(tr.outputs[0],veil.inputs[2])
        zero=new('BsdfTransparent',285,722)
        cov=new('Math',-274,209);cov.operation='GREATER_THAN';cov.inputs[1].default_value=.285
        nt.links.new(im.outputs['Alpha'],cov.inputs[0])
        mix=new('MixShader',567,432);nt.links.new(cov.outputs[0],mix.inputs[0])
        nt.links.new(zero.outputs[0],mix.inputs[1]);nt.links.new(veil.outputs[0],mix.inputs[2])
        nt.links.new(mix.outputs[0],target.inputs['Surface'])


def peony(center,rad,mat,pale,axis):
    q=normal(axis.cross(Y),X);u=axis.cross(q)
    for row,n in [(0,8),(1,6),(2,5)]:
        for j in range(n):
            a=tau*(j+.494*row+U(-.067,.067))/n
            c=cos(a)*q+sin(a)*u
            v=axis.cross(c)
            d=rad*U(.847,1.037)
            t=d*(.955-.297*row)
            w=d*(.378-.098*row)
            root=center+v*U(-.016,.016)-axis*d*.102
            low=center+c*t*.434+axis*d*.037
            end=center+c*t+axis*d*U(.214+.147*row,.366+.209*row)
            p=[root,low-v*w*.584,end-v*w*.917,end+axis*w*.297,
               end+v*w*.993,low+v*w*.586,center+c*t*.736+axis*.006]
            add(p,[(0,1,6),(1,2,6),(2,3,6),(3,4,6),(4,5,6),(5,0,6)],mat if j%3 or row==0 else pale,True)
    orb(*(center+axis*rad*.363),rad*.247,rad*.219,rad*.198,M['菊蕊'],7,4)
def flowering_shrub(index):
    local=R.getstate();R.seed(1886+index)
    mat,pale=[('绣红','粉红'),('粉红','藕粉'),('藕粉','象牙'),('象牙','藕粉')][index%4]
    for k in range(7):
        a=tau*k/7+index
        d=polar(a);j=polar(a+pi/2)
        base=polar(a,.071,-.046)
        h=U(.343,.653)
        c=d*U(.216,.335)+Z*h
        middle=base.lerp(c,.473)+j*.05
        stemline([base,middle,c],[.013,.009,.004],M['牡丹叶'],4)
        for k1 in range(3):
            t=.609*k1/3+.167
            q=base.lerp(c,t)+j*.028
            for sg in (-1,1):
                tip=q+d*U(.069,.132)+j*sg*U(.088,.169)+Z*U(-.061,.174)
                stemline([q,tip],[.004,.0021],M['牡丹叶'],3)
                for ang in (-1,0,1):
                    dest=tip+d*.061+j*.058*ang+Z*U(-.044,.05)
                    bowed(q.lerp(tip,.663),dest,Z,U(.026,.041),M[W(('牡丹叶','牡丹青','草深'))],U(.133,.329),True)
        # Flowering and non-flowering branches intermingle in the same bush.
        if k in (1,4) or (k==2 and index%2):
            axis=normal(Z*.849+d*U(.109,.619))
            peony(c,U(.082,.135),M[mat],M[pale],axis)
        else:
            for i in (-1,1):
                bowed(c-(c-middle)*.177,c+d*.129+j*.079*i+Z*.073,Z,.046,M['牡丹青'],.282,True)
    R.setstate(local)
