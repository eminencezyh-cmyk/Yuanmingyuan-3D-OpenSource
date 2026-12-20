"""Hunt fountain. Plan registration and cast-in outlets, in metres.

The pedestal marks come from figure 5 of Zhu et al., Urbanism and
Architecture 2024.15. The central stag faces south (+X). Side spouts
converge on different parts of the body and are mirrored east and west.
"""
from math import sin,cos,atan2,radians,dist,sqrt,tan

# Footing height is the load-bearing stone above the water, not the pool floor.
STAG=(-11.25,0.,.460)
# X, |Y|, seat, scale, neck rise, pitch, target x relative to stag, target z
PAIRS=(
    (-12.65,3.22,.445,.958,.031,18.4,-.483,1.865),
    (-12.16,6.62,.495,1.01,-.021,23.8,-.173,1.73),
    (-10.62,4.59,.405,.986,.045,19.8,.105,1.879),
    (-8.60,2.34,.430,1.018,-.026,18.3,.492,1.815),
    (-7.94,5.60,.465,1.044,.005,22.5,.336,1.693),
    (-11.85,9.94,.485,1.15,.031,27.2,.037,1.955),
)
# Four different terminal branches to a side, ordered brow to beam.
TINES=((.969,.14,2.593),(.714,.365,2.815),(.526,.73,2.918),(.264,.55,3.035))
TIPS=((.31,.298,1),(.135,.225,1),(-.136,.313,1),(-.311,.225,1))
def stations():
    yield dict(index=1,id="D01",name="梅花公鹿",origin=STAG,kind="stag",yaw=0.,scale=1.)
    for i in range(2,14):
        side=-1 if i in (2,3,4,5,6,12) else 1
        k=(i-2)%5 if i<12 else 5
        x,y,z,s,rise,pitch,tx,tz=PAIRS[k]
        big=k==5
        target=(STAG[0]+tx,side*.195,tz)
        yaw=atan2(target[1]-side*y,target[0]-x)
        base=(x,side*y,z)
        name=("西" if side<0 else "东") + ("端卷尾铜兽" if big else ("北内","北外","中列","南内","南外")[k]+"猎犬")
        headpivot=(.589 if not big else .584,0.,1.155+rise)
        yield dict(index=i,id="D%02d"%i,name=name,origin=base,kind='hound' if not big else 'sea',
                   yaw=yaw,scale=s,k=k,side=side,headpivot=headpivot,pitch=radians(pitch),target=target)
def world(station,p):
    x,y,z=station['origin'];a=station['yaw'];s=station['scale'];u,v,w=p
    return [float(x+s*(cos(a)*u-sin(a)*v)),float(y+s*(sin(a)*u+cos(a)*v)),float(z+s*w)]
def mouths(station):
    if station['kind']=='stag':
        return [(x,side*y,z) for side in (-1,1) for x,y,z in TINES]
    a=station['pitch'];hx,hy,hz=station['headpivot']
    u=.322 if station['kind']=='hound' else .338
    v=-.041
    return [(hx+u*cos(a)-v*sin(a),hy,hz+u*sin(a)+v*cos(a))]
def card(station):
    return dict(id=station['id'],name=station['name'],base=list(station['origin']),
                jets=[world(station,p) for p in mouths(station)])
def estimate(station):
    """One possible ballistic fit. Final impact points use mesh intersections."""
    marks=card(station)
    if station["kind"]=="stag":
        marks['axes']=[[x,sg*y,z] for sg in (-1,1) for x,y,z in TIPS]
    else:
        p=marks['jets'][0];q=station['target']
        d=dist(p[:2],q[:2]);a=station['pitch']
        t=sqrt(2*(tan(a)*d-(q[2]-p[2]))/9.80665)
        marks.update(aim=list(q),range=d,pitch=a,duration=t,
                     velocity=[(q[i]-p[i])/t for i in (0,1)]+[tan(a)*d/t])
    return marks
