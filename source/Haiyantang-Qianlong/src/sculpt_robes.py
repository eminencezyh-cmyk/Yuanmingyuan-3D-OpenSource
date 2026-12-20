"""Human stone portions of the zodiac fountain. Postures after related
Qianlong hardstone carvings. Study axes and units follow sculpt_core.
"""
from sculpt_core import *
poses={
 '鼠':(+1,421, 12,   5,  .2),
 '牛':( 0,  0,-14,  -6, 1.2),
 '虎':(-1,372, -7, -31, 2.6),
 '兔':(+1,407, 18,  -3, 3.9),
 '龙':(+1,359,  6,  15, 4.5),
 '蛇':( 0,  0, -6,  25, 5.6),
 '马':(-1,327,-12,  20, 6.1),
 '羊':( 0,  0, 13,  -9, 7.5),
 '猴':(-1,435,-16,  16, 8.2),
 '鸡':( 0,  0,  3,  17, 9.6),
 '狗':( 0,  0, 11,  31,10.4),
 '猪':(+1,318, -5, -19,11.2)}
tokens={'鼠':'持卷','牛':'执拂','虎':'提篮','兔':'展扇','龙':'托珠','蛇':'拱袖',
        '马':'执缰','羊':'执笏','猴':'执杖','鸡':'捧太极','狗':'拱手','猪':'举笏'}
clasp={'蛇','狗'}
def cycle(path,rr,m,n=6):
    g.line([p(v) for v in path+[path[0]]],rr*.001,m,n)
def rim(rows,m,flip=False):band(rows,m,caps=False,flip=flip)
def norm(v):return V(v).normalized()
def sculpt_trim(path,target,ww,hh,m,sub=2,ridges=()):
    q=cardinal(path,sub)
    if type(target[0]) in (int,float):ns=[V(target)]*len(q)
    else:ns=cardinal(target,sub)
    width=cardinal(ww,sub) if type(ww) in (tuple,list) else [ww]*len(q)
    height=cardinal(hh,sub) if type(hh) in (tuple,list) else [hh]*len(q)
    rows=[];edges=[[] for r in ridges]
    for i,c in enumerate(q):
        l=norm(q[min(i+1,len(q)-1)]-q[max(i-1,0)])
        u=norm(ns[i].cross(l));v=l.cross(u)
        w=width[i];h=height[i]
        sections=[(-1,-.64),(-1,.03),(-.94,.58),(-.81,.77),(-.39,.94),(.35,1.02),
                  (.84,.86),(.974,.68),(1.,.1),(1.,-.84),(.24,-.91),(-.3,-.92)]
        rows.append([c+u*(x*w)+v*(z*h) for x,z in sections])
        for j,r in enumerate(ridges):edges[j].append(c+u*(r*w)+v*((1-.22*abs(r))*h))
    band(rows,m,flip=True)
    for i,arr in enumerate(edges):spline(arr,1.61 if i else 2.18,cream if i==0 else stone,5,1)

