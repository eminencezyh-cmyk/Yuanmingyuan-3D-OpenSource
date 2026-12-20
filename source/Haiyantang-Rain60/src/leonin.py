"""Facial carving of the two stair spouts. Anchor the eyes, jaw and water outlets on the existing carvings.
This is an artistic interpretation of small details, not a scan or a claim of archaeological certainty.
"""
import bpy,math,numpy as np
from math import sin,cos,pi,tau,sqrt
from mathutils import Vector as V
from domains import Blocks
from rainlib import Shape
from brokenwater import section

def recut(ob,side,col):
    m=ob.data;b=Blocks(m)
    assert len(b.start)==58 and (b.length[[34,44]]==96).all()
    # Remove the simplified pupils, whiskers, front teeth and small nose marks.
    mask=np.isin(np.arange(len(b.start)),[34,38,39,40,41,44,48,49,50,51,56,57])
    b.erase(mask)
    a=-side*.48;X=V((cos(a),sin(a),0.));F=V((sin(a),-cos(a),0.));Z=V((0,0,1.))
    stone,lite,deep,base=[next(t for t in m.materials if t.name.startswith(code)) for code in ('01a','01b','01c','01g')]
    kit=Shape()
    def p(x,d,z):return float(x)*X+float(d)*F+float(z)*Z
    def sectioned(points,width,height,material=stone,curves=7,lobes=0,N=14,vec=None):
        # Integrate a flattened fluted section in a continuous local frame.
        W=width if isinstance(width,list) else [width]*len(points)
        H=height if isinstance(height,list) else [height]*len(points)
        path=section([tuple(q)+(r,k)for q,r,k in zip(points,W,H)],curves)
        points=[p(*row[:3])for row in path]
        result=[];last=None
        for i,q in enumerate(points):
            t=(points[min(i+1,len(points)-1)]-points[max(0,i-1)]).normalized()
            u=(vec if vec is not None else F).cross(t).normalized()
            if u.length<.5:u=last or t.orthogonal().normalized()
            if last is not None and u.dot(last)<0.:u=-u
            last=u;v=t.cross(u).normalized()
            w=max(.00028,path[i][3]);h=max(.00028,path[i][4])
            result.append([q+u*float(cos(a)*w)+v*float(sin(a)*h*(1.+.094*cos(a*lobes) if lobes else 1.))for a in (j*tau/N for j in range(N))])
        kit.add(result,material,True,True)
    for sign in (-1.,1.):
        def line(points,width,height,material=stone,curves=7,lobes=0,N=14):
            sectioned([(sign*x,d,z)for x,d,z in points],width,height,material,curves,lobes,N)
        # Tilt the pupils toward the descending watercourse. Lid margins cover both poles.
        q=p(sign*.145,.395,.809)
        aim=(F-.18*sign*X-.148*Z).normalized();horiz=(X+.18*sign*F).normalized();up=horiz.cross(aim).normalized()
        if up.z<0:up=-up
        kit.sphere(q,(.0603,.0598,.0396),lite,48,25,aim)
        # The stone iris has a shallow countersunk centre and a small polished rim.
        center=q+.035*aim
        for rad,dep,tube,mat in [(.0361,-.0068,.00363,stone),(.0266,-.00013,.0034,deep),(.0203,.0027,.00219,lite)]:
            angle=np.arange(81)*tau/80.
            path=[center+dep*aim+rad*(cos(t)*horiz+sin(t)*up) for t in angle]
            kit.cord(path,tube,mat,11)
        kit.sphere(center+.00325*aim,(.0187,.0187,.0054),base,30,14,aim)
        line([(.057,.342,.788),(.077,.383,.819),(.114,.411,.846),(.153,.406,.86),(.205,.388,.853),(.25,.322,.835),(.265,.294,.842)],
             [.009,.0121,.022,.0237,.0192,.0111,.0021],[.006,.016,.0187,.022,.0172,.0101,.003],lite,8,6,22)
        line([(.064,.388,.782),(.101,.405,.765),(.147,.397,.752),(.193,.386,.758),(.239,.336,.792),(.26,.28,.828)],
             [.004,.0136,.0172,.0143,.009,.0026],[.0021,.016,.018,.016,.008,.0013],stone,9,6,22)
        line([(.064,.382,.755),(.123,.401,.733),(.179,.37,.73),(.224,.354,.75),(.28,.26,.806)],
             [.002,.008,.0094,.0062,.0012],.0067,base)
        # Each eyebrow splits into a raised curl and fine tapered creases.
        for row in range(3):
            line([(.005,.322,.866+row*.007),(.034,.393,.865+row*.016),(.101,.445-.008*row,.895+.014*row),
                  (.175,.441-.008*row,.926+.014*row),(.251,.393-.009*row,.938+.01*row),(.303,.32,.949-.001*row),(.341,.244,.982)],
                 [.006,.012,.01,.0081,.0071,.005,.00074],[.005,.012,.011,.011,.009,.005,.0015],stone if row==1 else lite,8,4,15)
        line([(.013,.355,.873),(.032,.348,.941),(.065,.317,.976),(.103,.289,1.023),(.115,.24,1.056)],
             [.0034,.016,.0163,.01,.0021],[.005,.019,.018,.011,.003],lite,10,6,19)
        # The carver left ridges around a short snub nose. Widen toward the cheeks.
        line([(.011,.481,.721),(.037,.5,.735),(.054,.49,.752),(.078,.466,.752),(.095,.447,.734),(.087,.445,.719)],
             [.003,.0114,.014,.0136,.0082,.0025],[.0025,.008,.013,.0104,.0076,.0021],stone,8)
        kit.sphere(p(sign*.053,.489,.737),(.0164,.0124,.0073),deep,25,11,(F+.288*sign*X-.133*Z).normalized())
        line([(.014,.449,.679),(.041,.472,.694),(.094,.472,.689),(.154,.462,.662),(.209,.437,.671),(.252,.367,.717)],
             [.003,.009,.0138,.01,.007,.0013],[.003,.0115,.014,.01,.0081,.001],lite,9)
        for j in range(3):
            for i in range(3-j):
                x=.076+i*.031+j*.011
                z=.634-j*.019+.008*i
                surface=.339+.139*sqrt(max(.1,1.-((x-.112)/.164)**2-((z-.654)/.113)**2))
                kit.sphere(p(sign*x,surface-.003,z),(.0062,.0054,.0043),stone,16,9,F)
        for j in range(3):
            # Swept whisker incisions sit against the carved cheek and turn back into the mane.
            path=[(.091,.453,.623-j*.025),(.138,.46,.612-j*.028),(.189,.444,.61-j*.033),
                  (.248,.402,.634-j*.049),(.297,.336,.66-j*.061),(.334,.272,.718-j*.076),
                  (.365,.217,.784-j*.094)]
            line(path,[.004,.0123,.0176,.0227,.0254,.0162,.002],
                 [.0067,.014,.020,.022,.027,.018,.0033],lite if j!=1 else stone,8,8,20)
            line([(x,y+.017,z+.002)for x,y,z in path[1:-1]],[.0011,.0039,.0043,.0044,.0017],.004,stone,7)
        # Rooted, slightly dissimilar cusps. Keep them clear of the bronze spout.
        line([(.083,.421,.611),(.087,.444,.597),(.083,.455,.573),(.077,.46,.554),(.071,.455,.538-side*sign*.0012)],
             [.022,.024,.018,.0116,.0013],[.024,.0253,.017,.01,.0016],lite,10,0,29)
        for i in range(3):
            line([(.011,.443-.008*i,.474-i*.012),(.079,.442-.006*i,.466-i*.011),(.133,.414-.008*i,.476-i*.012),
                  (.167,.379-.009*i,.49-i*.015),(.199,.332,.529-i*.013)],
                 [.0007,.006,.008,.007,.001],[.002,.007,.009,.008,.0017],stone,7)
    # The front edges of the spiral locks are undercut. Place a second, finer flute along each curl.
    for i in range(15):
        a=(i-7)*.266;sgn=-1 if a<0 else 1
        for j in [-1,1]:
            line_pts=[];radii=[]
            for t in np.linspace(.041,.935,57):
                r=.037*(1.19-.825*t)
                u=1.-.945*t;y=pi*.67-a+sgn*t*tau*1.125
                x=.45*sin(a)+(.097*u+r*.347*j)*cos(y)
                z=.703+.435*cos(a)+(.101*u+r*.347*j)*sin(y)
                d=.197+.037*.69*t+.844*r
                line_pts.append(p(x,d,z));radii.append(.00093+.0044*sin(pi*t)**.71*(1.-.56*t))
            kit.cord(line_pts,list(map(float,radii)),stone,8)
    # Retain the spout foot. A transition of stepped mouldings seats the head on the railing.
    kit.lathe((0.,0.,0.),[(.017,.337),(.032,.387),(.046,.396),(.059,.393),(.072,.375),(.087,.373),(.093,.357),(.105,.344),(.121,.321),(.13,.302)],lite,144)
    kit.lathe((0.,0.,0.),[(.32,.274),(.326,.307),(.337,.318),(.346,.322),(.354,.318),(.365,.328),(.374,.329),(.382,.293)],stone,144)
    for i in range(28):
        a=i*tau/28.;q=X*cos(a)+F*sin(a);t=X*sin(a)-F*cos(a)
        rows=[]
        for v in np.linspace(.012,.989,14):
            h=.11+.212*v;w=.0347*sin(v*pi)**.719
            rad=.334-.043*sin(pi*v*.725)
            row=[]
            for j in range(14):
                a0=tau*j/14
                row.append(q*(rad+.0133*sin(a0)*sin(pi*v)**.71+.00172*cos(4*a0))+Z*h+t*(w*cos(a0)+.0067*sin(pi*v)))
            rows.append(row)
        # t cross q is downward in this frame.
        kit.add(rows,stone,True,True,True)
    asset=kit.flush(col,ob.name+' · 眉弓、鬃纹与莲托',ob.location)
    asset['部位']='石狮面部和座脚依原式推敲。原出水口高度和偏角不变。'
    md=asset.modifiers.new('细小錾痕与表面起伏','DISPLACE');src=next(m for m in ob.modifiers if m.type=='DISPLACE')
    md.texture=src.texture;md.strength=.00142;md.texture_coords='GLOBAL';src.strength=.00328
    return [len(kit.v),len(kit.f)]
def apply(s,new,root):
    c=new('R60 · 水法 / 阶首石雕细刻')
    return {zh:recut(bpy.data.objects[zh+' · 吐水石狮'],sg,c)for sg,zh in [(-1,'北'),(1,'南')]}
