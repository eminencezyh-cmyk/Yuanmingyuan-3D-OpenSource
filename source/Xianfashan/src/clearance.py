"""Shape a planting envelope without clipping branches at the edge of the paths.
This offline step uses the actual nursery co-ordinates, then writes the placement table used by Blender.
"""
import json,math,os
from math import sin,cos,pi,hypot
import numpy as np
from evidence import ROOT,DOC,read,write
import layout as L
def grade(i,x,y):
    a=np.arctan2(-x,y)
    m,n=L.landing(i)
    position=np.abs((a-L.gap_axis(i)+pi*.5)%pi-pi*.5)
    t=np.clip((position-m)/(pi*.5-m-n),0.,1.);q=np.minimum(t,1.-t)
    p=np.where(q<.11,q*q/.22,q-.055)/.89
    return L.RAD[i]+(L.RAD[i+1]-L.RAD[i])*np.where(t<.5,p,1-p)
def plan(rows):
    cache={};changed=[];ng=0;occluded=[]
    for k,row in enumerate(rows):
        if row['zone']!='hill':continue
        x,y,z=row['position'];name=row['template']
        w,d,h=row['scale'];a=row['rotation'];dist=hypot(x,y)
        if name not in cache:
            with np.load(ROOT/'assets'/'nursery'/(name+'.npz'),allow_pickle=False)as mesh:cache[name]=mesh['co']
        v=cache[name];xp=v[:,0]*(cos(a)*w)-v[:,1]*(sin(a)*d)
        yp=v[:,0]*(sin(a)*w)+v[:,1]*(cos(a)*d)
        H=v[:,2]*h+z
        # The 1.50 m passage includes an additional margin for wind deflection and sloping paving.
        half=.80
        lo=2.253
        def collisions(f):
            X=x+xp*f;Y=y+yp*f;R=np.hypot(X,Y)
            for i,edge in enumerate(L.TRACK_R):
                if abs(edge-dist)>3.71:continue
                idx=np.where((abs(R-edge)<half)&(H>L.RAD[i]-.125)&(H<L.RAD[i+1]+lo))[0]
                if len(idx):
                    G=grade(i,X[idx],Y[idx])
                    if np.any((H[idx]>G-.066)&(H[idx]<G+lo)):return True
            for i in range(1,6):
                start=L.TRACK_R[i-1]
                stop=L.TRACK_R[i]if i!=5 else 4.28
                if dist<stop-3.1 or dist>start+3.1:continue
                t=X if i%2==0 else Y
                if np.any((R<start+.03)&(R>stop-.02)&(abs(t)<half)&(H>L.RAD[i]-.067)&(H<L.RAD[i]+lo)):
                    return True
            return False
        ng+=len(v)
        if not collisions(1.):continue
        high=1.
        low=.271
        assert not collisions(low),(k,name,dist)
        for j in range(7):
            r=.5*(high+low)
            if collisions(r):high=r
            else:low=r
        factor=low-.006
        assert not collisions(factor)
        row['scale']=[round(w*factor,5),round(d*factor,5),h]
        row['pruned']=round(factor,5)
        changed.append([k+1,name,round(factor,4)])
    return dict(adjusted=len(changed),samples=ng,rows=changed,passage_m=1.5,margin_m=.05,headroom_m=2.253,
            description='Individual crown widths adjusted at placement. Height and tilt preserved. Test all vertices of the hillside collection over the modelled route centreline, margins and level changes.')
if __name__=='__main__':
    q=plan(read(DOC/'planting.json')['plants'])
    print(q['adjusted'],q['samples'],q['rows'][:35])
