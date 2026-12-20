"""Load-bearing stone envelope, recessed masonry, interior and forecourt."""
from yy_detail import *

GROUND=((-END,0),(-RETURN,0),(-RETURN,CENTRE),(RETURN,CENTRE),
        (RETURN,0),(END,0),(END,SIDE),(RETURN,SIDE),(RETURN,BACK),
        (-RETURN,BACK),(-RETURN,SIDE),(-END,SIDE))
def offset(shape,k):
    out=[]
    for i,(x,y) in enumerate(shape):
        x1,y1=shape[(i+1)%len(shape)]
        l=math.hypot(y1-y,x1-x)
        out.append(((y1-y)/l,(x-x1)/l))
    return [(x+k*(out[i][0]+out[i-1][0]),y+k*(out[i][1]+out[i-1][1])) for i,(x,y) in enumerate(shape)]
def course(profile,m):
    skin([[(x,y,z) for x,y in offset(GROUND,k)] for z,k in profile],m,True,False,False)
def masonry():
    # The masonry continues under hollows and the central projection as one plinth.
    prism(offset(GROUND,.017),-.033,FLOOR-.023,limestone)
    prism(offset(GROUND,.011),FLOOR-.024,FLOOR-.001,stone)
    course([(-.018,.172),(.054,.172),(.059,.165),(.112,.165),(.153,.137),(.159,.109),(.19,.108),(.195,.048)],stone)
    course([(.178,.044),(.2,.055),(.369,.055),(.383,.078)],limestone)
    course([(.361,.055),(.39,.113),(.421,.129),(.436,.171),(.483,.171),(.496,.10),(.525,.091),(.532,-.021)],lite)
    # Ceiling, attic support and deep projecting classical cornice, continuous at the returns.
    prism(offset(GROUND,-.026),CEILING-.023,6.999,limestone)
    course([(5.665,-.022),(5.679,.061),(5.714,.075),(5.722,.088),(5.773,.088),(5.787,.121),(5.836,.122),(5.872,.15)],stone)
    course([(5.841,.104),(5.89,.164),(5.968,.165),(5.978,.123),(6.09,.118),(6.123,.142)],marble)
    course([(6.095,.116),(6.129,.181),(6.184,.185),(6.214,.152),(6.253,.146)],lite)
    course([(6.228,.132),(6.276,.187),(6.316,.198),(6.36,.235),(6.388,.241)],stone)
    course([(6.35,.211),(6.41,.269),(6.455,.27),(6.471,.222),(6.537,.223)],deep)
    course([(6.527,.217),(6.557,.299),(6.572,.326),(6.591,.364),(6.615,.417),(6.644,.466),(6.684,.475),(6.711,.471)],marble)
    course([(6.704,.459),(6.746,.531),(6.863,.531),(6.875,.521),(6.887,.409),(6.92,.421)],lite)
    course([(6.89,.403),(6.927,.438),(6.941,.47),(6.985,.472),(7.004,.432),(7.004,-.08)],stone)
    prism(offset(GROUND,-.031),6.996,7.086,slate)
def terrace():
    # Narrow, staggered paving within the U. The joining terrace is the shared site datum.
    rng=random.Random(1783)
    n=21
    for i in range(n):
        a=-RETURN+i*2*RETURN/n
        v=0.
        while v<CENTRE-.014:
            dl=min(CENTRE-v,.79 if v or i%2==0 else .395)
            cube(a+RETURN/n,v+dl*.5,-.012,2*RETURN/n-.005,dl-.005,.052+rng.uniform(-.002,.002),rng.choice((marble,stone,stone,limestone)))
            v+=dl
    for j in (-1,1):
        cube(j*(RETURN-.285),1.501,.021,.331,2.99,.024,limestone)
def entry(rear=False):
    # The western and eastern mates of each stone are cut to equal widths.
    length=3.39 if rear else 13.52
    n=3 if rear else 11
    landing=.58 if rear else 1.426
    tread=.355 if rear else .388
    for k in range(3):
        h=FLOOR*(k+1)/3
        length_k=length-.092*k
        front=landing+(2-k)*tread
        back=front-tread+.003 if k<2 else -.04
        for i in range(n):
            x=length_k*((i+.5)/n-.5)
            w=length_k/n-.0035
            xrun(x,0,w,front,[(back-front,-.011),(-.037,-.011),(-.037,h-.074),(-.009,h-.063),(.008,h-.045),(.01,h-.019),(-.009,h),(back-front,h)],stone if i%3 else marble)
    for j in (-1,1):
        x=j*(length*.5+.048)
        span=landing+tread*2
        block(x,landing*.5,FLOOR*.5,.187,landing,FLOOR,stone)
        # Low stepped-stone rakes on the two outer margins.
        prof=[(landing-.014,.001),(span+.031,.001),(span+.031,.179),(landing-.014,.548)]
        skin([[(x+dx,-d,z) for d,z in prof] for dx in (-.092,.092)],stone,True,True,False,True)
def hole_spec(kind,w=None):
    # clear stone aperture, lower edge, springing, arch rise
    return {
     'gate':(1.93,FLOOR,4.465,.581),'sidegate':(1.37,FLOOR,4.358,.428),
     'rear':(1.63,FLOOR,4.334,.501),'wing':(1.488,WINDOW_SILL,4.32,.361),
     'flank':(1.281,WINDOW_SILL,4.32,.371),'pair':(1.071,WINDOW_SILL,4.226,.352),
     'inner':(1.419,FLOOR,3.65,.389),'open':(2.385,FLOOR,4.33,.351)}[kind]
