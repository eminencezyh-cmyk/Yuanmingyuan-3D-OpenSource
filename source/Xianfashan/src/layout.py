"""Global dimensions in metres. U east, V north, Z up.
Plan measurements, interpretation and the camera are allowed to disagree. No nonuniform fit.
"""
from math import *
from pathlib import Path
import json
from functools import lru_cache
ROOT=Path(__file__).resolve().parents[1]
DATA=ROOT/'docs'
# local origin below the centre of the octagon. Preserve the common east-west sight line.
OFFSET_DSF=(0.,142.1,0.)
OFFSET_HYT=(0.,286.25,0.)
WEST_BOUND=-95.95
WEST=-61.30
FIRST=-37.15
SECOND=38.1
EAST=62.85
RIVER_W=90.95
RIVER_E=244.85
BASIN=22.525
NORTH=31.15
TOWN=254.55
BACK=284.10
EAST_BOUND=302.45
WATER_Z=-1.03
# Height keys. Items annotated as design values, independent of the archive readings in DOC.
W_GATE=dict(span=24.,axis=WEST,width=3.68,side=2.04,offset=6.92,crown=15.48,head=7.92,side_head=5.02,depth=2.96)
E_GATE=dict(span=26.84,axis=EAST,width=3.80,side=1.88,offset=7.16,crown=14.78,head=7.08,side_head=4.56,depth=2.62)
PAV=dict(base=8.,floor=8.48,flats=5.8,eaves=6.72,height=10.88,door=1.61,door_h=2.60)
DOME=PAV['floor']+PAV['height']
# D7 has six concentric discontinuous lines. Alternate opposed entrance pairs.
RINGS=(29.30,24.38,19.50,14.41,9.38,4.46)
HILLSIDE=31.00
TOP=8.0
TRACK_WIDTH=1.50
# Include the outside kerb of a 1.5 m track and 0.24 m low wall.
TRACK_R=tuple(r-1.05 for r in RINGS[:-1])
# Junctions have flat landings so adjacent quarter turns meet at a common height.
GAP=(4.02,3.45,3.24,3.07,2.87,2.34)
RAD=(0.,2.48,4.53,6.14,7.31,8.0)
CHI=.32
# Source Y. South wall dimensions are available throughout. North thickness is mostly missing.
Y_S=((11,6,None),(17,5,7),(25,6,15),(27,5.5,14),(20,6.1,16),(19,5.5,50))
Y_N=((11,6,None),(None,None,None),(25,None,16),(23,None,14),(18,None,16),(25,None,50))
# The frontal arch group is followed by five lateral wings. Spacing U reconciled with the overall plan.
FACADES=(TOWN,259.10,264.60,270.30,275.95,280.66)
FAC_IN=(12.95,10.40,8.63,6.62,4.77,3.22)
FAC_H=(9.12,7.10,6.47,5.68,4.91,4.18)
def clamp(x,a=0.,b=1.):return min(b,max(a,x))
def finish(t):
    t=clamp(t)
    return t*t*(3.-2.*t)
def xyz(u,v,z):return (-v,u,z)
def uvz(x,y,z):return (y,-x,z)
def polar(r,a,z):return (r*cos(a),r*sin(a),z)
def slope(t,edge=.11):
    # Linear climb with a short quadratic ease-in and ease-out.
    t=clamp(t);q=min(t,1.-t)
    height=q*q/(2*edge)if q<edge else q-edge*.5
    height/=1.-edge
    return height if t<.5 else 1.-height
def gap_axis(i):return (i%2)*pi/2
def open_half(i):return asin(.5*GAP[i]/RINGS[i])
def wrap(a):return (a+pi)%(2*pi)-pi
def rectfold(a):
    return abs((a+pi*.5)%pi-pi*.5)
# Plan symmetry is bilateral, including the change in grade where two paths join.
@lru_cache(maxsize=6)
def landing(i):
    r=TRACK_R[i]
    return asin(1.08/r),max(asin(1.08/r),atan(.91/RINGS[i+1]))
def grade(i,a):
    if i>=5:return TOP
    start,end=landing(i)
    t=(rectfold(a-gap_axis(i))-start)/(pi*.5-start-end)
    return RAD[i]+(RAD[i+1]-RAD[i])*slope(t)
def mound(r,a):
    if r>=HILLSIDE:return 0.
    if r<=RINGS[-1]+.14:return TOP
    if r>=RINGS[0]-.02:
        return grade(0,a)*(1.-finish((r-RINGS[0]-.16)/(HILLSIDE-RINGS[0]-.16)))
    for i,k in enumerate(TRACK_R):
        inner=RINGS[i+1]
        if r>=inner:
            local=grade(i,a);bottom=k-.92
            if r>=bottom:return local
            t=finish((bottom-r)/(bottom-inner-.18))
            return local+(grade(i+1,a)-local)*t
    return TOP
