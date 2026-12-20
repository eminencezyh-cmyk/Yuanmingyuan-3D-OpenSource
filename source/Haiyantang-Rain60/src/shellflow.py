"""Renew the spill over the fluted shell. Closed, perforated water surfaces, moving caustic ridges,
separating filaments and a ballistic spray. Geometry and motion live in the blend. No frame callback.
"""
import bpy,math,numpy as np,random
from math import pi,tau,sin,cos,sqrt
from brokenwater import unit,prop,liquid,Water,Mist,G,Z,assign
from rainlib import mesh
from finish60 import lamp
R=random.Random(338209);U=R.uniform
X=np.array([1.,0.,0.]);Y=np.array([0.,1.,0.])
def raw_lip(phi):
    sc=.045*np.cos(22*phi)+.008*np.cos(44*phi)
    r=(sin(1.476)*.99+.01)**.965*(1.+sc)
    return 1.918*r*np.sin(phi),-18.903-1.096*r*np.cos(phi),2.785-.602*np.cos(phi)+sc*1.321

def membrane(P,N,h,t,w,speed,phase,delay,material,idx,col,mist):
    L,W=t.shape[0],w.shape[1]
    # Let air intrude between two rivulets. Longitudinal tears increase downstream.
    k=t[:-1];x=w[:,:-1]
    good=np.ones((L-1,W-1),bool)
    for j in range(29):
        side=R.choice([-1,1])
        ww=U(.035,.164);extent=U(.032,.166)
        u=U(.137,.997) if j<17 else U(.411,1.12)
        a=U(-.867,.9) if j>7 else side*U(.884,1.015)
        cut=(k-u)/extent
        loc=a+.027*np.sin(k*22.+j)+.025*np.cos(14*k-j)+U(-.14,.14)*cut
        value=(cut**2+((x-loc)/ww)**2)<1.
        good&=~value
    # Very small porosities should not leave single non-manifold corner vertices.
    for _ in range(9):
        a,b,c,d=good[:-1,:-1],good[1:,:-1],good[1:,1:],good[:-1,1:]
        hole=(a&c&~b&~d)|(b&d&~a&~c)
        if not hole.any():break
        a[hole]=b[hole]=c[hole]=d[hole]=True
    q=np.arange(L*W,dtype='i4').reshape(L,W)
    cell=np.stack((q[:-1,:-1],q[1:,:-1],q[1:,1:],q[:-1,1:]),-1)[good]
    keep,back=np.unique(cell,return_inverse=True)
    sides=back.reshape(-1,4);total=len(keep)
    e=np.stack((sides,np.roll(sides,-1,axis=1)),axis=-1).reshape(-1,2)
    key=np.sort(e,axis=1)
    _,ids,cnt=np.unique(key,axis=0,return_index=True,return_counts=True)
    rim=e[ids[cnt==1]]
    assert np.max(np.bincount(rim.ravel()))==2
    # Two true refracting surfaces. Slightly more water accumulates on torn edges.
    def select(a):return a.reshape(-1,3)[keep]
    surf=select(P);thick=select(h[...,None]*N)
    thick[np.unique(rim)]*=1.524
    top=surf+thick;bot=surf-thick
    sidewalls=np.stack([rim[:,1],rim[:,0],rim[:,0]+total,rim[:,1]+total],axis=1)
    faces=np.vstack((sides,sides[:,::-1]+total,sidewalls))
    o=mesh(col,'石蚌 · 水膜与裂隙 '+str(idx),np.vstack([top,bot]).tolist(),faces.tolist(),material)
    o.visible_shadow=False;o['落程 s']=float(delay[-1,0])
    a=np.clip(t,0.,1.);mix=.112+.888*a**.706
    tng=unit(np.gradient(P,axis=0));trans=unit(np.gradient(P,axis=1))
    for j,(fr,fl,amp)in enumerate([(2.947,3.1,.0192),(5.793,8.41,.0118),(9.467,15.53,.0068)]):
        omega=(fr+.096*idx)*tau
        ph=fl*w+np.sin((6.32+j)*a+phase*w)+phase*(j+1.)-omega*delay
        offset=(amp*mix)[...,None]*(N+.418*trans*np.cos(w*3.+phase)[...,None]+.418*tng*np.sin(3.1*w+j)[...,None])
        for i,fn in enumerate((np.cos,np.sin)):
            common=select(offset*fn(ph)[...,None])
            dh=.181*thick*select(np.repeat(fn(ph*1.+.912)[...,None],3,axis=2))
            prop(o,np.vstack([common+dh,common-dh]),'挟气波 %d·%d'%(j,i),omega,i==1)
    md=o.modifiers.new('水膜断口细分','SUBSURF');md.levels=1;md.render_levels=1;md.quality=1;md.use_limit_surface=False
    # Liquid droplets shed from the very boundaries of the slits.
    ends=np.unique(rim);dt=np.gradient(delay[:,0])
    for j in range(465):
        pt=int(keep[R.choice(ends)]);row=pt//W;side=pt%W
        if row<9 or row>=L-3:continue
        if delay[row,0]>.43 and R.random()<.48:continue
        loc=P[row,side];v=(P[row+1,side]-P[row-1,side])/(2.*dt[row])
        v+=N[row,side]*U(-.493,.457)+trans[row,side]*U(-.348,.371)+Z*U(-.236,.191)
        life=min((v[2]+sqrt(max(0.,v[2]**2+2*G*(loc[2]-.182))))/G,U(.086,.382))
        mist.drop(loc,v,life,.00045+R.random()**1.84*.0029,U(1.193,2.743))
    return int((~good).sum()),len(faces)
