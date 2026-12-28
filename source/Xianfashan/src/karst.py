"""Carve a small family of Taihu-style limestones in a metric grid.
Preparation only. The resulting surface, weathering and measurements are shipped.
"""
import math,sys
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, label, binary_fill_holes
from skimage.measure import marching_cubes
from evidence import ROOT,DOC,sha,write
# A stone is grown from a foot with two or three oblique seams of resistant limestone.
# Horizontal solution tubes then pierce both faces. Values below zero mean intact material.
def carve(k,d):
    rng=np.random.default_rng(1533001+k)
    phase=rng.uniform(-math.pi,math.pi)
    h=[3.72,3.01,3.38,2.07,2.26,1.63,1.12,1.20][k]
    span=[1.14,1.24,1.30,1.39,1.55,1.26,1.12,1.28][k]
    origin=np.array([-2.32,-1.42,-.896],dtype='f')
    shape=(int(4.64/d)+2,int(2.84/d)+2,int((h+1.91)/d)+2)
    u,v,w=np.ogrid[tuple(slice(n)for n in shape)]
    x=(u*d+origin[0]).astype('f');y=(v*d+origin[1]).astype('f');z=(w*d+origin[2]).astype('f')
    # Vary the wavelength of the weathering in three directions. Mineral seams are thinner
    # across the bedding plane and broken up where two notches meet.
    def field(f):
        noise=rng.normal(size=shape).astype('f')
        s=gaussian_filter(noise,tuple(q/d for q in f))
        return s/max(.000001,float(s.std()))
    lean=rng.uniform(-.21,.24);pitch=rng.uniform(-.15,.18)
    X=x+.111*np.sin(2.84*z+.71*y+phase)+.063*field((.142,.105,.248))
    Y=y+.092*np.sin(3.36*x-1.071*z+phase)+.061*field((.136,.108,.193))
    Z=z+x*lean+y*pitch+.039*field((.163,.14,.091))
    def ell(cx,cy,cz,rx,ry,rz,n=2):
        t=((X-cx)/rx)**2+((Y-cy)/ry)**2+((Z-cz)/rz)**2
        return (np.sqrt(t)-1.)*min(rx,ry,rz)
    sdf=ell(0,0,.08,span,.70,.49)
    def unite(a,b,k=.13):
        return np.minimum(a,b)-np.maximum(.0,k-np.abs(a-b))**2*(.25/k)
    # Core bedding masses. Avoid a freestanding stone balanced on a voxel.
    direction=1 if k in(0,2,3,7)else -1
    for f,shift,r0,r1,dz in [(0.24,-.18,.81,.605,.334),(.48,.087,.80,.462,.274),(.732,-.085,.72,.535,.263),(.885,-.193,.492,.398,.174)]:
        sdf=unite(sdf,ell(direction*shift*span,rng.uniform(-.07,.07),h*f,span*r0,r1,h*dz))
    spine=1 if k<3 else 0
    for sign in [-1,1]:
        l=rng.uniform(.53,.927)
        x0=span*sign*rng.uniform(.55,.77)
        z0=h*l*.48
        sdf=unite(sdf,ell(x0,rng.uniform(-.12,.12),z0,rng.uniform(.348,.522),rng.uniform(.293,.51),z0+.054))
        for j in range(5+spine*3):
            a=rng.uniform(-.99,.99)
            zz=z0*(1.+a)
            xx=x0+rng.uniform(-.19,.19)
            cx=.272+rng.uniform(-.056,.143)
            sdf=unite(sdf,ell(xx,rng.uniform(-.287,.243),zz,cx,cx*rng.uniform(.723,1.28),cx*rng.uniform(.92,1.73)),.093)
    # Castellated summit and a neck through the middle of tall specimens.
    if k<=4:
        high=direction*span*rng.uniform(.26,.61)
        sdf=unite(sdf,ell(high,.12,h*.9,.355,.29,.166*h))
        sdf=unite(sdf,ell(high-.44*direction,-.17,h*.882,.495,.262,.081*h))
    for f,s,rx,rz in [(.311,.01,.289,.149),(.628,.23,.235,.135),(.784,-.304,.168,.093),(.452,-.481,.123,.083)]:
        if k>=5 and f>.52:continue
        xx=direction*span*s+rng.uniform(-.083,.076)
        zz=h*f+rng.uniform(-.072,.069)
        sx=rng.uniform(-.30,.269);sz=rng.uniform(-.16,.14)
        ry=max(.11,h*rz)
        a=(X-xx+sx*Y)/rx;b=(Z-zz+sz*Y-(X-xx)*lean)/ry
        bore=(np.sqrt(a*a+b*b)-1.)*min(rx,ry)
        sdf=-unite(-sdf,bore,.065)
    # A random band of vertical scallops runs around the outside edge. Small limestone
    # pits vary between stones and scale with the resolution of the working grid.
    grooves=field((.116,.082,.321))
    bands=np.sin(Z*32.1+.71*grooves+phase)
    sdf+=.045*grooves+.021*field((.058,.064,.092))+.015*bands
    sdf+=np.maximum(.047*field((.073,.073,.057))-.034,0.)
    sdf+=.0108*field((.032,.037,.037))
    for j in range(3):
        a=sdf.swapaxes(0,j)
        a[0]=a[-1]=.061
    regions,n=label(sdf<0.)
    pick=1+np.argmax(np.bincount(regions.reshape(-1))[1:])
    rock=binary_fill_holes(regions==pick)
    sdf=np.where(rock,-np.maximum(.00028,np.abs(sdf)),np.maximum(.00028,np.abs(sdf))).astype('f')
    # Measure hollows from the solid-angle proxy in an 18 cm neighbourhood.
    cavity=gaussian_filter(rock.astype('f'),.17/d)
    verts,faces,norms,values=marching_cubes(sdf,0.,spacing=(d,)*3,method='lewiner',allow_degenerate=False,gradient_direction='ascent')
    shade=map_coordinates(cavity,verts.T/d,order=1)
    # Relative shelter of moss from direct sun and rain. A shader adds fine colour.
    c=np.clip((shade-.21)/.522,0.,1.)
    v=(verts+origin[None,:]).astype('f');f=faces.copy().astype('i')
    # Light surface relaxation eliminates tiny slivers left by near-tangent cuts.
    edges=np.concatenate([f[:,[i,(i+1)%3]]for i in range(3)])
    n=np.maximum(1,np.bincount(edges[:,0],minlength=len(v)))
    for s in (.354,.183):
        m=np.column_stack([np.bincount(edges[:,0],weights=v[edges[:,1],i],minlength=len(v))/n for i in range(3)])
        v+=s*(m-v)
    p,q,r=(v[f[:,j]].astype(float)for j in range(3));normal=np.cross(q-p,r-p)
    volume=float((normal*p).sum()/6.)
    if volume<0:f=f[:,::-1].copy()
    codes=(edges[:,0].astype('int64')*len(v)+edges[:,1]);rev=(edges[:,1].astype('int64')*len(v)+edges[:,0])
    assert np.array_equal(np.sort(codes),np.sort(rev))and np.unique(codes).size==len(codes)
    euler=len(v)-len(edges)//2+len(f)
    assert euler<=2 and euler%2==0
    area=.5*np.linalg.norm(normal,axis=1)
    assert area.min()>1.e-10
    report=dict(vertices=len(v),triangles=len(f),height_m=round(float(v[:,2].max()),4),
              foot_m=round(float(v[:,2].min()),4),genus=1-euler//2,open_edges=0,
              smallest_face_mm2=round(float(area.min())*1.e6,4),volume_m3=round(abs(volume),4))
    return v,f,(c*255.).round().astype('uint8'),report
if __name__=='__main__':
    out=ROOT/'assets'/'Limestone.npz';spec={};store={}
    for k,d in enumerate([.032,.035,.034,.039,.038,.043,.046,.047]):
        v,f,c,report=carve(k,d)
        print(k,report,flush=True)
        spec[str(k)]=report
        store.update({f'v{k}':v,f'f{k}':f,f'c{k}':c})
    np.savez_compressed(out,**store)
    write(DOC/'limestone.json',dict(file=out.name,sha256=sha(out),specimens=spec,algorithm='Seeded signed scalar fields, Lewiner isosurface, two passes of relaxation'))