class Mantle:
    def __init__(self,name):
        self.name=name;self.lift,self.knee,self.bias,self.e,self.seed=poses[name]
        self.legshape={}
        self.curves=[V(row) for row in [
         # z, half-width, centre forward, depth
          (0,241,-42,219),(2,281,-42,242),(17,296,-47,249),(51,300,-53,243),
          (113,289,-53,237),(174,277,-51,235),(222,251,-49,235),
          (266,231,-40,229),(305,219,-32,222),(344,210,-32,219),
          (373,212,-32,221),(415,220,-38,229),(450,226,-35,229),
          (516,224,-30,224),(578,231,-28,213),(627,239,-24,201),
          (673,235,-23,184),(712,209,-23,162),(742,164,-25,140),
          (759,133,-28,133),(764,115,-29,119),(765,91,-27,86)]]
    def profile(self,z):
        k=next((k for k in range(1,len(self.curves)) if self.curves[k].x>=z),len(self.curves)-1)
        a,b=self.curves[k-1].x,self.curves[k].x
        return at(self.curves,((k-1)+ramp((z-a)/(b-a)))/(len(self.curves)-1))
    def skin(self,row,a):
        z,w,y,d=row
        c,s=cos(a),sin(a)
        k=self.seed
        bottom=bell(z-39,199)
        shift=self.bias*sin(z/773*pi)
        theta=a+.21*sin(z*.0065+k*.18)+.25*bottom*sin(3*a+k)
        gathered=(7.1*cos(8*theta-.4*k)+4.2*sin(13*theta+.21*k)+2.73*cos(18*theta+.3))*bell(z-174,345)
        fan=(4*cos(11*a-.002*z+k)+6.9*cos(7*a+.0024*z-k))*max(0.,-s)*bell(z-567,189)
        fall=z-342+19*sin(3*a+1.5)+30*s+14*c+5*cos(self.seed)
        waist=(12.1*bell(fall-21,14)-10.*bell(fall-42,10.4)+10*bell(fall-62,17)
               +7*bell(fall+33,17)-5.4*bell(fall+6,12))
        chest=(z-489+105*c-48*(1-s)+18*sin(2.5*a+k*.2))
        soft=(12*bell(chest,16)+9*bell(chest-49,21)-8*bell(chest-22,11))*max(s,0.)
        back=z-431-92*c+57*s+11*sin(a*2-k)
        soft+=(10*bell(back+28,19)-7.*bell(back,12)+8.*bell(back-16,15))*max(-s,0.)*.87
        bunch=z-360-39*s+22*c+4*sin(4.*a+k)
        soft+=(12.9*bell(bunch+61,16)-8*bell(bunch+33,14)+10.1*bell(bunch+18,13))*bell(z-365,112)
        arm=(8.6*sin(a*14-z*.017+k)+7.9*cos(a*8+z*.009))*bell(z-548,158)*abs(c)**3
        shade=gathered+fan+waist+soft+arm
        y+=self.lift*c*bell(z-226,181)*9
        return V((shift+c*(w+shade),y+s*(d+shade),z))
    def front(self,x,z):
        row=self.profile(z)
        a=math.acos(max(-.992,min(.992,(x-self.bias*sin(z/773*pi))/row[1])))
        return self.skin(row,a)
    def normal(self,x,z):return norm((self.front(x,z+2)-self.front(x,z-2)).cross(self.front(x+2,z)-self.front(x-2,z)))
    def torso(self):
        rows=[]
        for row in cardinal(self.curves,3):
            if row.x<0:row.x=.1
            rows.append([self.skin(row,tau*i/74) for i in range(74)])
        band(rows,marble)
        def girdle(a,z):
            z=z+13*cos(a+.36)+14*sin(2*a+.42+self.seed*.1)+4*cos(self.seed)
            return self.skin(self.profile(z),a)+V((cos(a),sin(a),0))*5.65
        loops=[[girdle(tau*i/64,z)+V((cos(tau*i/64),sin(tau*i/64),0))*dr for i in range(64)]
                  for z,dr in [(311,-17),(310,-4),(314,2),(321,4),(332,3),(342,6),(349,4),(352,-6),(353,-15)]]
        rim(loops,stone);cycle(loops[3],2.3,cream)
        def neck(a,r,z):
            c,s=cos(a),sin(a)
            return V((r*c,-19+(r-3)*s,z-max(s,0.)**5*36+3.5*cos(a+.53)))
        loops=[[neck(tau*i/64,r,z) for i in range(64)] for r,z in [
            (156,697),(172,710),(174,730),(165,745),(157,758),(151,766),
            (143,773),(135,776),(129,775),(124,772),(114,768),(95,761),(69,745),(58,730)]]
        band(loops,marble)
        for i,rr in [(3,4.2),(5,2.1),(7,3.5)]:cycle(loops[i],rr,stone if i!=5 else cream)
        for sign,outer in [(-1,False),(1,True)]:
            controls=[(133,750),(114,718),(85,676),(49,636),(14,599),(-26,560),
                      (-72,520),(-114,472),(-149,426),(-167,386),(-162,337)]
            if not outer:controls=controls[:5]+[(-6,578),(-14,569)]
            center=cardinal([(a*sign,0,b) for a,b in controls],2)
            P=[];N=[];w=[]
            for i,v in enumerate(center):
                t=i/(len(center)-1)
                c=self.front(v.x,v.z)
                nn=self.normal(v.x,v.z)
                extra=(9.7*bell(t-.418,.134)-2.64-9.8*bell(t-1.,.11)) if outer else -2.8-6.2*bell(t-1.,.16)
                P.append(c+nn*extra);N.append(nn)
                w.append((28.5 if outer else 24)*(1-.36*ramp((t-.78)*4.)-.28*bell(t,.087)))
            sculpt_trim(P,N,w,13.8 if outer else 10.3,marble,2,(-.71,.75))
        for k in range(2):
            P=[];N=[]
            for v in cardinal([(91,0,711),(56,0,657),(1,0,590),(-55,0,523),(-99,0,464),(-133,0,413)],2):
                q=self.front(v.x-19-k*17,v.z-22-14*k);P.append(q);N.append(self.normal(v.x-19-k*17,v.z-22-14*k))
            carved(P,[.63]+[6.-1.1*k]*(len(P)-2)+[.37],[.62]+[4.51]*(len(P)-2)+[.6],N,marble,6,2)


    def raised(self,sgn):
        """The lifted leg under its outer robe, turn-shoe and edge of sole."""
        h=self.knee
        def shoe(a,f,side,top,s):
            c,d=cos(a),sin(a)
            x=207+side*c
            y=f+d*(127+4*s)
            z=top+max(d,0.)**5*(15*s)+c*3*s
            return V((x*sgn,y,z))
        loops=[[shoe(tau*i/36,*row) for i in range(36)] for row in [
            (267,70,0,0),(270,76,1,0),(273,81,7,.24),(276,82,15,.36),(276,79,23,.46),
            (278,74,26,.53),(281,72,38,.61),(278,69,52,.72),(261,60,69,.87),
            (238,52,89,.97),(215,43,103,.99),(209,27,108,1.)]]
        band(loops,stone,flip=sgn<0)
        cycle(loops[4],3.4,cream);cycle(loops[6],2,marble)
        for i in (-1,1):
            spline([(sgn*207,398,51),(sgn*207+i*17,390,63),
                    (sgn*207+i*25,365,71),(sgn*207+i*42,329,73)], [1.4,2.5,3.4,.78],cream,6)
        curves=[V(row) for row in [(0,181,-21,115),(4,194,12,118),(23,211,48,131),
          (39,222,64,133),(62,215,72,131),(87,215,66,119),
          (110,214,52,116),(145,216,44,117),(173,216,41,121),
          (.6*h,217,54,123),(.75*h,219,85,119),(.87*h,218,107,109),
          (.95*h,219,157,90),(.99*h,217,189,55),(h,216,207,8)]]
        def cloth(row,a):
            z,x,back,w=row;c,s=cos(a),sin(a)
            front=324-25*bell(z-h,58)+14*bell(z-72,29)
            front=mix(front,220.,ramp((z/h-.926)*11.)**1.6)
            if z>h-.5:front=224
            sag=bell(z-h*.57,h*.48)
            folds=10.7*cos(6*a+.004*z+.36*self.seed)*sag+4.1*cos(11*a-.006*z)
            roll=z-76-30*s+13*sin(2.0*a+1.8)+4.4*sin(self.seed)
            hem=-9.9*bell(roll-12,11)+10.*bell(roll+7,17)+8*bell(roll-46,17)-7.7*bell(roll-32,12)
            wrinkle=z-122+36*cos(a)+23*sin(a)-32*cos(2*a+.64)
            bias=(10.6*bell(wrinkle,18)-6.4*bell(wrinkle-22,13)+6*bell(wrinkle-49,22))
            stret=(7.6*cos(5*a+z*.011)+6.4*sin(4*a-z*.009+1.4))*bell(z-h*.707,h*.28)
            folds=(folds+hem+bias+stret)*min(1.,w/65.)
            return V(((x+(w+folds)*c-6*s)*sgn,(front+back)*.5+((front-back)*.5+folds)*s,max(0,z)))
        rings=[[cloth(row,tau*i/39) for i in range(39)] for row in cardinal(curves,3)]
        band(rings,marble,flip=sgn<0)
        self.keep(rings,sgn)
        for j in range(3):
            P=[];N=[]
            for i,row in enumerate(cardinal(curves[4:-2],2)):
                t=i/((len(curves[4:-2])-1)*2)
                a=.89+j*.22-.56*sin(t*2.96)-.28*t
                q=cloth(row,a)
                ns=norm((sgn*cos(a),sin(a),.35*t))
                P.append(q-ns*1.63);N.append(ns)
            w=[.37]+[(12.4 if j==0 else 5.3)]*(len(P)-2)+[.48]
            carved(P,w,[k*.42 for k in w],N,stone if j==0 else marble,8,2)
    def lowleg(self,sgn,upper):
        """Curved shin tucking under the body, leg section at arbitrary X."""
        crossing=not self.lift
        lift=63 if upper and crossing else 0
        curves=[V(row) for row in [
            (-262,108,44,18),(-224,132,59,54),(-189,161,69,66),
            (-143,194,73,75),(-96,213,70,80),(-42,218,73,84),(36,224,77,87),
            (114,232,84,93),(178,231,91,104),(236,218,108,120),
            (278,193,113,119),(317,170,109,106),(346,158,111,81),
            (365,150,116,53),(372,149,117,15)]]
        def cloth(row,a):
            x,f,z,r=row;c,s=cos(a),sin(a);t=(x+270)/645
            f+=59*bell(x-28,184) if crossing else 25*bell(x-10,166)
            z+=lift*bell(x-32,176)+(13 if upper else 0)*bell(x-180,74)
            r*=1.+.095*bell(x-263,94)
            bank=a+.55*sin(t*4.)-.21*sin(t*7.)+.09*sin(self.seed)
            waves=5.2*sin(bank*6)+2.6*cos(bank*10+.18*self.seed)+2.7*cos(15*a-3*t)
            roll=x-28+94*s+13*cos(2*a)+55*upper+9*sin(self.seed)
            wrap=-8.8*bell(roll+18,12)+11*bell(roll-4,22)+8.2*bell(roll-59,19)-6.7*bell(roll-39,14)
            gather=x-162+51*s-33*c+16*sin(2*a-1.1)
            waves+=(9.4*bell(gather,21)-5.9*bell(gather-28,15)+8.4*bell(gather-51,20))
            folds=(waves+wrap)*min(1.,r/71.)
            z=max(0,z+(r+folds)*s)
            f+=((1.31*r+folds)*c)
            return V((x*sgn,f,z))
        rings=[[cloth(row,tau*i/35) for i in range(35)] for row in cardinal(curves,3)]
        band(rings,marble,flip=sgn<0)
        self.keep(rings,sgn)
        for j in range(3 if upper else 2):
            vs=cardinal(curves[5:-1] if upper else curves[4:-2],2)
            P=[];N=[]
            for i,row in enumerate(vs):
                t=i/(len(vs)-1)
                a=1.01+.26*j-.97*sin(t*2.6)+.64*t*t
                q=cloth(row,a);nn=norm((sgn*.7*t**3,cos(a),sin(a)))
                P.append(q-nn*1.05);N.append(nn)
            w=[.91]+[5.4 if j==0 else 3.79]*(len(vs)-2)+[.4]
            carved(P,w,[k*.92 for k in w],N,marble,7,2)
    def keep(self,rings,s):
        # Surface sampled for the contact points of the thumb and fingertips.
        m=len(rings[0])
        self.legshape[s]=BVHTree.FromPolygons([q for r in rings for q in r],
            [(a,i*m+(j+1)%m,(i+1)*m+(j+1)%m,a+m) for i in range(len(rings)-1)
             for j in range(m) for a in [i*m+j]])
    def legs(self):
        if self.lift:
            self.raised(self.lift);self.lowleg(-self.lift,True)
        else:
            side=1 if self.bias>0 else -1
            self.lowleg(side,True);self.lowleg(-side,False)


    def sleeve(self,sgn,wrist,rest=False):
        # Parameterize the whole sleeve from arm crown to mouth. Lower arc
        # hangs under the forearm, upper arc is tensioned.
        signed=lambda x:V((x[0]*sgn,x[1],x[2]))
        end=signed(wrist)
        ex,ey,ez=end
        e=min(100,max(-55,ez-398))*.37+self.e
        E=V((269+4*cos(self.seed),58,372+e));A=V((240.,19,483.+.47*e))
        if rest:E.x+=5;E.z=max(332,min(419,ez+22.));A.z=max(467,E.z+99)
        hidden=self.name in clasp
        roll=.03 if rest else (.78 if ex>174 else (1.18 if ex<104 else 1.006))
        if hidden:roll=1.418
        phase=sgn*self.seed
        slope=(ez-E.z)/max(100,hypot(E.x-ex,ey-E.y))
        slope=min(.59,max(-.71,slope))
        pitch=1.5+slope*.53
        middle=E.lerp(end,.47)
        middle.x+=17.;middle.y+=21
        code=[ # centre, width, depth, drop, handed horizontal rotation, rotation about X
          ((118,-23,727),38,58,4,0,.11),
          ((151,-22,712),67,82,9,0,.09),
          ((184,-21,684),86,101,12,0,.11),
          ((209,-19,635),93,107,12,.004,.13),
          ((227,-11,583),95,112,11,.012,.15),
          ((239,  1,544),91,119,17,.016,.23),
          (A,93,121,27,.031,.39),
          (A.lerp(E,.55)+V((8,-4,0)),98,125,37,.085,.62),
          (E,99,125,51,.13,.94),
          (E.lerp(middle,.56)+V((6,4,-8)),97,128,58,.34*roll,1.25),
          (middle,88,126,62,.64*roll,1.44+.21*slope),
          (middle.lerp(end,.5),84,121,65,.84*roll,pitch-.012),
          (middle.lerp(end,.799),80,116,63,.946*roll,pitch),
          (end,78,118,64,roll,pitch)]
        if rest:
            for k in range(7,len(code)):
                q,rx,ry,d,r,tilt=code[k]
                t=ramp((k-7)/5.)
                code[k]=(q,rx*(1.-.13*t),ry*(1.-.252*t),d*(1.-.49*t),r,tilt)
        if hidden:
            for k in range(8,len(code)):
                q,rx,ry,d,r,tilt=code[k]
                t=ramp((k-9)/4.)
                code[k]=(q,rx*(1.+.16*t),ry*(1.+.27*t),d*(1.+.17*t),r,tilt)
        curves=[[V(c) if j==0 else c for c in col] for j,col in enumerate(zip(*code))]
        def hem(t,a,dilate=0,lateral=0):
            c,rx,ry,d,r,tilt=[at(col,t) for col in curves]
            u=V((cos(r),sin(r),0))
            v=V((sin(r)*cos(tilt),-cos(r)*cos(tilt),-sin(tilt)))
            l=u.cross(v)
            ca,sa=cos(a),sin(a)
            aa=a+.24*sin(6*t+.2*phase)+.26*t-.219*t*cos(a)
            gather=((7.3*sin(6*aa+.21*phase)+4.6*cos(11*aa-.45*phase)+2.15*sin(14*a+5*t))
                    *(.47+.45*t+.11*cos(11*t)))
            di=t-.45+.062*cos(a-1)+.024*sin(3*a+phase*.2)
            fold=(10.5*bell(di+.08,.035)-9.4*bell(di+.037,.024)+9.76*bell(di-.012,.038)
                  -6.1*bell(di-.074,.032)+10.9*bell(di-.105,.04))
            fold*=.51+.45*cos(a+.87)
            elbow=(4.5*cos(38*t+2*aa+phase)+7.7*sin(45*t-2.7*sin(a)))*bell(t-.743,.21)*max(0.,ca)
            front=(5.2*sin(4*a+phase*.44)+8.5*cos(a)+.8*cos(8*a))*t**3
            rad=(gather+fold+elbow)*min(1.,t*6.)+dilate
            return signed(c-Z*d+u*ca*(rx+rad)*(1.+.087*sa)+v*sa*(ry+rad)+l*(front+lateral))
        rows=[[hem(t/40,tau*i/44) for i in range(44)] for t in range(41)]
        if hidden:
            for delta,dr in [(3,-4),(4,-11),(2,-14),(-5,-19),(-12,-34),(-21,-46)]:
                rows.append([hem(1,tau*i/44,dr,delta) for i in range(44)])
        else:
            for delta,dr in [(5,-2),(8,-6),(7,-11),(2,-16),(-14,-19),(-34,-26),(-49,-43),(-53,-59)]:
                rows.append([hem(1,tau*i/44,dr,delta) for i in range(44)])
        band(rows,marble,flip=sgn<0)
        cuff=[[hem(t,tau*i/44,dr) for i in range(44)] for t,dr in [
            (.901,-5),(.914,4.4),(.92,5.8),(.94,5.8),(.97,4.5),(.992,5.),(.999,2.7),(1.,-2)]]
        rim(cuff,stone,flip=sgn<0)
        for k in (2,5):cycle(cuff[k],2.67,cream)
        if not hidden:
            limb=end-middle
            if limb.length<1:limb=F.copy()
            limb.normalize()
            start=middle.lerp(end,.47)-Z*8.2
            carved([signed(start-limb*23.),signed(start),signed(end-limb*15.),signed(end+limb*7.),signed(end+limb*26.)],
                  [37,49.5,47.5,43.1,34.4],[36.,47.5,42,38.,33.5],(.12,.41,.903),cream,16,2,
                  flute=lambda a,t:1+.052*cos(7*a+2*t))
        for j in range(3):
            P=[];N=[]
            for i in range(10):
                t=.4+.5*i/9.
                a=-.37+j*.54+.47*sin((t-.38)*5.7)+.18*cos(phase)
                q=hem(t,a);nn=norm(hem(t,a,4)-q)
                P.append(q-nn*.37);N.append(nn)
            ww=[.61,2.94,5.1,5.8,6.3,5.92,5,4,3.21,.61]
            carved(P,ww,[k*.64 for k in ww],N,marble,7,2)
    def fingers(self,points,rr,nb=10):
        vv=[V(q) for q in points]
        spline(vv,rr,marble,nb,2)
        tip=vv[-1];a=norm(tip-vv[-3])
        b=a.cross(X if abs(a.x)<.67 else F).normalized();n=a.cross(b)
        lens(tip-a*1.3,a*(.71*rr[-2]),b*(.83*rr[-2]),n*(.86*rr[-2]),marble,8,4)
    def rest(self,s):
        lifted=s==self.lift
        k=self.knee if lifted else 240+(8 if self.bias*s>0 else 0)
        x=220. if lifted else 248.
        f=216. if lifted else 201.
        def surface(px,pf,base):
            v=self.legshape[s].ray_cast((px*s,pf,640),-Z,540)[0]
            return base if v is None else v.z
        k=surface(x,f, k)
        wr=V(((x+18.)*s,f-55,k+23))
        self.sleeve(s,wr,True)
        carved([wr-V((0,36,-8)),wr,((x+9)*s,f-17,k+20),
                (s*x,f+17,k+19),((x-4)*s,f+40,k+8)],
                [30,34,42,43,33],[28,29,32,24,16],(0,.25,1.),marble,14,2)
        for j in range(4):
            offset=(j-1.5)*19.8
            ln=(1.,1.023,.931,.761)[j];dx=x+offset-5.
            r=10.93-j*.51
            p=[(dx+3,f+18,k+15),(dx+1,f+37,k+12.1),(dx-3.4,f+57*ln,k+5),
               (dx-5.5,f+79*ln,k-10*ln),(dx-8.7,f+94*ln,k-20*ln),(dx-10.8,f+104*ln,k-36*ln)]
            contact=[]
            for m,(px,pf,pz) in enumerate(p):
                if m>0:
                    above=surface(px,pf,pz-9.)+r*.63
                    pz=max(contact[-1][2]-21.5,min(contact[-1][2]+3.9,above))
                contact.append((px*s,pf,pz))
            self.fingers(contact,[r*1.21,r*1.11,r,r*1.01,r*.87,r*.69],8)
        self.fingers([((x-18)*s,f-11,k+25),((x-37)*s,f+10,k+15),
                    ((x-51)*s,f+29,k+2),((x-59)*s,f+43,k-18),((x-60)*s,f+47,k-29)],
                     [17,16.2,13.5,11.7,8.4],9)
    def hold(self,s,grip,radius=15,slant=0.0):
        c=V(grip);u=norm((s,0,-s*slant));v=norm((slant,0,1))
        def at(x,y,z):return c+u*x+F*y+v*z
        wr=at(radius+65,-48,-4)
        self.sleeve(s,wr)
        carved([at(92,-81,-8),wr,at(radius+49,-26,-3),at(radius+34,-9,0),
                at(radius+19,9,2),at(radius+8,13,3)],
                [33,35,41.4,47.,44.,38.],[30,29,28,28.3,25,17.],(.1,.98,-.17),marble,16,3)
        for j in range(4):
            z=(1.5-j)*20.47;dx=(j*.89)
            r=11.61-j*.67
            self.fingers([at(radius+31,1,z),at(radius+20,radius+1,z+2.6),
                  at(radius+5,radius+10.,z+.2),at(3+dx,radius+10,z-1.2),
                  at(-radius+dx,radius+5,z-4.2),at(-radius-6+dx,4.,z-5.7)],
                  [r*1.26,r*1.17,r*1.078,r*1.04,r*.96,r*.76],9)
        self.fingers([at(radius+41,-18,17),at(radius+24,-24,32),at(radius+4,-19,45),
                      at(-3,-11,47),at(-radius-4,1,42),at(-radius-6,14,31)],
                     [19,17.,15.,14.9,13.3,8.5])
        return c


    def palm(self,s,center,radius=50):
        """Hand in supination below the pearl or carved roundel."""
        c=V(center);u=X*s;v=F
        def at(x,y,z):return c+x*u+v*y+z*Z
        r=radius
        wr=at(r+45,-48,-r-12)
        self.sleeve(s,wr)
        carved([at(r+71,-77,-r-29),wr,at(r+19,-26,-r-9),at(r-5,-1,-r-7),
                at(r-24,10,-r-8)], [32,34,39,43,37],[32,32,28,24,16],(0,.21,1.),marble,16,2)
        for j in range(4):
            y=(j-1.5)*18.1+12
            size=(.86,1.,.93,.804)[j];rr=10.84-.48*j
            self.fingers([at(r+1,y-14,-r-6),at(r-20,y,-r-11),at(r-38,y+4,-r-9),
                 at(r-62*size,y+8,-r-5),at(r-82*size,y+11,-r+5),at(r-93*size,y+13,-r+19)],
                 [rr*1.23,rr*1.11,rr*1.06,rr*1.02,rr*.92,rr*.74],8)
        self.fingers([at(r+22,-23,-r-3),at(r+9,-45,-r+8),at(r-5,-53,-r+20),
                      at(r-22,-56,-r+34),at(r-38,-56,-r+42)],
                     [19.,17.,14.3,12.9,9.3])
    def prayers(self):
        d=282 if self.name=='狗' else 257
        z=497 if self.name=='狗' else 436
        for s in (-1,1):self.sleeve(s,(s*(-9),d+s*9.,z+s*11.))
    def prop(self):
        name=self.name
        if name=='鼠':
            self.rest(1)
            q=self.hold(-1,(17,279,407),22,.37)
            cane(q,norm((.37,.03,1)),-136,153,23,book=True)
        elif name=='猴':
            self.rest(-1)
            q=self.hold(1,(89,280,463),13,.414)
            cane(q,norm((.414,.099,1)),-439,344,13)
        elif name=='龙':
            self.palm(1,(166,268,565),62)
            roundel((166,268,565),63,63,63,cream,26,16)
            self.rest(-1)
        elif name in clasp:self.prayers()
        elif name=='牛':
            self.rest(1)
            q=self.hold(-1,(-57,307,438),13,-.69)
            cane(q,norm((-.69,.035,1)),-104,214,13)
            whisk(q+norm((-.69,.035,1))*219)
        elif name=='兔':
            self.rest(1)
            q=self.hold(-1,(-107,309,434),12,-.423)
            fan(q,norm((-.423,0,1)))
        elif name=='马':self.reins()
        elif name=='虎':
            self.rest(1)
            q=self.hold(-1,(-43,338,443),13,.171)
            basket(q)
        elif name=='鸡':self.disk()
        else:self.tablet()
    def tablet(self):
        pork=self.name=='猪'
        lean=-.23 if pork else .125
        mid=V((-32 if pork else 21,302,467 if pork else 439))
        l=norm((lean,.11,1));u=norm((1,.0,-lean))
        for s in (-1,1):
            q=mid+u*s*32+l*(42*s if pork else 12*s)
            self.hold(s,q,15,lean)
        # A thin, bowed court tablet without invented writing.
        levels=[(-156,29,7.),(-150,34,8.),(-64,37,8),(21,40,9),(145,44,8.),
                (201,44,8.),(218,40,7.),(228,24,6.),(231,6,4.)]
        rows=[]
        def slab(z,w,d,a):
            return mid+l*z+u*w*sp(cos(a),.47)+F*(sp(sin(a),.47)*d+8*bell(z-61,123))
        for z,w,d in cardinal(levels,2):
            rows.append([slab(z,w,d,tau*i/18) for i in range(18)])
        band(rows,cream)
        for s in (-1,1):
            spline([mid+l*z+u*s*(w-6.6)+F*(d+8*bell(z-61,123)) for z,w,d in levels[1:-1]],1.5,stone,6,2)
    def disk(self):
        c=V((0,305,488))
        for s in (-1,1):self.hold(s,(s*81.,309,454),15,.23*s)
        lens(c,X*102,Z*102,F*24,marble,40,15)
        for r,h,rr in [(97,8,6),(86,13.,2.3)]:
            cycle([c+X*(r*cos(a*tau/48))+Z*(r*sin(a*tau/48))+F*h for a in range(48)],rr,cream)
        for s in (-1,1):
            q=c+Z*42*s
            lens(q+F*21,X*10,Z*10,F*4,stone if s>0 else cream,14,6)
        line=[]
        for f in range(2):
            for i in range(13):
                a=pi*i/12;s=1-2*f;x=s*41.8*sin(a);z=41.8*(s+cos(a))
                line.append(c+X*x+Z*z+F*(24*sqrt(1.-(x*x+z*z)/10404)))
        spline(line[:13]+line[14:],2.8,stone,7,1)
    def reins(self):
        q=self.hold(1,(93,316,466),16,.16)
        w=self.hold(-1,(-101,321,506),14,-.05)
        # Shallow paired loops in relief, linked at the two fists.
        for d in [-1,1]:
            path=[w+Z*6,w+Z*58+F*2,w+Z*96+X*25,(0.,322.,564.+d*8),
                  q+Z*90-X*31,q+Z*59,q-Z*12,q-Z*73,q-Z*139+F*21,
                  (65,390.,270.+d*24),(29,404,226.+d*24),(-12,401,219.+d*24),
                  (-57,394,238.+d*24),(-84,382,271.+d*20),w-Z*152+F*48,
                  w-Z*66+F*4,w]
            spline([V(v)+X*5*d for v in path],7.5,stone if d<0 else cream,8,3)

