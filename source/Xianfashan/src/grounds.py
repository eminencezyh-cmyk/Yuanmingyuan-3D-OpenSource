"""Planting plan in geographic U,V. Randomness is seeded and has explicit exclusion zones."""
import math,random,sys
from math import *
from collections import Counter
import layout as L
from evidence import read,write,DOC
from mound_options import grow_z

def soil_height(x,y):return grow_z(hypot(x,y),atan2(-x,y))
def garden():
    entries=[];r=random.Random(178606)
    def put(region,kind,u,v,z,scale=1.,sx=1.,sy=1.,spin=None,code=None):
        count=3 if kind=='grove'else 4
        variant=r.randrange(count) if code is None else code
        theta=r.uniform(-pi,pi)if spin is None else spin
        entries.append(dict(zone=region,template=kind+str(variant),position=[round(-v,5),round(u,5),round(z,5)],scale=[round(sx*scale,5),round(sy*scale,5),round(scale,5)],rotation=round(theta,6)))
    for sign in [-1,1]:
        # The copper plates show a large parterre on each side, with deliberate central gaps.
        for zone,rows,n,v0,step,size in [('front',[-92.18,-87.98,-83.7,-79.39,-75.04,-70.72,-66.59],8,3.976,3.399,.932),
                   ('inside',[-55.33,-51.58,-47.64,-43.55,-39.68],8,4.144,3.365,.860),
                   ('court',[43.021,47.18,51.115,54.127],3,5.541,3.495,.946)]:
            for j,u in enumerate(rows):
                for k in range(n):
                    if zone=='court' and (j+k)%4==2:continue
                    x=u+r.uniform(-.145,.145);v=v0+step*k+r.uniform(-.131,.131)
                    if (zone=='front' and j==len(rows)-1 and k==1):continue
                    if (zone=='inside' and j==0 and k==1):continue
                    h=size*r.uniform(.942,1.06)
                    put(zone,'garden',x,v*sign,-.052,h,r.uniform(.932,1.10),r.uniform(.967,1.052))
        # The alleys parallel to Fanghe are narrower in section than the surrounding woods.
        for i in range(24):
            u=94.328+i*6.376+r.uniform(-.21,.22)
            put('avenue','slope'if i%3 else 'grove',u,sign*(26.614+r.uniform(-.211,.251)),-.078,r.uniform(1.041,1.247),.917,.994)
        for i,(u,v)in enumerate([(43.51,21.61),(48.45,25.87),(54.9,19.42),(59.13,27.65),(63.624,22.17),(68.19,27.32),
                    (73.926,18.53),(77.17,26.67),(83.954,23.08),(78.21,12.59),(85.43,16.967)]):
            kind='elm'if i in [0,2,4,6,9]else 'grove'
            put('rockery',kind,u,v*sign,-.103,r.uniform(.82,1.121)if kind=='elm'else r.uniform(.87,1.957))
        for i,(u,v)in enumerate([(247.9,21.79),(252.57,25.52),(258.84,21.58),(266.55,24.11),(272.51,20.37),(277.44,15.98),
               (283.674,18.798),(289.217,15.197),(295.,19.631)]):
            put('backstage','slope'if i in [0,1,3,7]else'woods',u,v*sign,-.081,r.uniform(.713,1.061),.912,.912)
        # Place small stage shrubs at the corners of the wings, staying off the sight line.
        for i in range(5):
            u=L.FACADES[i+1]-1.58
            v=L.FAC_IN[i+1]+.54
            put('backstage','grove',u+sign*.21,v*sign,-.013,r.uniform(.276,.371),.817,.862)
        for j in range(2):
            for i in range(53 if j==0 else 34):
                u=-105.112+i*(8.29 if j==0 else 13.061)+r.uniform(-2.115,2.262)
                v=(r.uniform(35.4,46.516) if j==0 else r.uniform(48.75,78.43))*sign
                kind=r.choice(['woods','woods','woods','grove','grove'])
                scale=r.uniform(.88,1.575) if kind=='woods'else r.uniform(1.05,2.361)
                put('beyond',kind,u,v,-.159,scale)
        for i in range(18):
            u= -r.uniform(117.,148.) if sign<0 else r.uniform(315.,347.)
            v=-83.+9.633*i+r.uniform(-3.91,3.864)
            # Leave the distant backdrop low when seen from the western bank.
            if sign>0 and abs(v)<13:continue
            put('beyond',r.choice(['woods','grove']),u,v,-.149,r.uniform(.884,1.566))
        for u in (-33.,33.):
            for v in (12.2,18.2,24.2,28.4):
                put('bank','grove',u+r.uniform(-1.31,1.22),v*sign,-.075,r.uniform(.737,1.258))
    for i,(n,h)in enumerate([(31,.893),(27,.873),(20,.807),(14,.725),(10,.572)]):
        for j in range(n):
            a=(j+(.177 if i%2 else .496))*tau/n+r.uniform(-.031,.033)
            r0=L.RINGS[i+1]+r.uniform(1.01,1.613)
            u,v=r0*cos(a),r0*sin(a)
            if abs(v)<(3.627 if i>=3 else 3.962):continue
            if abs(sin(a-L.gap_axis(i+1)))*r0<2.658:continue
            if abs(sin(a-L.gap_axis(i)))*r0<1.721:continue
            z=grow_z(r0,a)
            put('hill','slope'if abs(u)>10. or i>=2 else 'grove',u,v,z-.097,r.uniform(.798,1.076)*h,r.uniform(.711,.836),r.uniform(.731,.89))
    # Lower companion trees grow just uphill of the first row. Leave a clear ribbon at
    # each turning and use shorter foliage against the central western/eastern reveal.
    fill=random.Random(178665)
    existing=[q['position']for q in entries if q['zone']=='hill']
    for i,rad in enumerate(L.RINGS[1:]):
        for j in range([53,43,31,19,12][i]):
            a=(j+fill.uniform(.161,.847))*tau/[53,43,31,19,12][i]
            radius=rad+fill.uniform(.587,1.587)
            u,v=radius*cos(a),radius*sin(a)
            if abs(v)<2.174:continue
            if radius*abs(sin(a-L.gap_axis(i+1)))<2.013:continue
            if min(hypot(v+x,y-u)for x,y,z in existing)<1.809:continue
            h=fill.uniform(.361,.641)*(1.-.047*i)
            if abs(v)<4.07:h*=.618
            z=grow_z(radius,a)
            put('hill','grove',u,v,z-.071,h,fill.uniform(.885,1.241),fill.uniform(.929,1.27))
            existing.append((-v,u,z))
    # In the central western and eastern bays there is no radial landing between the
    # first and second paths. The plate shows a few young companions here, below the sill.
    for side in (-1.,1.):
        for i,(across,rr,scale)in enumerate([(-2.081,25.847,.506),(.63,25.984,.434),(2.921,25.911,.614),
                                             (-2.385,15.879,.303),(1.563,15.887,.316)]):
            u=side*sqrt(rr*rr-across*across)
            v=across if side<0 else -.953*across
            if min(hypot(v+x,y-u)for x,y,z in existing)<1.516:continue
            h=soil_height(-v,u);put('hill','grove',u,v,h-.112,scale,.93,1.142)
            existing.append((-v,u,h))
    # The wooded horizon sits outside the reconstructed enclosure. Use a separate stream
    # so changes to the perimeter never reseed specimens in the historical enclosures.
    furthest=random.Random(751338)
    known=[(q['position'][1],-q['position'][0]) for q in entries if q['zone']=='beyond']
    def edge(u,v,kind,h,gap):
        if abs(v)<20.8 and u>306:return
        if min((a-u)**2+(b-v)**2 for a,b in known)<gap**2:return
        put('beyond',kind,u,v,-.163,h,furthest.uniform(.954,1.368),furthest.uniform(.86,1.225))
        known.append((u,v))
    for side in (-1.,1.):
        for i in range(64):
            u=-136.+i*7.721+furthest.uniform(-1.74,1.744)
            v=side*furthest.uniform(45.263,59.617)
            edge(u,v,'woods',furthest.uniform(1.324,1.932),4.15)
        for i in range(48):
            u=-141.+i*10.498+furthest.uniform(-3.160,2.589)
            v=side*furthest.uniform(71.044,96.656)
            edge(u,v,'woods',furthest.uniform(1.213,2.481),4.3)
        for i in range(39):
            u=-116.+i*5.56+furthest.uniform(-1.41,2.21)
            v=side*furthest.uniform(34.66,45.796)
            edge(u,v,'grove',furthest.uniform(.62,1.431),2.451)
        for j in range(21):
            u=furthest.uniform(-160.,-122.) if side<0. else furthest.uniform(323.,361.)
            v=-94.+j*9.321+furthest.uniform(-2.63,2.451)
            edge(u,v,'woods',furthest.uniform(1.078,2.33),4.98)
    for row in entries:
        x,y,z=row['position'];r0=hypot(x,y);zone=row['zone']
        if zone=='hill':
            # Vary spacing and relative scale while maintaining a clear view through the centre.
            sx,sy,sz=row['scale']
            # The print shows several torn layers of close pollarded crowns. Retain that rhythm,
            # with a higher and wider silhouette on either side of the axial view.
            primary=row['template'].startswith('slope')
            enlarge=min(1.,max(0.,(abs(x)-2.681)/4.66))
            row['scale']=[round(sx*(1.132+enlarge*.171),5),round(sy*(1.142+enlarge*.138),5),round(sz*(1.076+enlarge*(.117 if primary else .165)),5)]
            if not primary and abs(x)<4.2:row['template']='slope'+row['template'][-1]
            # Lower each buttress far enough that the root tips on the downhill side meet earth.
            sx,sy,sz=row['scale']
            foot=.482*max(sx,sy)
            z0=soil_height(x,y)
            edge=min(soil_height(x+foot*cos(j*tau/16),y+foot*sin(j*tau/16))for j in range(16))
            sink=max(.089,min(.84,z0-edge-.124*sz+.073))
            row['position'][2]=round(z0-sink,5);row['collar_depth']=round(sink,5)
            assert min(abs(r0-r)for r in L.TRACK_R)>1.297
        if zone=='backstage' and row['template'].startswith('grove'):
            row['template']='slope'+row['template'][-1]
            row['scale'][0]*=1.225;row['scale'][1]*=1.219
        # Keep the sight cone of the oblique north-bank camera clear behind the scenic drop.
        # A distant treetop protruding through the ridge spoils the forced perspective.
        if zone=='beyond' and y>308. and 0.<x<28.:
            row['position'][0]=round(31.96+(x-12.)*.987,5)
        if zone=='avenue':assert abs(x)>L.BASIN+1.5
        if zone in ('inside','court','front'):assert abs(x)>3.62
    import west_beyond
    west_beyond.realign(entries)
    # From a high oblique angle both the row above the north wall and the ground
    # between the trees are visible. Small groups have openings, a dense core and
    # ragged margins. Keep the placement sequence inside the actual walls unchanged.
    field=random.Random(680921)
    occupied=[(q['position'][0],q['position'][1])for q in entries if q['zone']=='beyond']
    def companion(x,y,d,h,kind):
        if min((a-x)**2+(b-y)**2 for a,b in occupied)<d*d:return False
        if abs(x)<34.68 or abs(x)>164. or y< -97. or y>159.:return False
        occupied.append((x,y))
        put('beyond',kind,y,-x,-.184,h,field.uniform(.912,1.237),field.uniform(.906,1.146))
        return True
    for side,count,outer in [(-1.,46,158.),(1.,20,85.)]:
        for j in range(count):
            x=side*field.uniform(43.,outer)
            y=field.uniform(-89.,139. if side<0 else 76.)
            for k in range(field.randrange(4,9)):
                a=field.uniform(0,tau);span=field.uniform(2.5,21.)
                px=x+span*cos(a);py=y+span*sin(a)
                ht=field.uniform(.793,1.636) if abs(px)<82. else field.uniform(1.141,2.053)
                companion(px,py,5.41 if abs(px)<91. else 6.412,ht,'woods')
        for j in range(39 if side<0 else 22):
            px=field.uniform(35.38,76.7)*side
            py=field.uniform(-79.,122. if side<0 else 62.)
            for k in range(field.randrange(2,7)):
                th=field.uniform(-pi,pi)
                radius=field.uniform(0.,8.6)
                x=px+radius*cos(th);y=py+radius*sin(th)
                if k%4==1:companion(x,y,2.871,field.uniform(.685,1.146),'grove')
                else:companion(x,y,2.051,field.uniform(.217,.543),'woods')
    return entries
if __name__=='__main__':
    e=garden()
    import clearance
    trim=clearance.plan(e)
    write(DOC/'pruning.json',trim)
    data=dict(count=len(e),zones=dict(Counter(q['zone']for q in e)),plants=e)
    write(DOC/'planting.json',data);print(data['count'],data['zones'])