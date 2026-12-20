"""A single five-part moving shot in metric plan coordinates.
Rows are times, optical centres (u east, v north, h), target, focal length and f-stop.
Only the knots use targets. Interpolate the resulting pan, tilt and focus alongside position.
"""
import numpy as np, math
from pathlib import Path
N=1440;RATE=24
CUES=[(1,'01　观水法 · 越屏望北'),(289,'02　过蚌冠 · 远瀛观'),(601,'03　狮面与群兽'),(913,'04　围池望西塔'),(1201,'05　双塔与中轴'),(1440,'终景 · 大水法')]
root=Path(__file__).resolve().parents[1]
def stations():
    knots=[
    (0,  0,-48.32,13.78,    0,7.8,5.02,      19.38,9.6),
    (2.7,0,-42.66,12.47,    0,9.6,5.17,      20.81,9.0),
    (5.4,0,-33.26,10.51,    0,11.7,5.25,     22.58,8.87),
    (7.3,0,-25.376,8.82,    0,12.4,5.42,     23.624,8.32),
    (9.3,0,-16.921,7.126,   0,14.3,5.472,    25.189,8.1),
    (11.5,0,-7.16,6.183,    0,16.06,5.72,    27.11,8.08),
    (13.25,-.797,.622,6.66, -.09,21.161,6.287,28.724,8.13),
    (15.51,-3.29,9.458,8.1, -.29,26.452,8.018,29.43,8.75),
    (17.63,-5.023,16.598,10.19, -.92,37.95,10.98,28.32,9.11),
    (19.35,-4.292,22.432,11.95, -.728,37.813,11.76,27.615,10.8),
    (20.98,-2.092,26.409,11.57, -.61,38.8,11.67,28.51,10.27),
    (22.08,-.178,26.569,11.32, .372,38.23,11.07,29.293,9.465),
    (23.349,1.713,23.697,11.936, .552,37.987,10.209,27.836,11.68),
    (25.01,1.023,18.54,10.371,  .022,23.681,8.086,24.721,12.14),
    (26.7,-3.638,12.604,7.044,-3.176,21.46,4.172,25.47,10.048),
    (28.619,-9.456,5.293,3.342,-9.557,12.032,1.898,27.29,8.64),
    (29.753,-9.334,3.629,2.194,-8.621,11.72,1.574,29.08,8.02),
    (31.31,-5.693,3.612,1.398,-5.213,9.762,1.269,26.78,7.942),
    (32.722,-2.696,4.23,1.51,-1.929,9.28,1.393,25.127,7.837),
    (34.134,.308,5.073,2.129,.075,11.142,2.015,31.092,7.569),
    (35.546,3.597,4.244,1.48,3.301,9.187,1.254,25.481,7.332),
    (36.595,5.953,3.593,1.419,5.801,9.618,1.281,26.887,7.936),
    (38.574,10.131,4.533,1.898,9.631,11.77,1.663,30.012,7.861),
    (40.628,13.875,5.299,3.47,8.126,11.793,2.004,27.822,8.05),
    (42.423,16.76,5.466,5.11,.224,11.342,2.624,24.296,9.39),
    (44.382,18.017,8.361,6.381,-26.519,1.149,5.587,22.42,9.43),
    (45.974,17.593,9.577,7.013,-27.141,-2.147,4.291,21.134,8.44),
    (47.636,15.689,8.813,7.248,-.629,12.01,3.67,21.967,9.269),
    (49.264,12.168,5.236,7.171,-.219,14.071,4.302,23.516,9.615),
    (50.935,7.983,-.738,6.736, .141,15.587,5.412,25.721,9.2),
    (52.441,4.563,-7.612,6.532,.477,16.37,5.309,26.226,9.03),
    (54.19,1.131,-17.431,7.694,0,13.38,4.189,24.048,9.52),
    (55.581,0,-26.02,10.665, 0,12.402,4.013,21.723,9.291),
    (57.411,0,-37.832,15.312,0,9.587,4.25,19.856,9.69),
    (58.935,0,-45.519,18.947,0,5.017,4.57,18.656,10.09),
    (60,0,-47.336,19.916,0,3.681,4.616,18.392,10.13)]
    out=[]
    for t,u,v,z,uu,vv,zz,lens,ap in knots:
        dx,dy,dz=uu-u,vv-v,zz-z
        yaw=math.degrees(math.atan2(dx,dy))-90.
        tilt=math.degrees(math.atan2(dz,math.hypot(dx,dy)))
        out.append([t,-v,u,z,yaw,tilt,lens,math.hypot(dx,dy,dz),ap])
    return np.array(out,dtype='f8')