def cane(q,l,b,t,r,book=False):
    a=l.cross(F).normalized();bvec=l.cross(a)
    seq=[]
    for c,sgn in [(b,1),(t,-1)]:
        array=[(0,.73),(2.4,.94),(4.8,1.),(11,1.),(13,1.102),(16,1.087),(19,1.0),(32,1.)]
        for h,k in (array if sgn==1 else reversed(array)):
            seq.append([q+l*(c+sgn*h)+r*k*(a*cos(tau*j/18)+bvec*sin(tau*j/18)) for j in range(18)])
    band(seq,stone if book else marble)
    for end,s in [(b,1),(t,-1)]:
        cycle([q+l*(end+s*25)+r*(a*cos(tau*j/18)+bvec*sin(tau*j/18)) for j in range(18)],r*.095,cream)
        if book:
            for d in [.21,.48,.74]:
                cycle([q+l*(end-.34*s)+r*d*(a*cos(tau*j/18)+bvec*sin(tau*j/18)) for j in range(18)],1.45,cream)
    if book:
        for d in [-86,-78,77,86]:
            cycle([q+l*d+r*(a*cos(tau*j/18)+bvec*sin(tau*j/18)) for j in range(18)],3.15,marble)

def robe(name):
    robe=Mantle(name)
    robe.torso();robe.legs();robe.prop()


