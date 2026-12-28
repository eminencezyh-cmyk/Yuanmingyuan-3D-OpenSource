"""The eastern optical theatre. Two rusticated portals, five pairs of staggered solids and a scenic drop."""
from math import *
import random
import numpy as np
import bpy
import craft as C
import layout as L
from craft import Batch,res,SC
from carver import *
from gatecraft import voussoir,cornice
import palette as P
MAIN='06　湖东 · 线法画'
WINGS='画一　十面分景墙'
GATES='画二　临水双券'
TILES='画三　屋脊、门窗和烟道'
DROP='画四　山景画屏与撑木'
FLOOR='画五　街面与台脚'
F=.068
def painted_surface():
    ma,g,bs,out=P.start('画布　石青远岫与消失点','picture','d4c7a2',.856)
    co=g.node('TexCoord',-796,389)
    tex=g.photo(co.outputs['UV'],'Fanghe-Hills.png',-512,475,'sRGB','FLAT')
    n=g.noise(co.outputs['Object'],236,1.22,-309,91,.48).outputs[0]
    mod=g.times(tex,(.693,.798,.889),-79,562)
    g.hook(mod,bs.inputs['Base Color']);g.hook(mod,bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.34;g.hook(g.bump(n,.22,.00031,431,-125),bs.inputs['Normal'])
    bs.inputs['Specular IOR Level'].default_value=.146
    return ma
def painted_skyline():
    from evidence import read,sha,DOC,ROOT
    guide=read(DOC/'ridgeline.json')
    assert guide['sha256']==sha(ROOT/'assets'/guide['source'])
    marks=guide['points']
    W=80.*L.CHI;span=guide['span'];left=1086.-span*.5;right=1086.+span*.5
    # Uniform projection. The original is still intact in the packed file.
    bottom=guide['bottom'];scale=W/span;Y=L.BACK-.619
    def ridge_at(x):return float(np.interp(x,[u for u,v in marks],[v for u,v in marks]))
    marks=[(left,ridge_at(left))]+[(u,v)for u,v in marks if left<u<right]+[(right,ridge_at(right))]
    def point(u,v):return ((u-1086)*scale,Y,F+(bottom-v)*scale)
    ma=painted_surface()
    b=Batch('picture');b.select('picture')
    for i,(x,y)in enumerate(marks):
        b.v.append(point(x,bottom));b.v.append(point(x,y+1.))
        if i:
            k=2*i;b.face((k-2,k,k+1,k-1),False)
    obj=b.flush('线法画 · 远山街口的透视画',DROP)
    m=obj.data;uv=m.uv_layers.new(name='画面 · 山脊轮廓')
    for loop in m.loops:
        p=m.vertices[loop.vertex_index].co
        uv.data[loop.index].uv=(p.x/(scale*2172.)+.5,1.-bottom/724.+(p.z-F)/(scale*724.))
    sol=obj.modifiers.new('画板 · 退向木架','SOLIDIFY');sol.thickness=.064;sol.offset=-1.
    obj['消失点高_m']=F+(bottom-592.)*scale;obj['画布']='本次原创远景。按山脊轮廓做画板，只使用画布下半部。'
    c=Batch()
    c.box(0.,L.BACK,F+.46,25.6,1.103,1.224,'plaster')
    c.box(0.,L.BACK+1.367,-.081,25.48,2.945,.286,'foot')
    for x in range(-12,13,2):
        ix=round(1086.+x/scale)
        top=F+(bottom-float(np.interp(ix,[a for a,b in marks],[b for a,b in marks])))*scale
        c.box(x,Y+.139,(top+F+.554)/2,.138,.135,top-F-.705,'wood')
        c.pipe([(x,Y+.212,top-.396),(x,Y+1.921,F+.195)],.074,'wood',8,False,False)
        c.box(x,Y+1.93,F+.129,.42,.381,.241,'foot')
    for h in (.42,1.196,2.044,2.877):c.box(0,Y+.191,h,25.61,.141,.119,'wood')
    c.flush('末端长墙 · 木架和斜撑',DROP,bevel=.008,segments=2)
def arch(u,cx,name):
    # The first measurement is the 11-chi masonry footprint. An opening, quoins and flanking orders
    # enlarge the visible silhouette beyond the narrow pier pair.
    depth=1.92;out=1.76;r=.957;spring=4.234;highest=6.344
    b=Batch();m=Batch();ord=Batch()
    b.box(0.,0.,-.119,5.433,2.485,.217,'foot')
    b.box(0.,0.,-.026,1.959,2.435,.077,'walk3')
    for sign in (-1,1):
        b.box((out+r)*.5*sign,0,highest*.5,out-r,depth,highest,'plaster')
        b.box(2.048*sign,0,2.024,1.102,1.817,4.048,'stone')
        b.box(1.748*sign,0,.166,1.714,2.245,.527,'foot')
        for yy in [-1.,1.]:
            b.box(1.765*sign,yy*1.098,.125,1.803,.116,.16,'walk')
            b.box(1.765*sign,yy*1.097,.331,1.786,.152,.078,'stone')
        b.box(1.801*sign,0,.423,1.824,2.31,.178,'light')
        for j in range(9):
            z=.507+j*.436
            b.box(sign*1.358,0,z+.204,.744,2.076,.419,'light'if j%2 else 'stone',.031,2)
            b.box(sign*2.133,0,z+.204,.769,1.949,.419,'stone'if j%2 else 'light',.024,2)
        b.box(1.85*sign,0,4.479,1.894,2.173,.207,'light')
        b.box(1.85*sign,0,4.313,1.908,2.104,.118,'shadow')
        b.box(1.696*sign,0,5.314,.41,2.085,1.88,'stone')
        b.box(1.775*sign,0,5.948,.606,2.226,.321,'shadow')
        b.box(1.828*sign,0,6.164,.752,2.405,.191,'light')
        x=2.343*sign
        for turn in (-1,1):
            p=len(ord.v)
            leaf(ord,x,-1.059,4.531,.968,.152,atan2(.856,-.348*sign),'stone',sign*.74,lobes=4)
            scroll(ord,x,-1.104,4.794,.224,sign,'light',-.199,1.187,.119)
            if turn>0:ord.xy_transform(p,pi,cx=x,cy=0.)
    rows=[]
    for i in range(res(73,26)+1):
        a=pi*(1.-i/res(73,26));x=r*cos(a);z=spring+r*sin(a)
        rows.append([(x,-.96,z),(x,.96,z),(x,.96,highest),(x,-.96,highest)])
    b.skin(rows,'stone',False)
    for side in (-1,1):
        j0=len(m.v)
        for j in range(11):
            a=pi*j/11+.007;a1=pi*(j+1)/11-.007
            voussoir(m,0,-1.074,spring,r+.023,r+.861 if j in [3,4,5,6,7]else r+.701,a,a1,.224,
                      'light'if j%2==0 else 'stone',res(8,4))
        m.pipe(arc(0,-1.09,spring,r,r,0,pi,res(67,26)),.063,'light',11)
        m.pipe(arc(0,-1.095,spring,r+.102,r+.102,0,pi,res(67,26)),.029,'honey',10)
        for sign in [-1,1]:
            m.box(sign*1.117,-1.063,2.172,.104,.139,4.344,'ivory')
            m.box(sign*1.164,-1.138,spring,.571,.413,.189,'light')
            panel(m,sign*1.83,-1.065,5.295,.357,1.095,'shadow','stone','honey',False)
            flower(m,sign*1.82,-1.21,5.393,.131,'ivory','honey',7)
        if side>0:m.xy_transform(j0,pi)
    for h,w,z,c in [(.116,4.274,6.063,'shadow'),(.217,4.548,6.214,'stone'),(.136,4.823,6.412,'light'),(.11,5.153,6.556,'bronze'),(.183,5.663,6.653,'light')]:
        b.box(0,0,z,w,2.32+.2*(w-4),h,c,.044,3)
    b.skin([C.rr(0,0,6.716,5.405,2.614),C.rr(0,0,7.959,1.51,.931)],'paintSlate',False)
    b.box(0,0,7.953,1.74,1.062,.113,'ivory')
    for side in (-1,1):
        for j in (-1,1):
            ord.pipe([(j*2.696,1.3*side,6.716),(j*.755,.46*side,7.976)],.062,'light',12)
            ord.pipe([(j*.421,1.3*side,6.716),(j*.757,.46*side,7.976)],.047,'honey',11)
    ord.turn(0,0,[(7.978,.219),(8.097,.301),(8.151,.257),(8.228,.155),(8.331,.214),(8.414,.191)],'light',31)
    ord.bead(0,0,8.701,.246,'honey',rz=.401,n=29,m=18)
    for i in range(10):
        a=tau*i/10;k=len(ord.v)
        leaf(ord,0,-.171,8.306,.388,.069,pi/2,'ivory',bend=.07,roll=.763)
        ord.xy_transform(k,a)
    for d in [-1,1]:
        ord.post(d*.859,0.,7.893,.138,.105,'light',n=20)
        ord.bead(d*.859,0.,8.101,.134,'honey',n=17,m=9)
    b.flush(name+' · 分缝墩身和斜顶',GATES,(cx,u,F),bevel=.014)
    m.flush(name+' · 楔石',GATES,(cx,u,F),bevel=.006,weighted=False)
    ord.flush(name+' · 松果顶和卷草',GATES,(cx,u,F))
def opening(b,x,y,z,w,h,s,door=False,shutter=False):
    t=.055*s
    st=int((x+13.)*379+(y+11.)*421+z*1527)%37
    b.box(x,y-.033*s,z,w+.041*s,.106*s,h+.039*s,'wood')
    b.box(x,y-.079*s,z,w,.076*s,h,'shutter'if door else'glass')
    stair_frame(b,x,y-.071*s,z,w+.093*s,h+.101*s,t,'edge',.079*s)
    b.box(x,y-.152*s,z-h*.5-.05*s,w+.192*s,.153*s,.083*s,'light')
    if door:
        for d in (-1,1):
            xx=x+d*w*.234
            b.box(xx,y-.128*s,z,w*.465,.042*s,h-.072*s,'shutter')
            for q in (-1,1):
                stair_frame(b,xx,y-.152*s,z+h*.236*q,w*.399,h*.391,.033*s,'edge',.033*s)
            b.bead(x+d*.082*s,y-.195*s,z-.077*s,.035*s,'bronze',n=11,m=6)
    else:
        # Individual lites fitted in a rebated frame. Angle and tone vary by pane as in hand-fitted glazing.
        for side in (-1.,1.):
            for j in range(3):
                a=st+3*j+(5 if side<0 else 8)
                hue=['glass','glass','greenGlass','reflectGlass','glass','greenGlass','darkGlass'][a%7]
                xx=x+w*.25*side;zz=z+(j-1)*h/3.
                first=len(b.v)
                b.box(xx,y-.1204*s,zz,w*.474,.018*s,h*.324,hue)
                b.xy_transform(first,sin(a*2.19)*.031,cx=xx,cy=y-.12*s)
        frame='edge' if st%5!=1 else 'wood'
        b.box(x,y-.139*s,z,.029*s,.046*s,h,frame)
        for d in [-1.,1.]:
            b.box(x+d*(w*.5+.021*s),y-.104*s,z,.046*s,.145*s,h+.086*s,frame)
            b.box(x+d*w*.354,y-.106*s,z-h*.5-.121*s,.072*s,.148*s,.136*s,'edge')
            b.box(x+d*w*.38,y-.177*s,z+h*.555,.081*s,.151*s,.102*s,'edge')
        b.box(x,y-.116*s,z+h*.516,w+.174*s,.195*s,.078*s,'ivory')
        b.box(x,y-.153*s,z+h*.573,w+.213*s,.205*s,.046*s,'shadow')
        for k in [-1,1]:b.box(x,y-.142*s,z+k*h*.167,w,.036*s,.028*s,frame)
        if shutter:
            for d in [-1,1]:
                xx=x+d*(w*.682+.08*s)
                b.box(xx,y-.038*s,z,w*.31,.084*s,h,'shutter')
                for q in (-1,1):b.box(xx,y-.098*s,z+q*h*.374,w*.31,.054*s,.066*s,'wood')
                for q in range(9):
                    b.box(xx,y-.083*s,z+(q-4)*.0733*h,w*.262,.037*s,.027*s,'shutter'if q%3 else 'bronze')
def wing(ob):
    u=ob['u'];c=-ob['v'];w=ob['size'];depth=ob['depth'];i=ob['row']-2;h=ob['height'];sign=1 if c>0 else -1
    scale=h/7.;wall=h*.758;y=-depth*.5
    b=Batch();detail=Batch();rid=Batch()
    key=('paintWarm','paintCream','paintClay','paintWarm','paintCool')[(i+int(sign<0)*2)%5]
    top='paintOchre'if (i+int(sign>0))%3 else 'paintSlate'
    b.box(0,0,wall*.5,w,depth,wall,key)
    b.box(0,0,-.044,w+.206,depth+.243,.189,'foot')
    b.box(0,0,-.118,w+.345,depth+.399,.207,'joint')
    b.box(0,0,.202*scale,w+.113,depth+.133,.414*scale,'foot')
    b.box(0,0,wall*.471,w+.096,depth+.123,.109*scale,'edge')
    b.box(0,0,wall-.109*scale,w+.23,depth+.26,.196*scale,'ivory')
    # Each side of the street alternates gable and eave silhouettes.
    gable=((sign==1 and i in [1,3])or(sign==-1 and i in [0,2,4]))
    a=w*.5
    if gable:
        ledge=min(w,2.947*scale)
        xx=-sign*(a-ledge*.5)
        b.front([(xx-ledge*.5,wall-.03),(xx+ledge*.5,wall-.03),(xx,h-.09)],y,depth,key)
        for d in (-1,1):
            x0=xx+d*(ledge*.5+.121*scale)
            rid.front([(x0,wall-.037),(xx,h-.11),(xx,h+.051),(x0,wall+.112)],y-.201*scale,depth+.392*scale,top)
            rid.pipe([(x0,y-.236*scale,wall+.062),(xx,y-.236*scale,h-.016)],.058*scale,'light',9)
        opening(detail,xx,y,wall+(h-wall)*.30,.427*scale,.546*scale,scale)
        rest=w-ledge
        if rest>.17:
            rid.skin([C.rr(sign*(a-rest*.5),0,wall-.046,rest+.084,depth+.316),C.rr(sign*(a-rest*.5),0,h-.412*scale,rest+.06,.127)],top,False)
    else:
        rid.skin([C.rr(0,0,wall-.058,w+.274*scale,depth+.37*scale),C.rr(0,0,h-.12,w-.121,.158)],top,False)
        rid.box(0,0,h-.061,w+.029,.246*scale,.153*scale,'edge')
        # Lapped courses interrupt the specular highlight of each sloping plane.
        for k in range(1,9):
            q=k/9.
            lo=y-.188*scale;z0=wall-.058
            yy=lo*(1.-q)-.079*q
            ww=(w+.274*scale)*(1.-q)+(w-.121)*q
            zz=z0*(1.-q)+(h-.12)*q
            rid.box(0.,yy-.004,zz+.003,ww,.037*scale,.059*scale,'paintSlate' if top=='paintSlate' else 'roofline')
        for j in range(round(w/(.215*scale))):
            xx=-w*.5+(j+.5)*w/round(w/(.215*scale))
            rid.pipe([(xx,y-.186*scale,wall-.031),(xx*(1.-.123/w),-.076,h-.092)],.0247*scale,'paintSlate' if top=='paintSlate' else 'roofline',7)
        for d in [-1,1]:
            rid.box(0,d*(.5*depth+.183*scale),wall-.074*scale,w+.301*scale,.099*scale,.083*scale,'wood')
        # A small gabled light in the second row; leave the far roofline quiet.
        if i<4:
            xx=-sign*(a-min(1.012*scale,w*.5))
            yy=y+.051*scale
            z0=wall+.039*scale
            rid.box(xx,yy+.31*scale,z0+.326*scale,.827*scale,.62*scale,.686*scale,key)
            rid.front([(xx-.42*scale,z0+.626*scale),(xx+.42*scale,z0+.626*scale),(xx,z0+.989*scale)],yy,.723*scale,key)
            for side in [-1,1]:
                e=xx+side*.519*scale
                rid.front([(e,z0+.566*scale),(xx,z0+.966*scale),(xx,z0+1.042*scale),(e,z0+.639*scale)],yy-.073*scale,.893*scale,top)
            opening(detail,xx,yy,z0+.342*scale,.412*scale,.479*scale,.672*scale)

    chimney=sign*(a-.583*scale)
    rid.box(chimney,.061,h-.142*scale,.35*scale,.46*scale,1.172*scale,key)
    rid.box(chimney,.061,h+.389*scale,.443*scale,.57*scale,.109*scale,'paintClay')
    rid.box(chimney,.061,h+.316*scale,.386*scale,.506*scale,.097*scale,'edge')
    for shift in (-.101,.101):
        rid.turn(chimney,.061+shift*scale,[(h+z*scale,r*scale)for z,r in ((.384,.093),(.475,.093),(.667,.072),(.683,.093),(.711,.089))],'paintOchre',14)
        rid.post(chimney,.061+shift*scale,h+.705*scale,.066*scale,.008*scale,'dark',n=14)
    n=max(3,round(w/(1.448*scale)))
    for k in range(n):
        x=-a+(k+.5)*w/n
        opening(detail,x,y,wall*.723,.629*scale,1.225*scale,scale,shutter=(i%2==1))
        door=k==n-2 if sign<0 else k==1
        opening(detail,x,y,1.121*scale if door else 1.445*scale,(.851 if door else .638)*scale,2.181*scale if door else 1.28*scale,scale,door)
        if door:
            for step,wd in enumerate([1.151,1.083]):
                detail.box(x,y-(.324-.101*step)*scale,(step*.044+.019)*scale,wd*scale,(.657-.195*step)*scale,.051*scale,'foot')
            for d in [-1,1]:
                detail.box(x+d*.524*scale,y-.136*scale,1.159*scale,.094*scale,.136*scale,2.267*scale,'edge')
                detail.box(x+d*.524*scale,y-.139*scale,2.287*scale,.148*scale,.171*scale,.151*scale,'light')
            for w0,z0 in [(1.24,2.391),(1.345,2.456)]:
                detail.box(x,y-.099*scale,z0*scale,w0*scale,.225*scale,.062*scale,'light')
        elif (i+(sign>0))%2==0 and (k%3==0):
            # Low wrought guard outside selected upper casements, with individual balusters.
            z=wall*.723-.683*scale
            detail.box(x,y-.206*scale,z,.933*scale,.314*scale,.083*scale,'foot')
            for p in range(7):
                xx=x+(p-3)*.138*scale
                detail.post(xx,y-.337*scale,z,.0151*scale,.412*scale,'bronze',n=7)
                detail.bead(xx,y-.337*scale,z+.187*scale,.032*scale,'bronze',n=8,m=5)
            detail.box(x,y-.337*scale,z+.408*scale,.902*scale,.051*scale,.045*scale,'bronze')
            for d in [-1.,1.]:
                detail.box(x+.414*d*scale,y-.17*scale,z+.411*scale,.031*scale,.34*scale,.041*scale,'bronze')
    for sig in (-1,1):
        # Side windows and boards are useful when leaving the privileged viewpoint.
        ix=len(detail.v)
        opening(detail,0,0,wall*.723,.47*scale,.91*scale,scale)
        opening(detail,0,0,1.412*scale,.42*scale,1.1*scale,scale)
        detail.xy_transform(ix,sig*pi*.5,x=sig*a)
        # Quoin joints and shadow line return around the corners of shallow stage wings.
        for q in range(13):
            z0=(.554+.351*q)*scale
            width=(.27 if q%2==0 else .183)*scale
            detail.box(sig*(a-.316*width),y-.044*scale,z0,width,.173*scale,.324*scale,'ivory' if q%2 else 'edge')
        b.box(sig*(a-.108*scale),y-.047,.5*wall,.201*scale,.116,wall,'edge')
    # A timber cornice along the top and separate returns around the stage wings.
    for j in range(max(8,round(w/(.282*scale)))):
        ct=max(8,round(w/(.282*scale)))
        xx=-w*.5+(j+.5)*w/ct
        rid.box(xx,y-.145*scale,wall-.201*scale,.092*scale,.174*scale,.088*scale,'wood')
        rid.box(xx,y-.185*scale,wall-.163*scale,.143*scale,.182*scale,.034*scale,'ivory')
    b.box(0.,y-.128*scale,wall-.258*scale,w+.194*scale,.12*scale,.069*scale,'edge')
    # Stage paving and a broken course of footing stones meet the door sill.
    cnt=max(5,round(w/(.716*scale)))
    for j in range(cnt):
        xx=-w*.5+(j+.5)*w/cnt
        detail.box(xx,y-.183*scale,.011,w/cnt-.011,.371*scale,.095,'walk3'if j%3 else'walk')
    detail.box(0,y-.093*scale,wall*.491,w+.137*scale,.136*scale,.048*scale,'light')
    assert u==ob['u'] and c==-ob['v']
    name=('南'if sign>0 else '北')+str(ob['row'])+' · '
    obj=b.flush(name+'墙心和浅楼身',WINGS,(c,u,F),bevel=.013*scale,segments=2)
    obj['墙长_m']=w;obj['墙厚_m']=depth;obj['补齐缺数']=ob['estimated']
    detail.flush(name+'木窗、窗扇和台阶',TILES,(c,u,F),bevel=.0031,segments=2,weighted=False)
    rid.flush(name+'屋脊和烟道',TILES,(c,u,F),bevel=.0062,segments=2,weighted=False)
def courses(ys,widths):
    # The stones get smaller towards the painting. The local taper follows the actual kerbs.
    rw=random.Random(818572);course=Batch()
    dims=['paveLo','paveMd','paveHi','paveMd','paveMd','paveHi','paveMd','paveMd']
    prev=0
    for k,(begin,end)in enumerate(zip(ys,ys[1:])):
        aw,bw=widths[k:k+2]
        count=round((end-begin)/(.38-.022*k))
        columns=round((aw+bw)/(.673-.056*k))
        for row in range(count):
            v0=(begin+(end-begin)*row/count)+.0038
            v1=(begin+(end-begin)*(row+1)/count)-.0038
            w0=aw+(bw-aw)*((v0-begin)/(end-begin))-.137
            w1=aw+(bw-aw)*((v1-begin)/(end-begin))-.137
            shift=.5 if prev%2 else 0.
            cuts=[0.]+[(p+shift+rw.uniform(-.105,.105))/columns for p in range(0 if shift else 1,columns)]+[1.]
            for a,b in zip(cuts,cuts[1:]):
                a=2*a-1;b=2*b-1
                pts=[(w0*a+.0046,v0),(w0*b-.0046,v0),(w1*b-.0046,v1),(w1*a+.0046,v1)]
                h=.0082+rw.uniform(-.0017,.0026)
                course.plan(pts,F-.054,.054+h,rw.choice(dims))
            prev+=1
    course.flush('街面 · 向消失点收小的铺石',FLOOR,bevel=.0048,segments=2)
def street():
    # A shrinking polygonal carriageway keeps the apparent centre continuous with the painted road.
    b=Batch()
    ys=[L.TOWN-1.799]+list(L.FACADES)+[L.BACK-.59]
    w=[12.146,12.119,10.288,8.512,6.49,4.611,3.121,2.959]
    for j in range(len(ys)-1):
        u,v=ys[j],ys[j+1];a,d=w[j],w[j+1]
        b.plan([(-a,u),(a,u),(d,v),(-d,v)],-.081,F+.078,'road')
        for sign in (-1,1):
            for k in range(12):
                x0=k/12.;x1=(k+1)/12.
                y0=u+(v-u)*x0+.008;y1=u+(v-u)*x1-.008
                t=(a+(d-a)*x0)*sign;q=(a+(d-a)*x1)*sign
                strip=.139*sign
                b.plan([(t-strip,y0),(t+strip,y0),(q+strip,y1),(q-strip,y1)],F-.11,.138,'walk')
    b.flush('透视街面 · 收分路缘',FLOOR,bevel=.006,segments=2)
    courses(ys,w)
def build():
    for g in (WINGS,GATES,TILES,DROP,FLOOR):C.layer(g,MAIN)
    for k,lab,col in [('paintWarm','金粉','d3ac7e'),('paintCream','浅灰','d8c9ac'),('paintCool','青灰','9ba499'),
                      ('paintClay','熟土','b77b56'),('road','街面','c8ab7b')]:
        P.surface(k,'画景　'+lab,col,.802,.233,'white_plaster_rough_01',2.048,.271,.002018)
    for k,lab,col in [('paintOchre','陶瓦','934f33'),('paintSlate','石板','646862'),('roofline','瓦口','b46949'),('edge','浅色檐条','e2cda8'),
                      ('shutter','木百叶','486158'),('glass','深窗','3b4547')]:
        P.surface(k,'画景　'+lab,col,.731 if k!='glass'else .32,.225,bump=.0026)
    for key,lab,col in [('paveLo','背阴','baaa91'),('paveMd','中间','c7b798'),('paveHi','石脊','cfc2a3')]:
        P.surface(key,'街面　'+lab,col,.693,.201,'worn_rock_natural_01',1.387,.256,.00184)
    glazing=C.PACK['glass']
    sh=next(n for n in glazing.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    for kk,col,rough in [('greenGlass','394944',.253),('reflectGlass','657267',.266),('darkGlass','2c302c',.346)]:
        P.surface(kk,'画景　口吹玻璃 · '+kk,col,rough,.26,bump=.00106,coat=.54)
    sh.inputs['Coat Weight'].default_value=.552
    sh.inputs['Coat Roughness'].default_value=.111
    sh.inputs['Specular IOR Level'].default_value=.564
    painted_skyline();street()
    for info in L.town_placements():
        if info['row']==1:arch(info['u'],-info['v'],'南门'if info['side']<0 else '北门')
        else:wing(info)