def spline(ctrl,t):
    # C2 cubic, clamped at the dolly ends. Each coordinate has a shared time parameter.
    x=ctrl[:,0];y=ctrl[:,1:];h=np.diff(x)
    n=len(x);A=np.zeros((n,n));b=np.zeros(y.shape);grad=np.diff(y,axis=0)/h[:,None]
    for i in range(1,n-1):
        A[i,i-1:i+2]=(h[i-1],2*(h[i-1]+h[i]),h[i])
        b[i]=6*(grad[i]-grad[i-1])
    A[0,:2]=h[0]*np.array([2,1]);A[-1,-2:]=h[-1]*np.array([1,2])
    b[0]=6*(grad[0]-np.array([-1.546,0,-.316,0,-.028,.406,-1.444,0]))
    b[-1]=-6*grad[-1]
    d=np.linalg.solve(A,b)
    j=np.clip(np.searchsorted(x,t)-1,0,n-2)
    z=(t-x[j])/h[j]
    a=(1-z)[:,None];b=z[:,None]
    f=a*y[j]+b*y[j+1]+((a**3-a)*d[j]+(b**3-b)*d[j+1])*(h[j,None]**2/6)
    return f
def trajectory():
    t=np.arange(N)/RATE
    ctrl=stations()
    f=spline(ctrl,t)
    # Gently damp steering near the two changes in viewing distance, without freezing the path.
    for i in range(f.shape[1]):
        extent=.155 if i<=2 else .252
        k=np.arange(-19,20)/RATE
        w=np.exp(-k*k/(2*extent**2));w/=w.sum()
        a=np.pad(f[:,i],19,'edge');f[:,i]=np.convolve(a,w,'valid')
    f[:,6]=np.maximum(f[:,6],1.983)
    f[:233,1]=0;f[:233,3]=-90.
    for i in range(233,278):
        j=(i-233)/45;j=j*j*(3-2*j)
        f[i,3]=-90+(90+f[i,3])*j;f[i,1]*=j
    for i in range(1314,N):
        j=max(0.,1.-(i-1314)/42);j=j*j*(3.-2*j)
        f[i,1]*=j;f[i,3]=-90+(90+f[i,3])*j
    return headroom(f)
def headroom(f):
    # Shot two passes from a view of the whole palace to a closer view of the central window and grape columns.
    # Correct only gaze and focal length. The dolly spline is unchanged.
    guide=np.array([
        (265,0.,1.),(286,.02,.991),(318,.93,.934),(345,2.02,.895),
        (366,2.2,.878),(396,1.63,.869),(421,.61,.868),(444,.12,.833),
        (461,-.57,.805),(487,-1.81,.706),(508,-1.87,.642),(524,.372,.632),
        (536,1.51,.648),(554,1.978,.710),(565,1.001,.779),(580,.341,.886),
        (599,.05,.956),(621,0.,1.),(1344,0.,1.),(1390,-.16,.99),(1437,-.68,.98),(1441,-.68,.98)
    ])
    x=np.arange(len(f))+1
    for k,j in [(1,4),(2,5)]:
        y=np.interp(x,guide[:,0],guide[:,k])
        w=np.exp(-.5*(np.arange(-31,32)/9.1)**2);w/=w.sum()
        delta=np.convolve(np.pad(y,31,mode='edge'),w,'valid')
        if j==5:f[:,j]*=delta
        else:f[:,j]+=delta
    # Keep the nearer west finial until the lens closes on the central round window.
    crown=np.exp(-.5*((x-467.)/24.5)**2)
    f[:,4]+=1.769*crown;f[:,5]*=1.-.021*crown
    return f

def write(path):
    data=trajectory()
    np.savetxt(path,np.c_[np.arange(1,N+1),np.arange(N)/RATE,data],header='frame,seconds,x,y,z,pan,tilt,lens,focus,aperture',fmt='%.7f',comments='',delimiter=',')
    return data
if __name__=='__main__':
    x=write(root/'docs'/'camera.csv');v=np.gradient(x,1./RATE,axis=0);w=np.gradient(v,1./RATE,axis=0)
    for name,sig in [('speed',v[:,:3]),('turn',v[:,3:5]),('accel',w[:,:3]),('angular accel',w[:,3:5])]:
        n=np.linalg.norm(sig,axis=1)
        print(name,round(n.mean(),3),round(n.max(),3),n.argmax()+1)
