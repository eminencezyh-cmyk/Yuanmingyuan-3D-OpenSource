"""Walking cameras for the combined, metric world. Pure NumPy, no external Blender add-on."""
from pathlib import Path
from math import pi
import math,csv,json
import numpy as np
root=Path(__file__).resolve().parents[1]
FPS=24
def ease(t):
    t=np.clip(t,0.,1.)
    return t**3*(10.+t*(-15+6*t))
def smooth(a,s):
    x=np.arange(-4*math.ceil(s),4*math.ceil(s)+1)
    f=np.exp(-.5*(x/s)**2);f/=f.sum()
    return np.convolve(np.pad(a,len(f)//2,mode='edge'),f,mode='valid')
def unwrap(q):return np.unwrap(q)
def paths():
    with (root/'docs'/'link_route.csv').open(encoding='utf-8-sig')as f:table=list(csv.reader(f))[1:]
    return {key:np.array([[float(r[5]),float(r[6])]for r in table if r[0]==key])for key in ('北','南')}
def line(key,P):
    # Coordinates X south, Y east in the west court origin.
    keep=np.r_[True,np.hypot(*np.diff(P,axis=0).T)>.002]
    P=P[keep];s=np.r_[0.,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
    grid=np.linspace(0,s[-1],int(s[-1]/.035)+1)
    stride=grid[1];u=np.interp(grid,s,P[:,0]);v=np.interp(grid,s,P[:,1])
    # A lighter smoothing is used at the median where the path is constrained on two sides.
    t=ease((v-78.)/5.)*ease((100.-v)/7.)
    U=[(1-t)*smooth(a,.459/stride)+t*smooth(a,.211/stride)for a in (u,v)]
    for i,a in enumerate(U):
        a[:30]=u[:30]if i==0 else v[:30];a[-30:]=u[-30:]if i==0 else v[-30:]
    u,v=U
    # The weeping crowns of the first and last garden roundels overhang the
    # measured centreline. Follow the outer part of the same stone ring.
    for centre in (17.83,73.61):
        x0=(-20.3 if key=='北' else 20.3)
        r=np.hypot(u-x0,v-centre)
        taper=ease((5.971-r)/1.962)
        move=.342*taper/np.maximum(2.,r)
        u+=(u-x0)*move;v+=(v-centre)*move
    d=np.hypot(np.gradient(u),np.gradient(v))
    yaw=smooth(unwrap(np.arctan2(np.gradient(u),np.gradient(v))),1.12/stride)
    h=np.gradient(yaw)
    dt=np.hypot(d/1.694,h/math.radians(24.1))
    dt=np.maximum(.018,smooth(dt,.679/stride))
    time=np.cumsum(dt)-dt[0]
    return time,u,v,yaw
def frames(key,C,duration):
    section=duration-14
    t=np.arange(round(duration*FPS))/FPS
    sec,u,v,yaw=C
    j=np.minimum(section,np.maximum(t-4.8,0))
    # A cosine departure and a matched braking ramp, both of length 1.39 s.
    L=1.39;w=section-L
    def start(v):return v/2-L/(2*pi)*np.sin(pi*v/L)
    j=np.where(j<L,start(j),np.where(j>section-L,w-start(section-j),j-L/2))
    j=j/w*sec[-1]
    x=np.interp(j,sec,u);y=np.interp(j,sec,v)
    base=np.interp(j,sec,yaw)
    base=smooth(base,.54*FPS)
    # Start by looking at Haiyantang, turn towards the chosen gallery, then look back at the stag.
    base*=ease((t-.127)/4.913)
    a=ease((t-(duration-9.43))/8.791)
    q1=base[-1]+(pi if key=='北'else-pi)
    base=base*(1-a)+q1*a
    speed=np.hypot(np.gradient(x),np.gradient(y))*FPS
    travelled=np.r_[0,np.cumsum(np.hypot(np.diff(x),np.diff(y)))]
    s=np.clip(speed/1.26,0,1)
    eye=1.655+.0095*s*np.sin(2*pi*travelled/.843)
    tilt=math.radians(-3.5)+.0091*np.sin(travelled*.206)*s+math.radians(7.65)*(1.-ease(t/4.2))+math.radians(9.64)*a
    return np.column_stack((t,x,y,eye,base,tilt,travelled,speed))
def make():
    c={key:line(key,v)for key,v in paths().items()}
    dur=math.ceil(max(q[0][-1]for q in c.values())+15.)
    return {key:frames(key,v,dur)for key,v in c.items()}
def report(items):
    data={}
    for name,x in items.items():
        anf=np.degrees(np.gradient(x[:,4])*FPS)
        data[name]=dict(frames=len(x),seconds=len(x)/FPS,metres=x[-1,6],speed=float(x[:,7].max()),
          degrees_s=float(np.max(np.abs(anf))),avg_m_s=float(np.mean(x[:,7])))
    return data
if __name__=='__main__':
    items=make()
    print(json.dumps(report(items),ensure_ascii=False,indent=2))