def arched_fill(x,y,w,spring,rise,top,ext=0):
    width=.5*w+ext
    return [(x+width*cos(a),y,spring+rise*sin(a)) for a in (pi*(1-k/30) for k in range(31))]+[(x+width,y,top),(x-width,y,top)]
def wall_run(length,depth,openings,inside=False):
    """Full wall with true through arches, soffits and splayed inner jambs."""
    a=-length*.5
    edge=.148 if not inside else .06
    throat=.251
    previous=0.
    top=CEILING+.01
    for x,kind in tuple(openings)+((length*.5,None),):
        w,bottom,spring,rise=hole_spec(kind) if kind else (0.,FLOOR,0.,0.)
        r=x-w*.5
        end=edge if kind else 0.
        if r-a-previous-end<-.001:raise ValueError((length,depth,openings,r-a-end-previous))
        if r-a>.001:
            poly=[(a,0),(r,0),(r,throat),(r-end,depth),(a+previous,depth),(a,throat)]
            prism(poly,FLOOR-.014,top,marble if not inside else limestone)
        if not kind:break
        a=x+w*.5
        previous=edge
        if bottom>FLOOR:
            prism([(r,0),(a,0),(a,throat),(a+edge,depth),(r-edge,depth),(r,throat)],FLOOR-.014,bottom,marble)
        rings=[arched_fill(x,q,w,spring,rise,top,e) for q,e in ((0,0),(throat,0),(depth,edge))]
        skin(rings,marble if not inside else limestone,True,True,False,True)
        # The keystone radial inside cut follows the real opening, including back reveals.
        frame(x,depth,0,pi)
        p=oval(0,spring,w*.5+edge+.038,rise+.055,27,0,pi)
        roll(p,.011,.114,stone,.063,'b')
        frame()
        for j in (-1,1):
            block(x+j*(w*.5+edge+.077),-depth-.021,(bottom+spring)*.5,.154,.108,spring-bottom+.043,stone)
            block(x+j*(w*.5+edge+.077),-depth-.042,spring-.041,.231,.137,.127,cream)
            if bottom>FLOOR:
                block(x,-depth-.024,bottom-.029,w+2*edge+.345,.218,.094,lite)
def exterior():
    # tuple elements are orientation, total length, masonry thickness, and local aperture axes.
    spans=[
    ('南 · 正殿',(0,CENTRE,0),2*RETURN,MID_IN-CENTRE,((-GATE_AXIS,'sidegate'),(0,'gate'),(GATE_AXIS,'sidegate'))),
    ('北 · 明间',(0,BACK,pi),2*RETURN,BACK-REAR_IN,((-GATE_AXIS,'wing'),(0,'rear'),(GATE_AXIS,'wing')))]
    for j,title in ((-1,'西'),(1,'东')):
        a=j*pi/2
        spans+= [
        (title+' · 亭前',(j*BAY,0,0),END-RETURN,SOUTH_IN,((0.,'wing'),)),
        (title+' · 亭后',(j*BAY,SIDE,pi),END-RETURN,SIDE-REAR_IN,((0.,'wing'),)),
        (title+' · 内转角',(j*RETURN,(CENTRE+SOUTH_IN)/2,-a),CENTRE-SOUTH_IN,WING-RETURN,((j*((CENTRE+SOUTH_IN)/2-3.166),'flank'),)),
        (title+' · 外山面',(j*END,(SOUTH_IN+REAR_IN)/2,a),REAR_IN-SOUTH_IN,END-WING_END,tuple(sorted((j*(v-(SOUTH_IN+REAR_IN)/2),k) for v,k in ((3.166,'flank'),(11.173,'pair'),(13.636,'pair')))))]
    return spans
def fabric():
    group('Y01　远瀛观 · 须弥台与折线檐口')
    place('envelope','观 · 转角叠涩与压檐',masonry)
    place('court','观 · 凹口白石庭',terrace)
    at('entry','观 · 明殿三级踏跺',entry,(0,CENTRE,0),bev=.004)
    at('rear-step','观 · 后券至散水',partial(entry,True),(0,BACK,pi),bev=.004)
    group('Y02　远瀛观 · 厚墙与喇叭券洞')
    for name,f,l,h,openings in exterior():
        at(('wall',l,h,openings),'砌体 · '+name,partial(wall_run,l,h,openings),f)
    group('Y03　远瀛观 · 明堂与侧廊之间')
    for j in (-1,1):
        face=(j*ROOM,(MID_IN+REAR_IN)/2,-j*pi*.5)
        op=[(j*((MID_IN+REAR_IN)/2-v),k) for v,k in ((7.76,'inner'),(12.358,'open'),(16.931,'inner'))]
        at(('screen',j),'观 · 曲尺过厅与穿堂',partial(wall_run,REAR_IN-MID_IN,WING-ROOM,sorted(op),True),face)
        place('join','观 · 翼部转角承重墙',lambda:cube(0,0,(CEILING+FLOOR)*.5,WING-RETURN,MID_IN-CENTRE,CEILING-FLOOR+.012,marble),j*(RETURN+WING)*.5,(CENTRE+MID_IN)*.5)