def whisk(q):
    """Hanging horsetail whisk with the strands carved into one stone fall."""
    # Boss at the knot. The tails travel over the back of the lifted arm.
    roundel(q,25,19,27,stone,16,8)
    path=[q-X*13-Z*4,(-231,315,624),(-268,308,606),(-296,296,564),
          (-307,294,515),(-317,298,463),(-335,282,414),(-366,252,377),(-377,212,354)]
    width=[19,27,36,43,49,47,43,37,12]
    depth=[16,21,26,26,29,24,17,11,3.]
    carved(path,width,depth,F,marble,28,3,flute=lambda a,t:1.+.084*cos(13*a+4*t))
    for k in range(9):
        r=(k-4)/4.7;ps=[]
        for j,(p0,w,d) in enumerate(zip(path,width,depth)):
            V0=V(p0)
            i=norm(V(path[min(j+1,len(path)-1)])-V(path[max(0,j-1)]));u=norm(i.cross(F))
            ps.append(V0+u*r*w+F*sqrt(1-r*r)*(d-1.6))
        spline(ps,[1.5,3.8,3.7,3.2,4.,3.49,3.,2.61,.72],cream if k%3==0 else marble,6,3)

def fan(q,u):
    """Feather fan, chased shafts set into a common carved leaf."""
    cane(q,u,-95,111,12.)
    for j in range(-5,6):
        a=j*.0908
        l=u*cos(a)+u.cross(F)*sin(a)
        c=q+u*55+F*(1.6*j)
        t=u.cross(F)
        h=217.-j*j*1.7
        path=[c,c+l*(h*.263),c+l*.622*h+t*3.8,c+l*.876*h+t*6.3,c+l*h+t*8]
        carved(path,[5,14.,18,15,1.6],[4.3,5.6,6.16,5.,.71],F,marble,10,3)
        spline([v+F*s for v,s in zip(path,[3.,4.7,5.8,4.4,.38])],[2.,2.4,2.01,1.62,.37],cream,6,2)
    for h in [69.,94.]:
        spline([q+(u*cos(.0908*k)+u.cross(F)*sin(.0908*k))*h+F*(1.6*k+5.)+u*55 for k in range(-5,6)],3.2,stone,6,2)
    roundel(q+u*56,17.,14.,19.,cream,15,7)

