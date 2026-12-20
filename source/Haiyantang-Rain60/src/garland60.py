"""Cut classical mouldings with small radius arrises and sculpt the acanthus from the existing
hall's measurements. The original strokes and assembly datums are kept for every piece.
"""
from pathlib import Path
import sys,math,random,collections,functools,time,bpy
import numpy as np
from math import pi,tau,cos,sin,sqrt
from mathutils import Vector as V
sys.path.insert(0,str(Path(__file__).resolve().parent/'lineage'))
sys.path.insert(0,str(Path(__file__).resolve().parent))
from domains import field,Blocks
from edgecraft import ease_boxes,round_profiles
R=random.Random(893723)
class Atelier:
    def __init__(self,a,g):
        self.a=a;self.g=g;self.precision=1;self.hand=0;self.drops=0;self.turns=0
        self.prime=a.roll;self.stem=a.scroll;self.ori=a.palmette
        a.leaf=self.leaf;a.roll=self.roll;a.scroll=self.scroll;a.palmette=self.palmette
        self.region='';self.medium=False
        route=a.route
        def curves(ctrl,n=7):
            return route(ctrl,n*(3 if self.precision==3 else 2 if self.precision==2 else 1))
        a.route=curves
        oval=a.oval
        def ellipse(x,z,rx,rz,n=28,a=0,b=tau):
            return oval(x,z,rx,rz,max(n,93 if self.precision>=2 else 46),a,b)
        a.oval=ellipse
    def leaf(self,x,d,z,dx,dz,w,relief,m=None,bend=0,saw=False,rib=False,n=6):
        if m is None:m=self.g.lite
        l=max(1e-6,math.hypot(dx,dz));nx=-dz/l;nz=dx/l
        close=self.precision
        hero=close==3 and (l>.277 or (abs(x)<.57 and z>11.4)) and l>.137
        if hero:
            N=61 if l<.401 else 91 if l<.78 else 129
            C=57 if saw else 39
        elif close>=2:
            N=max(18,round(n*2.7))+int(min(l,.8)*17);C=23 if saw else 17
        elif close==1:
            N=max(13,round(n*2.32));C=17 if saw else 13
        else:
            N=max(9,round(n*1.76));C=11 if saw else 9
        self.hand+=1
        t=np.linspace(0.,1.,N)[:,None]
        theta=np.linspace(-pi/2,pi/2,C)
        # Rounded lateral undercut and a thick back for the stone. A single continuous piece.
        B=11 if hero else 5
        theta=np.r_[theta,np.linspace(pi*.5,pi*1.5,B+2)[1:-1]][None,:]
        k=np.sin(theta);h=np.cos(theta);ak=np.abs(k);face=np.clip(h*3.,0.,1.)
        v=np.sin(pi*t);phase=R.uniform(-1.2,1.2)
        steps=min(8,max(3,round(l*5+2)))if saw else 2
        off=R.uniform(-.073,.076)
        curl=t+.083*ak**1.63*(1.1-.57*t)+.0146*k+.032*k*k*np.sin(6.*t+phase)
        wave=tau*(steps*curl+.07*np.sin(6.*curl+phase))+phase
        cup=.5+.5*np.cos(wave)
        cut=.219 if saw else .035
        breadth=w*(.016+v**.72)*(.61+.694*t)*(1.+off*k)
        width=breadth*(1.-cut*cup**1.96*(.27+.73*ak**2))
        # The apex rolls toward the light. The veins flow out from a raised midrib, merging at the margin.
        lateral=k*width
        along=l*t+(.048 if saw else .013)*l*ak**1.71*v*(.66+.34*np.sin(wave*.86))*(.312+.688*t)
        curve=bend*v+R.uniform(-.029,.027)*w*v*np.sin(6.*t+phase)
        p=x+(dx/l)*along+nx*(lateral+curve)
        q=z+(dz/l)*along+nz*(lateral+curve)
        h0=relief*(.151+.803*v**.738+.198*t)
        spine=.18*np.exp(-(k/.094)**2)+.089*np.exp(-(k/.241)**2)
        flute=.112*(.5+.5*np.cos(wave+.8))**1.557*ak**.79
        rim=.132*np.exp(-((ak-.794)/.134)**2)
        keel=.661*h+spine+rim-flute+.095*ak**2
        if saw:
            groove=np.exp(-((ak-.371)/.17)**2)*.174
            keel-=groove*(.707+.293*np.cos(wave+.2))
            if hero:
                # Anatomical lateral flutes bracket a ridge. Avoid regular saw teeth at the silhouette.
                vane=wave+ak**.759*2.76-.731
                boundary=(.5+.5*np.cos(vane))**9
                keel-=.093*boundary*v**.631*np.sin(ak*pi)**.411
                keel+=.039*(.5+.5*np.cos(vane+.76))**6*v*np.sin(ak*pi)**.671
                keel-=.052*np.exp(-((ak-.146-.032*np.cos(wave))/.059)**2)*v
                keel+=.017*np.cos(47*ak+.67*wave)*v**1.332*ak
                keel+=.041*np.sin(9.*t+3.23*k+phase)*v
        if rib:
            keel+=.061*np.exp(-(k/.057)**2)
        keel+=.048*k*np.cos(6.1*t+phase)+.067*t**7
        height=np.where(h>0.,.089*h+keel,.555*h+.095)
        height-=.113*ak**4*v*np.cos(wave)*np.clip(l*5,.14,.97)
        # Loss of the tools' bite with distance from the tip.
        drift=.0049*np.cos(29*t+3*k+phase)*np.sin(41*k-11*t+phase)*v
        P=np.stack((p,-d-h0*(height+drift),q),axis=-1)
        assert np.all(np.isfinite(P))and np.min(np.linalg.norm(np.diff(P,axis=0),axis=-1))>3.e-7
        self.g.skin(P.tolist(),m,True,True,True,True)
    def palmette(self,x,d,z,w,h,m=None,count=9):
        if m is None:m=self.g.lite
        # Fluted scallop with an underturned edge and rear wall. The previous open relief
        # left a visible razor-thin fan when seen against the sky.
        seg=count*(16 if self.precision>=2 else 8);u=np.linspace(0.,1.,seg+1)[None,:]
        seq=[(.018,-.029),(.018,.071),(.094,.231),(.273,.521),(.47,.798),(.697,.944),
             (.854,.979),(.927,.962),(.974,.903),(.996,.861),(1.002,.812),(1.003,.718),
             (.998,.573),(.982,.404),(.952,.198),(.891,-.019),(.461,-.212),(.127,-.277),(.024,-.166)]
        t=np.asarray([a for a,b in seq])[:,None];k=np.asarray([b for a,b in seq])[:,None]
        a=(u-.5)*(2.853-.11*t)
        fl=.5-.5*np.cos(tau*count*u)
        s=(.022+.978*t)*(.937+.063*fl)
        C=x+w*s*np.sin(a);D=z+h*s*(.039+.961*np.cos(a))
        E=.018+.058*w+k*w*(.106+(.031+.111*t)*fl**1.46)
        pts=np.stack([C,-d-E,D],axis=2).transpose(1,0,2)
        self.g.skin(pts.tolist(),m,True,True,True,True)
        for j in range(count):
            a=((j+.5)/count-.5)*2.8
            self.leaf(x,d+.04,z,w*.954*sin(a),h*(.155+.807*cos(a)),w*.11,w*.161,m,.013*sin(a),False,False,5)
    def scroll(self,x,d,z,w,h,r,m=None,rev=1,start=0,turns=1.08,n=19,k=.67):
        if m is None:m=self.g.lite
        self.turns+=1
        p=[]
        N=max(int(n*(3.9 if self.precision>=2 else 2.34)),34)
        for j in range(N+1):
            t=j/N;frac=1-(1-t)**1.183
            a=start+tau*frac*turns;l=(1-.945*frac)**1.35
            p.append((x+rev*w*cos(a)*l,z+h*sin(a)*l))
        self.roll(p,d,r,m,r*k,'b',False,False,lambda f:.286+.814*(1-f)**1.34)
        # A long carved line on the high point of the return, tapering away before the root.
        if (self.precision>=2 and r>.048)or(self.precision==3 and r>.027):
            self.roll(p[1:-4],d,r*.214,m,r*k*1.131,'r',False,True,
                      lambda f:(.333+.753*(1.-f)**1.34)*(.54+.46*min(1.,f*18,(1.-f)*27)))
    def roll(self,path,d,w,m=None,h=None,profile='b',closed=False,smooth=False,scale=None):
        if m is None:m=self.g.lite
        p=self.a.clean(path);n=len(p)
        if n<2:return
        if not isinstance(profile,str):return self.prime(p,d,w,m,h,profile,closed,smooth,scale)
        raw={'b':[(-.5,-.27),(.5,-.27),(.501,.484),(.46,.697),(.34,.93),(.224,1.),(-.236,1.),(-.357,.945),(-.461,.711),(-.502,.485)],
             's':[(-.5,-.247),(.5,-.247),(.5,.494),(.403,.498),(.401,.624),(.278,.646),(.19,.681),
                  (.095,.791),(-.025,.969),(-.151,1.012),(-.28,.931),(-.389,.651),(-.50,.619)],
             't':[(-.5,-.286),(.5,-.286),(0,1.)],
             'r':[(-.5,-.274),(.5,-.274),(.5,.421),(.396,.723),(.219,.921),(0,1.),(-.219,.921),(-.396,.723),(-.5,.421)],
             'q':[(-.5,-.282),(.5,-.282),(.5,1.),(-.5,1.)]}[profile]
        fillet=.319 if profile in ('r','b')else .154
        q=[]
        for i,P in enumerate(raw):
            A=raw[i-1];B=raw[(i+1)%len(raw)]
            if i<=1 or self.precision==0:q.append(P);continue
            L=math.dist(A,P);K=math.dist(B,P)
            if min(L,K)<1.e-6:q.append(P);continue
            rr=min(fillet*min(L,K),.101 if profile!='q'else .058)
            for t in ((0.,.5,1.)if self.precision>=2 and (w>.047 or self.region=='A07')else(0.,1.)):
                q.append(tuple(P[mx]+rr*((A[mx]-P[mx])*(1-t)**2/L+(B[mx]-P[mx])*t*t/K)for mx in (0,1)))
        # Add short guards along a long arris so flats remain truly planar on smooth shading.
        if n>3 and closed and self.precision>=1 and n<=18:
            fresh=[]
            for i,(ax,ay)in enumerate(p):
                b,c=p[(i+1)%n];f=min(.164,.00148/max(1.e-6,math.hypot(b-ax,c-ay)))
                fresh.extend([(ax,ay),(ax+f*(b-ax),ay+f*(c-ay)),(b+f*(ax-b),c+f*(ay-c))])
            p=fresh
        self.prime(p,d,w,m,h,q,closed,True,scale)