def apply(s,new,root):
    old=next(x for x in s.objects if x.name.startswith('蚌缘 · 珠帘'))
    old.hide_render=True;old.hide_viewport=True
    # Keep only the old feeder and bronze cup spray. Renew the particles belonging to the removed fall.
    particles=next(o for o in s.objects if o.name.startswith('跌水与承露盂 · 珠沫'))
    orig=particles.data
    co=np.empty(3*len(orig.vertices),dtype='f');orig.vertices.foreach_get('co',co)
    world=co.reshape(-1,3)+np.array(particles.location)
    mask=(world[:,1]>-23.)&(world[:,2]<=2.091)&(world[:,1]<-19.719)
    scale=np.empty_like(co);orig.attributes['粒径'].data.foreach_get('vector',scale)
    scale.reshape(-1,3)[mask]*=.017
    orig.attributes['粒径'].data.foreach_set('vector',scale)
    col=new('R60 · 蚌缘 / 翻水与破膜')
    film=liquid('H60 · 石蚌跌水 / 薄膜',.00239,.023,.083)
    cord=liquid('H60 · 石蚌跌水 / 裂缘',.00261,.028,.137)
    threads=Water();threads.rates=[2.843*tau,7.127*tau]
    mist=Mist();tear=faces=count=0
    for idx,b in enumerate((-3,-1,1,3),1):
        a=b*pi/22.+U(-.005,.005);outside=abs(b)==3;L=119;W=39
        u=np.linspace(-.103,1.,L)[:,None];v=np.linspace(-1.,1.,W)[None,:]
        mix=np.clip(u,0.,1.);ramp=np.clip((u+.103)*9.709,0.,1.);ramp=ramp**2*(3.-2*ramp)
        ph=U(-pi,pi);ph2=U(-pi,pi)
        phi=a+(U(.061,.078)if outside else U(.077,.096))*v
        x0,y0,z0=raw_lip(phi)
        z0+=.0185+.0107*(1.-v*v)
        # The pour begins in the bowl and passes over actual scallop troughs.
        y0+=.022
        vz=U(.234,.421);speed=U(1.476,1.887)
        life=(vz+np.sqrt(vz**2+2*G*(z0-.143)))/G
        delay=u*life
        # Fan out across each lip. Small differences of velocity break the stream into ribs.
        spread=np.sign(b)*(.254 if outside else .166)
        vx=spread+v*.086+.019*np.sin(7*v+ph)
        vy=speed+.056*np.sin(v*6.71+ph)+.028*np.sin(14.1*v-ph2)+.016*np.cos(24.4*v+ph)
        x=x0+vx*delay+mix*.0112*np.sin(21.*mix+ph+2.71*v)
        y=y0-vy*delay+.0133*mix*np.cos(6.33*v+19.*mix+ph2)
        z=2.118+(z0-2.118)*ramp+vz*np.maximum(0.,delay)-.5*G*np.maximum(0.,delay)**2
        z+=.00344*np.cos(9*v+12.*u+ph2)+.00203*np.sin(17.2*v-24*u+ph)
        surf=np.stack([x,y,z],axis=-1)
        n=unit(np.cross(np.gradient(surf,axis=0),np.gradient(surf,axis=1)))
        h=U(.00631,.0095)/(1.+mix*3.41)*(.973-.271*v*v)*(1.+.153*np.sin(13*v+29*u+ph))
        d,f=membrane(surf,n,h,u,v,speed,ph,delay,film,idx,col,mist)
        tear+=d;faces+=f
        for j in range(15):
            # Beaded ligaments pull away from the slits at different heights.
            pos=(0 if j%2 else W-1) if j<5 else R.randrange(W)
            first=3 if j<6 else R.randrange(13,63)
            p=surf[first:,pos,:].copy();frac=mix[first:];t=delay[first:,pos:pos+1]
            sign=-1 if pos==0 else 1 if pos==W-1 else R.choice([-1,1])
            p+=(t-t[0])*(sign*X*U(.016,.238)+Y*U(-.313,.236)+Z*U(-.092,.012))
            p+=frac*.014*(np.sin(t*26.+j)*X+np.cos(t*34.-ph2-j)*Y)
            th=unit(np.gradient(p,axis=0));T=unit(np.cross(th,Y if j%3 else X));B=np.cross(th,T)
            a0=np.arange(10)[None,:]*tau/10
            r0=U(.00246,.00693)*(1.-.453*frac)*np.maximum(.29,1.+.308*np.cos(67.6*t+j)+.307*np.sin(87.*t-ph2))
            axis=T[:,None,:]*np.cos(a0)[...,None]+B[:,None,:]*np.sin(a0)[...,None]
            pts=p[:,None,:]+r0[...,None]*axis
            e=(.137+.863*frac)[...,None]
            A=(.0134*T[:,None,:]+.0015*axis)*e;C=(.0096*B[:,None,:]+.00087*axis)*e
            threads.wave(pts,cord,[(A,ph+1.21*j+np.cos(t*6)),(C,ph2-j*2.63+np.sin(9*t+j))],t)
            count+=1
            mist.impact(p[-1]+.064*Z,19,.049,.111,.0034,.679)
    ob=threads.finish(col,'石蚌 · 裂流、收束与断珠')
    mist.emit(col,'石蚌 · 薄膜逸珠和池面溅落')
    key=lamp(col,'石蚌 · 庭前反光',(.98,-22.451,2.842),(.345,-20.18,1.814),(.787,.919,1.),11.8,.351,1.771,True,98)
    key.visible_diffuse=False;key.visible_volume_scatter=False
    return dict(ribbons=4,perforated_cells=tear,membrane_faces=faces,strips=count,spray=len(mist.path),replaced_particles=int(mask.sum()))
