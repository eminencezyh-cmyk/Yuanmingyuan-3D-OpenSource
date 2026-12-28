"""Fine-leafed ground cover with its own root elevations. Biased to the uphill side of path two."""
import bpy
import numpy as np
from math import *
from cultivate import Grove,rot,norm,unit,Z,srgb
from planting import mesh
import layout as L,craft as C
from craft import SC
GROUP='园六　林下 · 蕨叶和荫生阔叶'
def sticker(g,origin,limit):
    n=len(origin);rng=g.rng
    def uniform(a,b):return rng.uniform(a,b,(n,1))
    # Compact arcuate leaf fans, with a fine keeled vein found in the changing highlight.
    k=10;A=np.arange(k)*2.399963
    angle=np.tile(A,n)+np.repeat(uniform(-pi,pi),k)+rng.uniform(-.175,.161,n*k)
    way=rot(angle)
    side=np.cross(Z,way)
    h=np.repeat(uniform(.105,.253)*limit[:,None],k,0)*rng.uniform(.465,1.06,(n*k,1))
    t=np.linspace(0,1,6)[None,:,None]
    arch=rng.uniform(.25,.72,(n*k,1));reach=rng.uniform(.473,.947,(n*k,1))
    a=np.repeat(origin,k,0)
    spine=a[:,None,:]+(h*arch*Z)[:,None,:]*np.sin(2.314*t)+(h*.363*Z)[:,None,:]*t+(way*reach*h)[:,None,:]*(t**1.681)
    wing=side[:,None,:]*(h*rng.uniform(.103,.214,(n*k,1)))[:,None,:]*((np.sin(t*2.949)+.006)**.649)
    wing=wing*(1.-t**9)+np.array([.00013,.00011,.0])
    fold=Z*norm(wing)*.236
    v=np.stack((spine+wing,spine+fold,spine-wing),axis=2)
    idx=np.arange(n*k*18,dtype='i').reshape(n*k,6,3)
    c=rng.uniform(.104,.918,(n*k,1))
    base=srgb((54,80,45))*(1.-c)+srgb((126,147,66))*c
    col=base[:,None,:]*(.246+t*.967)
    color=np.stack((col*.834,col*1.145,col*.812),axis=2)
    g.add(v,[np.stack((idx[:,:-1,j],idx[:,:-1,j+1],idx[:,1:,j+1],idx[:,1:,j]),-1).reshape(-1,4)for j in (0,1)],color.reshape(-1,3))
def fern(g,p,scale):
    n=len(p);k=7;length=n*k;r=g.rng
    phi=np.repeat(r.uniform(-pi,pi,n),k)+np.tile(np.arange(k)*2.39996,n)+r.uniform(-.13,.13,length)
    h=np.repeat(scale,k)[:,None]*r.uniform(.191,.425,(length,1))
    side=np.cross(rot(phi),Z)
    along=rot(phi);root=np.repeat(p,k,0)
    tip=r.uniform(.659,1.,(length,1))
    bend=r.uniform(.546,.966,(length,1))
    def path(t):
        return root[:,None,:]+(h*tip*along)[:,None,:]*(t**1.667)+(h*bend*Z)[:,None,:]*np.sin(t*2.189)+(h*.128*Z)[:,None,:]*t
    t=np.linspace(0,1,11)[None,:,None]
    # A real central rachis with paired, slightly drooping side pinnae.
    g.wood(path(t),np.linspace(.0034,.000519,11),4)
    for u in [-1.,1.]:
        t=np.linspace(.263,.973,13)[None,:,None]+u*.0081
        a=path(t);spread=np.sin(t*2.94)**.612
        b=(side*h*u)[:,None,:]*spread*r.uniform(.111,.223,(length,13,1))+(along*h*.16)[:,None,:]*spread
        q=(along*h)[:,None,:]*.038*spread
        vtx=np.stack([a,a+b*.44+q,a+b*.748+q*.67,a+b-Z*norm(b)*.336,
               a+b*.664-q*.793,a+b*.321-q*.91,a+b*.52+Z*norm(b)*.164],axis=2)
        ids=np.arange(length*13*7,dtype='i').reshape(-1,7)
        m=srgb((114,147,59))
        clr=r.uniform(.673,1.237,(length,1,1))*(.623+t*.588)*m
        pigment=np.stack([clr*.473,clr*.945,clr,clr*1.287,clr*.916,clr*.834,clr*1.093],2)
        g.add(vtx,[ids[:,(0,1,6)],ids[:,(1,2,3,6)],ids[:,(6,3,4,5)],ids[:,(6,5,0)]],pigment.reshape(-1,3))
def build(mat,grow,parent):
    if C.MODE=='sketch':return
    C.layer(GROUP,parent);patches=[]
    for i in range(5):
        rng=np.random.default_rng(41134+6547*i)
        g=Grove(rng)
        row=L.RINGS[i+1];high=L.TRACK_R[i]-.944;lo=row+.286
        def plant(n,margin,herb):
            rr=rng.uniform(lo+margin,high-margin,n);aa=rng.uniform(-pi,pi,n)
            # A few denser fern groups on the side of the actual walking angle, away from the paving.
            if i==1:
                aa[:n//3]=rng.uniform(3.386,4.289,n//3)
                rr[:n//3]=rng.uniform(high-.942,high-margin,n//3)
            elif i<4:
                aa[:n//5]=rng.uniform(2.736,3.512,n//5)
            keep=rr*np.abs(np.sin(aa-L.gap_axis(i+1)))>1.161+margin
            patch=np.sin(1.937*rr+.714*aa)+np.cos(4.11*rr*np.sin(aa)+.4)+np.cos(1.14*rr*np.cos(aa))
            keep&=(patch>-.73) | ((aa>3.51)&(aa<4.318)&(i==1))
            r=rr[keep];a=aa[keep]
            root=np.asarray([(-k*sin(th),k*cos(th),grow(k,th)-.024)for k,th in zip(r,a)])
            scales=rng.uniform(.768,1.18,len(root))*(1.+.093*patch[keep])
            if len(root):herb(g,root,scales)
            return len(root)
        k=round((high-lo)*pi*(lo+high))
        nb=plant(round(k*1.398*C.QUALITY),.159,sticker)
        nf=plant(round(k*.184*C.QUALITY),.377,fern)
        m=mesh(g.finish(),'荫生草木 %02d'%(i+1),C.PACK['bark'],mat)
        o=bpy.data.objects.new('第%d段 · 林下蕨叶与叶丛'%(i+1),m);C.layer(GROUP).objects.link(o)
        o['蕨丛']=nf;o['叶丛']=nb
        patches.append((nf,nb))
    C.step('Understorey',fern=sum(q[0]for q in patches),clusters=sum(q[1]for q in patches))