def assemble(path):
    import common as g,architecture as a
    from finish60 import shape_group
    import json
    worker=Atelier(a,g);memo={};keys=[];arrays={};roles={};placements=[]
    older=a.orb;line=a.line
    def group(nm):
        worker.region=nm[:3];g.col=bpy.context.scene.collection
    def sphere(x,y,z,rx,ry,rz,m,n=12,v=8,tilt=0,turn=0):
        if worker.cast and ((n,v)==(7,4)or n==12 and v==6 and abs(y+.181)<.00001):
            return older(x,y,z,rx,ry,rz,m,n,v,tilt,turn)
        limit=(14,16,24,36)[worker.precision]
        if max(rx,ry,rz)<.04:limit=max(14,limit//2)
        return older(x,y,z,rx,ry,rz,m,max(n,limit),max(v,int(.568*limit)),tilt,turn)
    def filament(path,r,m,n=8):
        if worker.cast and len(path)==23 and n==8 and m==g.gold:return line(path,r,m,n)
        return line(path,r,m,max(n,(8,11,14,16)[worker.precision]))
    def place(key,name,fn,base,dx=0,d=0,z=0,bevel=0):
        family=key[0]if isinstance(key,tuple)else key
        if family in ('seat','joinery','return','pair','aux-pier'):return {}
        x0,y0,t0=base
        x0+=dx*cos(t0)+d*sin(t0);y0+=dx*sin(t0)-d*cos(t0)
        tier=int(name.startswith('西面正中'))+(1 if family in ('cast','shaft','case','pier')else 0)
        if family=='crown':tier=3 if name.startswith('西')else 1
        elif family=='cast':tier=2 if name.startswith('西')else 1
        elif family=='frame':tier=2 if name.startswith('西面正中')else 0 if '楼下'in name else 1
        elif family in ('hanging','small-hanging','downstairs','end'):tier=1
        if family=='pier':tier=1 if key[1]else 0
        token=(key,tier)
        if token in memo:
            placements.append((name,(x0,y0,z),memo[token]))
            return {}
        idx='A%03d'%len(keys);keys.append(idx)
        memo[token]=idx;placements.append((name,(x0,y0,z),idx))
        g.frame();assert not g.pts;worker.precision=tier;worker.cast=family=='cast'and key[-1]
        fn()
        if family=='crown':
            # Small stone returns under the crown shell and the seed box within the raised glazed lotus.
            for zz,width,depth,hh,mm in [(14.201,.746,.71,.045,g.stone),(14.246,.722,.711,.036,g.cream),(14.281,.689,.659,.028,g.limestone),
                    (14.332,.628,.582,.029,g.cream),(14.361,.645,.627,.027,g.lite)]:
                a.block(0,.18,zz,width,depth,hh,mm)
            for j in range(13):
                t=tau*j/13.
                for rr,rad,dep,material in [(.046,.0078,1.021,g.eavegold),(.035,.0053,1.029,g.eavegold)]:
                    if rr<.04 and j%2==1:continue
                    older(rr*cos(t),-dep,11.59+rr*sin(t),rad,rad*.925,rad,material,18,9)
            older(0,-1.036,11.59,.011,.0059,.011,g.eavegold,26,11)
        ob=g.flush(name);me=ob.data;ob.location=(x0,y0,z);ob.rotation_euler[2]=t0
        bpy.context.view_layer.update()
        if worker.cast:
            cut=shape_group('door',ob,True)
            assert sum(q[3]==184 for q in cut)==1 and sum(q[3]==84 for q in cut)==1,(name,cut)
        # Retain the visible arrises of dressed blocks. Clamp width against individual piece thickness.
        if family not in ['frame','pier','crown','end','downstairs','hanging','small-hanging']:
            round_profiles(me,worker.region,name)
        ease_boxes(ob,worker.region)
        if ob.modifiers:
            bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
            ev=ob.evaluated_get(dg);me=ev.data
        assert len(me.polygons)>0
        p=field(me.vertices,'co',3,'f');w=field(me.loops,'vertex_index')
        n=field(me.polygons,'loop_total')
        area=field(me.polygons,'area',1,'f')
        assert np.min(area)>1.e-14,(idx,name,np.min(area),int(np.sum(area<=1e-14)))
        arrays[idx+'_pos']=p;arrays[idx+'_corner']=w;arrays[idx+'_size']=n
        arrays[idx+'_mat']=field(me.polygons,'material_index')
        arrays[idx+'_smooth']=field(me.polygons,'use_smooth',1,np.bool_)
        if me.has_custom_normals:arrays[idx+'_norm']=field(me.corner_normals,'vector',3,'f').astype('f2')
        roles[idx]=[worker.region,name,[m.name for m in me.materials],len(n),int(n.sum())-2*len(n)]
        print('RELIEF',idx,name,len(n),roles[idx][-1],flush=True)
        orig=ob.data;bpy.data.objects.remove(ob,do_unlink=True)
        if orig.users==0:bpy.data.meshes.remove(orig)
        return {}
    a.fp=place;a.orb=sphere;a.line=filament;a.group=group
    for upper in (False,True):
        for i,base,w,L,H,zone,west,nm in a.points(upper):
            a.decor(i,base,w,L,H,zone,west,nm,upper,a.holes(zone,west,upper))
    summary=dict(leaves=worker.hand,scrolls=worker.turns,independent=len(keys),members=len(placements),
                 polygons=sum(q[3] for q in roles.values()),triangles=sum(q[4]for q in roles.values()))
    arrays['doc']=json.dumps(dict(roles=roles,users=placements,summary=summary),ensure_ascii=False)
    path.parent.mkdir(parents=True,exist_ok=True)
    np.savez_compressed(path,**arrays)
    print('CARVED',summary,flush=True)

def apply(s,new,root):
    import json,hashlib
    src=root/'src'/'ornament.npz'
    db=np.load(src,allow_pickle=False);meta=json.loads(str(db['doc']));source=meta['roles'];lookup={}
    for idx,(group,name,mats,polys,tris)in source.items():
        a=db[idx+'_pos'];lp=db[idx+'_corner'];sz=db[idx+'_size'];start=np.cumsum(sz,dtype='i4')-sz
        m=bpy.data.meshes.new(name+' · 摺叶与圆棱')
        for key in mats:
            mat=bpy.data.materials.get(key)or next((o for o in bpy.data.materials if o.name.startswith(key[:3])),None)
            assert mat,key
            m.materials.append(mat)
        m.vertices.add(len(a));m.vertices.foreach_set('co',a.ravel())
        m.loops.add(len(lp));m.loops.foreach_set('vertex_index',lp)
        m.polygons.add(len(sz));m.polygons.foreach_set('loop_start',start)
        m.polygons.foreach_set('material_index',db[idx+'_mat']);m.polygons.foreach_set('use_smooth',db[idx+'_smooth'])
        m.update(calc_edges=True)
        if idx+'_norm'in db:
            normal=db[idx+'_norm'].astype('f')
            normal*=1./np.maximum(.0001,np.linalg.norm(normal,axis=-1,keepdims=True))
            m.normals_split_custom_set(normal)
        lookup[idx]=m
    mapped=set();previous=set();worst=0.
    members=[ob for ob in s.objects if ob.type=='MESH'and ob.users_collection and ob.users_collection[0].name[:3] in ('A06','A07','A08','A09')]
    for name,org,idx in meta['users']:
        q=[o for o in members if (o.name==name or o.name.startswith(name+'.'))and(o.location-V(org)).length<.004]
        assert len(q)==1 and q[0]not in mapped,(name,org,[o.name for o in q])
        ob=q[0];mapped.add(ob);previous.add(ob.data)
        prior=field(ob.data.vertices,'co',3,'f');after=field(lookup[idx].vertices,'co',3,'f')
        dist=max(float(np.max(np.abs(prior.min(0)-after.min(0)))),float(np.max(np.abs(prior.max(0)-after.max(0)))))
        assert dist<.145,(name,'unexpected bounds difference',dist)
        worst=max(worst,dist)
        for md in list(ob.modifiers):
            assert md.type in ('BEVEL','WEIGHTED_NORMAL');ob.modifiers.remove(md)
        ob.data=lookup[idx]
    for m in previous:
        if not m.users:bpy.data.meshes.remove(m)
    db.close()
    print('MAPPED',len(mapped),worst,flush=True)
    return dict(**meta['summary'],max_bounds_change=round(worst,5),sha256=hashlib.sha256(src.read_bytes()).hexdigest())

if __name__=='__main__':assemble(Path(sys.argv[-1]))