def ground(u,v):
    r=hypot(u,v)
    if r<HILLSIDE:return mound(r,atan2(v,u))
    return 0.
def path(i,a,side=0.):
    return polar(TRACK_R[i]+side,a,grade(i,a))
def crossing(i,side=0):
    a=gap_axis(i)+side*pi
    return polar(RINGS[i],a,RAD[i])
def climb(start=pi,spin=-1,n=160):
    # A continuous survey polyline. Tangent rounding for the camera is handled independently.
    for i,rad in enumerate(TRACK_R):
        a=start+spin*i*pi*.5
        r=TRACK_R[i-1]if i else HILLSIDE+.6
        for j in range(34):yield polar(r+(rad-r)*j/34.,a,RAD[i])
        count=round(n*rad/TRACK_R[0])+12
        for j in range(count+1):
            yield path(i,a+spin*j*pi*.5/count)
    a=start+spin*5*pi*.5
    for j in range(1,35):yield polar(TRACK_R[-1]+(4.28-TRACK_R[-1])*j/34.,a,TOP)
def town_placements():
    for t,table in [(1,Y_N),(-1,Y_S)]:
        for k,(length,thick,spacing)in enumerate(table):
            estimated=length is None or thick is None
            l=(length or Y_S[k][0])*CHI;w=(thick or Y_S[k][1])*CHI
            yield dict(side=t,row=k+1,u=FACADES[k],v=t*(FAC_IN[k]+l*.5),size=round(l,4),depth=round(w,4),height=FAC_H[k],
                inside=FAC_IN[k],estimated=estimated,recorded_gap_chi=spacing)
def levels():return dict(DSF=OFFSET_DSF,HYT=OFFSET_HYT,ring_radii=RINGS,paths=TRACK_R,width=TRACK_WIDTH,levels=RAD,openings=GAP,
    stage=list(town_placements()),pavilion=PAV,west_gate=W_GATE,east_gate=E_GATE,landmarks=dict(west_edge=WEST_BOUND,west=WEST,first=FIRST,center=0,second=SECOND,east=EAST,water_w=RIVER_W,water_e=RIVER_E,half_width=BASIN,water_z=WATER_Z,front=TOWN,back=BACK,east_edge=EAST_BOUND))
def audit():
    # Verify topological continuity using 4 independent paths and 3 offsets per tread.
    checks=[]
    assert all(RINGS[i]-RINGS[i+1]>4.8 for i in range(5))
    for start in [0.,pi]:
        for spin in [-1,1]:
            P=list(climb(start,spin,500));E=[abs(ground(u,v)-z)for u,v,z in P]
            pairs=list(zip(P[:-1],P[1:]))
            s=[(b[2]-a[2])/max(.0000001,dist(a[:2],b[:2]))for a,b in pairs]
            assert min(s)>-1e-7 and max(s)<.13 and max(E)<1.e-6
            checks.append(dict(start='east'if not start else'west',direction=spin,length_m=round(sum(dist(*pair)for pair in pairs),3),
              top_z=P[-1][-1],max_grade=round(max(s),5),max_ground_error=round(max(E),9),samples=len(E)))
    lateral=[]
    for i,r in enumerate(TRACK_R):
        for k in range(721):
            a=k*tau/720
            for w in [-.75,0.,.75]:
                u,v,z=path(i,a,w)
                lateral.append(abs(ground(u,v)-z))
    assert max(lateral)<1.e-6
    for i,row in enumerate(RINGS):
        assert abs(grade(i,gap_axis(i))-RAD[i])<1e-8
        if i:assert abs(grade(i-1,gap_axis(i))-RAD[i])<1e-8
    joint=[]
    for i,r in enumerate(RINGS):
        for k in range(51):
            x=(TRACK_R[i-1]if i else 31.70)*(1-k/50)+(TRACK_R[i]if i<5 else 4.28)*k/50
            for a in (gap_axis(i),gap_axis(i)+pi):
                for s in [-.75,0,.75]:
                    u=x*cos(a)-s*sin(a);v=x*sin(a)+s*cos(a)
                    joint.append(abs(ground(u,v)-RAD[i]))
    assert max(joint)<1e-6
    return dict(crossing_count=len(joint),max_joint_error=round(max(joint),9),checks=checks,width_samples=len(lateral),max_width_height_error=round(max(lateral),9))
if __name__=='__main__':
    from evidence import write
    obj=levels();obj['route_audit']=audit()
    write(DATA/'dimensions.json',obj)
    print(obj['route_audit'])