def basket(q):
    """The tiger's small suspended basket, a latticed opening rim."""
    c=q+X*51-Z*210
    spline([q-Z*163-X*20,q-Z*90-X*15,q,q+Z*25+X*5,q+Z*37+X*22,
            q+Z*38+X*73,q+Z*23+X*106,q+X*120-Z*4,q+X*124-Z*75,q+X*126-Z*169],
           [10.4,12.,12.,10.8,10.,10.,10.2,11.6,12.,10.4],stone,10)
    rows=[]
    for z,r in [(-34,55),(-32,69),(-29,74),(-22,75),(14,94),(35,98),(40,103),(45,104),(49,99),(48,84),(39,80),(28,72),(17,52),(14,10)]:
        rows.append([c+Z*z+V((cos(a*tau/32),.82*sin(a*tau/32),0))*r for a in range(32)])
    band(rows,marble)
    for k in [2,5,7,9]:cycle(rows[k],3.47,cream)
    for k in range(22):
        for direction in [-1.,1.]:
            path=[]
            for i,(z,r) in enumerate([(-26,74),(-10,82),(8,92),(19,97),(34,99)]):
                a=tau*k/22.+.081*i*direction
                path.append(c+Z*z+V((cos(a),.82*sin(a),0))*r)
            spline(path,2.68,stone if direction<0 else cream,5,2)
    # A low cluster in the opening. All petals spring from the central boss.
    for dx,dy,dz in ((-36,11,56),(32,-19,49),(21,29,52)):
        w=c+V((dx,dy,dz))
        roundel(w-Z*15.,23.,19.,29.,marble,11,6)
        for j in range(5):
            B=V((cos(tau*j/5),sin(tau*j/5),.68));T=B.cross(Z)
            lens(w+B*14,T*11,B*15,Z*6,cream,8,5)
