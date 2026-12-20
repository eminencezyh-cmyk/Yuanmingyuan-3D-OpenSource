"""Four gently curved scuppers on the intermediate landings.
Profile and ornament vocabulary informed by PKU's Haiyan Tang Gutter record.
Dimensions, placement of surviving motifs and water levels are interpretive.
"""
import bpy,math,numpy as np
from math import sin,cos,pi,tau,atan2,sqrt,exp
from mathutils import Vector as V
from rainlib import Shape
from domains import Blocks
from brokenwater import Water,Z,section,unit,liquid

class Run:
    def __init__(self,side,sign):
        self.s=side;self.k=sign;self.A=8.114+sign*2.114;self.B=11.816+sign*2.114
        self.low=3.807*15./26
        self.mid=.461*pi/2
        self.S=math.hypot(self.A*cos(self.mid),self.B*sin(self.mid))
        self.a=.404*pi/2+.31/self.S;self.b=.516*pi/2-.301/self.S
        self.length=(self.b-self.a)*self.S
        self.radius=.449 if sign<0 else .488
        self.O=self.p(.49,0.,0.)
    def axis(self,f):
        a=self.a+(self.b-self.a)*f
        T=unit(np.array([self.s*self.A*cos(a),-self.B*sin(a),0.]))
        return T,np.array([-T[1],T[0],0.])
    def p(self,f,d,h):
        a=self.a+(self.b-self.a)*f
        T,N=self.axis(f)
        return np.array([self.s*(5.32+self.A*sin(a)),-26.966+self.B*cos(a),self.low])+d*N+h*Z
    def strip(self,kit,m,points,size,steps=10):
        path=[self.p(*q)for q in points];kit.cord(path,list(size),m,steps)
    def build(self,c,source,water):
        kit=Shape();steps=91 if self.k>0 else 67
        body,accent,light=[next(m for m in source.data.materials if m.name.startswith(code)) for code in ('01g','01a','01b')]
        # Symmetric stone with a low base, rolled corners, carved waist, flared rim and hollow interior.
        cross=[(.251,.535),(.31,.554),(.33,.588),(.331,.609),(.322,.618),(.308,.624),(.298,.643),(.295,.661),
               (.292,.668),(.284,.674),(.281,.682),(.281,.734),(.288,.746),(.309,.754),(.31,.766),(.303,.772),
               (.337,.781),(.354,.806),(.361,.819),(.369,.824),(.373,.848),(.37,.856),
               (.361,.859),(.355,.867),(.364,.875),(.364,.908),(.361,.915),(.343,.921),(.283,.92),
               (.28,.916),(.276,.893),(.263,.887),(.253,.845),(.243,.832),(.234,.823),(.183,.812),(.107,.806),(.0,.805)]
        # Recess the ends where they enter the round basins.
        seq=cross+[(-d,h)for d,h in reversed(cross[:-1])]
        path=section(seq,2)
        frames=np.linspace(0.,1.,steps)
        rings=[]
        for t in frames:
            te=min(t,1-t)*self.length
            row=[]
            for d,h in path:
                r=d*(1.-.031*exp(-(te/.016)**2))
                w=max(0.,min(1.,(h-.572)/.32))
                z=h-.011*w*t+.00121*w*sin(t*31.+d*11.2+self.s)
                row.append(self.p(t,r,z))
            rings.append(row)
        kit.add(rings,body,True,True)
        for sign in (-1.,1.):
            def point(f,out,z):
                return self.p(f,sign*out,z-f*.0065)
            for dep,z,rad in [( .333,.609,.0079),(.31,.758,.0056),(.365,.859,.0049),(.367,.9,.0044)]:
                kit.cord([point(t,dep,z)for t in frames],rad,light,10)
            # Nested lotus petals are fluted across the width, not repeated spheres.
            repeat=max(6,round(self.length/.081))
            for i in range(repeat):
                center=(i+.5)/repeat
                for j in (0,1):
                    if j and i==0:continue
                    rows=[]
                    for u in np.linspace(.01,.988,10):
                        f=center-.5*j/repeat+.112*sin(3.34*u)/repeat
                        width=(.416 if not j else .228)*sin(pi*u)**.755
                        height=.774+u*(.064 if not j else .042)
                        depth=.315+u*(.056 if not j else .041)
                        ring=[]
                        for k in range(14):
                            v=k*tau/14
                            yf=f+width*cos(v)/repeat
                            offset=.016*sin(v)*sin(pi*u)**.59*(1.+.133*cos(4*v))
                            ring.append(point(yf,depth+offset,height))
                        rows.append(ring)
                    kit.add(rows,accent if not j else light,True,True,sign<0)
            # Alternating S scrolls in the narrow frieze. The darker rear cut falls in the waist.
            count=max(6,round(self.length/.103))
            for i in range(count):
                Q=[];widths=[]
                for l in range(37):
                    t=l/36;theta=1.779*pi*t-.388
                    x=.50+.386*sin(theta)*(.54+.46*sin(t*pi))+.129*(t-.5)
                    z=.706+.0226*cos(pi*t)+.0041*sin(2*theta)
                    Q.append(point((i+x)/count,.283+.00384*sin(pi*t),z))
                    widths.append(.00155+.00427*(.5+.5*sin(t*pi)))
                kit.cord(Q,widths,accent,8)
            # Volutes on the base and a central bat motif, adapted to a narrow interval.
            for edge in (-1,1):
                rh=.0383;f0=.5+edge*(.5-.074/self.length)
                path=[];r=[]
                for t in np.linspace(0.,1.,63):
                    az=t*tau*1.314-.47
                    x=f0+edge*rh*(1.4-t)*cos(az)/self.length
                    path.append(point(x,.324+.017*t,.615+rh*(1.282-t)*sin(az)))
                    r.append(.0127-.0071*t+.0046*t**8)
                kit.cord(path,list(map(float,r)),accent,11)
                for k in range(3):
                    vals=[];radii=[]
                    for t in np.linspace(0.,1.,21):
                        width=.0905-.0173*k
                        x=.50+edge*(.012+width*t)/self.length
                        z=.609+.0191*sin(pi*t*1.063)-k*.0104+.0094*t
                        vals.append(point(x,.33+.00618*sin(pi*t),z));radii.append(.0076*sin(pi*t+.14)**2+.00116)
                    kit.cord(vals,radii,light,9)
            T,N=self.axis(.5);kit.sphere(point(.5,.33,.604),(.0138,.0116,.0287),accent,23,9,Z)
        o=kit.flush(c,('北'if self.s<0 else '南')+'抱梯 · '+('内'if self.k<0 else '外')+'弧槽 · 莲瓣与回纹')
        o['对照记录']='北京大学燕园文物《海晏堂引水槽》。槽长与纹样展开为复原推拟。'
        q=Water()
        # Tear-free single surface between the two reservoirs, with several millimetres of moving relief.
        shape=[(-.221,.817),(.221,.817),(.242,.832),(.248,.86)]+[(w,.882+.0082*abs(w/.249)**12)for w in np.linspace(.25,-.25,32)]+[(-.248,.86),(-.242,.832)]
        s=np.array([[self.p(f,w,h+.012*(1.-f)+.0015*sin(21*f+5*w))for w,h in shape]for f in frames])
        w=np.array(shape)[None,:,0];h=np.array(shape)[None,:,1];f=frames[:,None]
        power=.00179*np.clip((h-.86)/.019,0.,1.)
        q.wave(s,water,[(Z*power[...,None],8.7*f+4.28*w),(Z*.752*power[...,None],8.1*w+7.7*np.sin(f*3.2))],f*.62)
        q.finish(c,o.name[:7]+' · 弧槽内侧水面')
        return dict(span=round(self.length,4),vertices=len(o.data.vertices),stone=o.name)

def apply(s,new,root):
    col=new('R60 · 水法 / 平台弧形引水石槽')
    mat=liquid('弧形引水槽 · 槽内浅水',.00233,.064,.0087)
    data=[]
    for side in (-1,1):
        o=bpy.data.objects[('北'if side<0 else '南')+' · 莲瓣承水钵与槛墙卷草']
        b=Blocks(o.data);all=np.zeros(len(b.start),bool)
        for k in (-1,1):
            run=Run(side,k)
            t=(run.mid-run.a)/(run.b-run.a)
            T,N=run.axis(t)
            q=(b.centers+np.array(o.location)-run.p(t,0.,0.))@np.array([T,N,Z]).T
            mask=(np.abs(q[:,0])<.792)&(np.abs(q[:,1])<.46)&(q[:,2]>.58)&np.isin(b.length,[270,8])
            assert int(mask.sum())==39
            all|=mask
            data.append(run.build(col,o,mat))
        b.erase(all)
    return dict(replaced=4,runs=data,reference='https://fdcb.pku.edu.cn/yyww/wwxx/6b007979b7cf4d1497aea0a19117ad11.htm')
