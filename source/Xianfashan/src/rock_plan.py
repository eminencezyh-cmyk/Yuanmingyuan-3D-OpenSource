"""Ordered chains of garden stones frame the arch on the approach from the hill."""
from math import *
import numpy as np
import random
from evidence import ROOT,DOC,read,write,sha
import layout as L
def make():
    rng=random.Random(220798);ar=np.load(ROOT/'assets'/'Limestone.npz',allow_pickle=False)
    trees=read(DOC/'planting.json')['plants']
    avoid=[q['position'][:2]for q in trees if q['zone']in ('rockery','court','bank','backstage')]
    records=[]
    def place(group,sign,x,y,shape,sx,sy,sz,theta,dip,rot=.0):
        x*=sign;theta*=sign
        if abs(x)<10.5 and group=='rocks':return
        A=np.asarray([[cos(theta),-sin(theta),0.],[sin(theta),cos(theta),0.],[0.,0.,1.]])
        B=np.asarray([[1.,0.,0.],[0.,cos(rot),-sin(rot)],[0.,sin(rot),cos(rot)]])
        foot=ar['v'+str(shape)]
        pts=foot[::3]*[sx,sy,sz]@(A@B).T
        pts+=np.array([x,y,-.021-dip])
        small=pts[pts[:,2]<.57]
        assert len(small)>21
        # Test the footprint against planted trunks. Bounding boxes alone reject strongly tilted crags.
        for a,b in avoid:
            if abs(a-x)<=3.45 and abs(b-y)<=3.45:
                if ((small[:,0]-a)**2+(small[:,1]-b)**2).min()<.415**2:return
        if (np.abs(pts[:,0]).min()<9.40 and group=='rocks')or np.abs(pts[:,0]).max()>30.05:return
        if pts[:,1].min()<40. or pts[:,1].max()>90.:return
        if np.any((np.abs(pts[:,0])<14.40)&(np.abs(pts[:,1]-L.EAST)<3.05)):return
        top=pts[:,2].max()
        if top<.108:return
        assert pts[:,2].min()<-.075 and pts[:,2].max()>.072
        records.append(dict(zone=group,stone=shape,xyz=[round(x,5),round(y,5),round(-.021-dip,5)],
            euler=[round(rot,6),0.,round(theta,6)],scale=list(map(lambda a:round(a,6),(sx,sy,sz))),
            height=round(float(top),4),anchor=round(float(pts[:,2].min()),4)))
    for sign in (-1,1):
        # Broken half arcs to each side. Irregular small stones take over at the joints.
        for i in range(26):
            t=-1.305+2.61*i/25
            x=13.112+6.127*cos(t)+rng.uniform(-.669,.784)
            y=62.66+20.493*sin(t)+rng.uniform(-.719,.797)
            size=(.587+.433*cos(3.98*t)**2)*rng.uniform(.85,1.12)
            th=atan2(20.493*cos(t),-6.127*sin(t))
            large=i in (3,7,8,12,14,15,18,22)
            k=rng.randrange(0,3)if large else rng.randrange(3,6)
            place('rocks',sign,x,y,k,rng.uniform(.706,1.016)*size,rng.uniform(.926,1.332),size*(1.29 if large else .835),
                th+rng.uniform(-.491,.365),rng.uniform(.028,.241),rng.uniform(-.156,.172))
            for j in range(rng.randint(1,3)):
                a=rng.uniform(-.968,.968);r=rng.uniform(.822,1.593);s=rng.uniform(.29,.724)
                place('feet',sign,x-r*cos(a),y+r*sin(a),rng.randrange(5,8),s,s*1.279,s*rng.uniform(.562,1.027),
                      th+rng.uniform(-.91,.413),rng.uniform(.043,.18),rng.uniform(-.266,.185))
        for u in range(11):
            x=rng.uniform(21.1,25.684);y=44.18+3.661*u+rng.uniform(-.75,.762)
            k=rng.randrange(1,6);s=rng.uniform(.942,1.381)
            place('backs',sign,x,y,k,s,s*1.447,s*.959,rng.uniform(.2,2.36),.102,rng.uniform(-.082,.145))
        for u in [42.5,46.28,80.64,83.72]:
            t=rng.uniform(-.817,-.411)*(1 if u<51. else -1)
            for j in range(4):
                s=rng.uniform(.364,.823)
                place('feet',sign,11.44+j*.737+rng.uniform(-.51,.432),u+t*j+.2,6+j%2,s,s*.88,s*.611,
                      t+rng.uniform(-.48,.377),.139,rng.uniform(-.17,.132))
    return records
if __name__=='__main__':
    p=make()
    write(DOC/'rocks.json',dict(count=len(p),limestone=sha(ROOT/'assets'/'Limestone.npz'),rocks=p))
    print(len(p),max(i['height']for i in p),min(i['anchor']for i in p))
