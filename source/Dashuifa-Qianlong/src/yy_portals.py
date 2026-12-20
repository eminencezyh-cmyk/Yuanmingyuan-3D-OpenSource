"""The three south portals, rear gate, lattice windows and carved arched hoods."""
from yy_detail import *
from yy_fabric import hole_spec, exterior

def lightcurve(rise,spring,u):
    return spring+rise*sqrt(max(0.,1.-u*u))
# Optional opening of the principal north/south doors. The arcuate portion stays
# seated in the stone intrados. The rectangular stiles pivot on the inner face.
HEAD=4.139
PIN=.039
OFFSET=.060
SLIT=.0034
def fanlight(kind):
    w,b,sp,r=hole_spec(kind)
    width=w*.5
    block(0,0,HEAD+.063,w-.009,.148,.103,timber)
    block(0,.078,HEAD+.046,w-.028,.021,.027,bronze)
    block(0,-.068,HEAD+.086,w-.013,.04,.051,wood)
    block(0,.103,HEAD+.004,w-.004,.038,.072,timber)
    block(0,.126,HEAD+.016,w-.018,.013,.012,bronze)
    sill_top=b+.009
    block(0,-.081,sill_top-.021,w+.021,.454,.042,timber)
    block(0,.036,sill_top-.01,w-.018,.027,.021,bronze)
    h=sp+r-.019-(HEAD+.1)
    block(0,.007,HEAD+.1+.5*h,.078,.144,h,timber)
    block(0,.085,HEAD+.1+.5*h,.017,.025,h-.031,bronze)
    for j in (-1,1):
        frame(j*width,0,0,0)
        def xp(t):return -j*t*width
        def height(t):return lightcurve(r,sp,1-t)
        panel=xp(.5);k=width/.965
        # Fixed, rebated stops ahead of the moving leaves limit the light leaking at the pivots.
        block(-j*.021,.102,(b+HEAD)*.5,.048,.039,HEAD-b+.005,timber)
        block(-j*.033,.126,(b+HEAD)*.5,.011,.012,HEAD-b-.027,bronze)
        arcpts=[(xp(.003+.994*i/32),height(.003+.994*i/32)-.016) for i in range(33)]
        poly=[(xp(.003),HEAD+.064),(xp(.997),HEAD+.064)]+arcpts[::-1]
        plate(poly,0,.102,wood)
        roll(arcpts,.034,.067,wood,.047,'b')
        roll(arcpts,.062,.016,bronze,.019,'r')
        for t in (.041,.962):
            h=height(t)-HEAD-.075
            block(xp(t),.014,HEAD+.055+h*.5,.051,.123,h,timber)
        h=max(HEAD+.198,sp-.079)
        for sign in (-1,1):
            scroll(panel+sign*.143*k,.057,h,.136*k,.117,.03,bronze,sign,0,1.1)
            leaf(panel,.055,h,sign*.199*k,.243,.052,.045,bronzelight,sign*.027,True)
        blossom(panel,.078,h+.015,.105*k,bronzelight,8,gold,True)
        for z in (.855,2.491,4.037):
            # Pinned knuckle and the fixed half of each strap.
            cyl(-j*PIN,OFFSET,z-.077,.009,.154,bronze,14)
            for vert in (-1,1):
                cyl(-j*PIN,OFFSET,z+.061*vert-.018,.015,.036,bronzelight,16)
                orb(-j*PIN,OFFSET,z+.082*vert,.013,.013,.009,bronze,12,6)
                block(-j*.019,-OFFSET,z+.061*vert,.046,.021,.025,bronze)
        frame()

def hinge_leaf(kind,j):
    w=hole_spec(kind)[0]*.5
    lo=len(g.pts)
    leaf_face(kind,j)
    # Use the real limiting vertices of the stiles, not just the nominal width.
    vals=[-j*p[0] for p in g.pts[lo:]]
    x0,x1=min(vals),max(vals)
    extent=w-PIN-SLIT
    for k,(x,y,z) in enumerate(g.pts[lo:],lo):
        a=.0015+(-j*x-x0)/(x1-x0)*(extent-.0015)
        # Ease the meeting stiles back to the swept radius, leaving a narrow closed seam.
        if y<OFFSET:a=min(a,sqrt(extent**2-(y-OFFSET)**2))
        g.pts[k]=(-j*a,y-OFFSET,.015+z*(1.-.015/HEAD))
    for z in (.855,2.491,4.037):
        cyl(0,0,z-.037,.015,.074,bronzelight,16)
        block(-j*.106,.009,z,.21,.016,.046,bronze)
        for t in (.046,.128,.186):
            orb(-j*t,.002,z,.01,.008,.01,bronzelight,10,5)
def meeting_strip(kind):
    # Projecting astragal travels on the left stile, closing the direct light path
    # across the central clearance without reducing running clearance on opening.
    w,bot,_,_=hole_spec(kind)
    h=HEAD-.056-(bot+.028)
    mid=bot+.028+h*.5;u=w*.5-PIN
    block(u-.032,.147,mid,.018,.067,h,wood)
    block(u-.012,.196,mid,.061,.035,h+.009,timber)
    block(u-.012,.217,mid,.046,.012,h-.016,wood)
    block(u-.012,.227,mid,.013,.012,h-.036,bronze)
    for j in (-1,1):
        block(u-.012+j*.0235,.219,mid,.008,.01,h-.024,bronzelight)
    for z in (.773,2.365,3.999):
        block(u-.012,.222,z,.057,.019,.052,bronze)
        orb(u-.012,-.235,z,.017,.009,.017,bronzelight,9,5)
def drive_leaf(o,ctrl,t,j):
    o['转轴位置']='门背立轴。调整同门上亮的 open_deg'
    f=o.driver_add('rotation_euler',2);d=f.driver
    v=d.variables.new();v.name='angle'
    v.targets[0].id=ctrl;v.targets[0].data_path='["open_deg"]'
    d.type='SCRIPTED'
    d.expression='%.12f%+.12f*min(86,max(0,angle))'%(t+pi*.5,-j*pi/180.)
def leaf_face(kind,j):
    # Each leaf has a local origin on its own hinge. The door frames follow the arc.
    w,bot,sp,r=hole_spec(kind)
    gate=kind in ('gate','rear')
    lower=kind=='sidegate'
    width=w*.5
    panel=-j*width*.5
    y=0.
    def xp(t):return -j*t*width
    def height(t):return lightcurve(r,sp,1-t)
    def shape(t0,t1,z,margin):
        return [(xp(t0),z),(xp(t1),z)]+[(xp(t),height(t)-margin) for t in (t1-(t1-t0)*i/20 for i in range(21))]
    start=(1.78 if lower else bot+.087)
    if gate:
        block(panel,0,(bot+HEAD)*.5,width-.005,.097,HEAD-bot-.005,wood)
    else:
        if lower:
            block(panel,y,(bot+start)*.5,width-.008,.087,start-bot-.01,wood)
        plate(shape(.014,.985,start-.018,.021),y,.031,glass)
        n=4 if kind=='wing' else 3
        for k in range(n):
            t0=k/n;t1=(k+1)/n
            m=9 if lower else 11
            step=(sp-start)/m
            for i in range(m):
                if (5*i+3*k+int(j)+int(width*80))%11 in (0,1,6):
                    block(xp((t0+t1)*.5),.018,start+(i+.5)*step,width/n-.015,.006,step-.015,pane)
            if k>0:
                high=height(t0)
                block(xp(t0),.023,(high+start)*.5,.018,.039,high-start-.029,bronze)
                block(xp(t0),-.022,(high+start)*.5,.018,.024,high-start-.03,timber)
        for i in range(m+1):
            block(panel,.026,start+i*step,width-.027,.041,.024 if i%3==0 else .016,timber if i%3==0 else bronze)
            block(panel,-.023,start+i*step,width-.027,.026,.026 if i%3==0 else .017,wood)
        # Bars in the shaped transom terminate against the inner glazing rebate.
        for i in (1,2):
            f=i/3
            t=1-sqrt(1-f*f)
            block(xp((t+1)/2),.029,sp+f*r,(1-t)*width,.034,.0148,bronze)
            block(xp((t+1)/2),-.019,sp+f*r,(1-t)*width,.022,.015,wood)
    for t in (.035,.965):
        h=HEAD-.003 if gate else height(t)
        block(xp(t),.007,(bot+h)*.5,.041 if not gate else .067,.113,h-bot,wood if not gate else timber)
        block(xp(t),.064,(bot+h)*.5,.014,.011,h-bot-.015,bronze)
    block(panel,.008,bot+.053,width-.003,.103,.104,wood)
    if gate:
        block(panel,.012,HEAD-.044,width-.006,.114,.071,timber)
        block(panel,.065,HEAD-.046,width-.014,.017,.026,bronze)
    else:
        path=[(xp(i/30),height(i/30)-.025) for i in range(31)]
        roll(path,.018,.074,wood,.053,'b')
        roll(path,.065,.017,bronze,.014,'r')
    if lower:
        z=(bot+start)*.5
        border(panel,.047,z,width-.123,start-bot-.169,.038,bronzelight,.063,'b')
        border(panel,.047,z,width-.199,start-bot-.239,.021,timber,.048,'b')
        for sign in (-1,1):
            scroll(panel+sign*.071,.061,z+.044,.105,.164,.026,bronze,sign,.72,1.21,14)
            leaf(panel,.066,z+.062,sign*.125,.295,.04,.043,bronzelight,-sign*.044,True)
            leaf(panel,.065,z-.105,sign*.133,-.177,.057,.031,bronze,sign*.031,True)
        blossom(panel,.081,z-.102,.079,bronzelight,6,gold)
    if gate:
        # Long carved panels, vase-and-rose reliefs and a short crown panel on each leaf.
        k=width/.965
        for sign in (-1,1):
            for center,hh in ((1.51,1.612),(3.236,1.635)):
                xx=panel+sign*width*.367
                pts=[(panel,center+hh*.5),(xx-sign*.076,center+hh*.5),(xx,center+hh*.5-.064),
                     (xx,center+hh*.23),(xx-sign*.045,center+.21),(xx-sign*.057,center),
                     (xx-sign*.044,center-.161),(xx,center-.371),(xx,center-hh*.5+.073),
                     (xx-sign*.066,center-hh*.5),(panel,center-hh*.5)]
                roll(pts,.047,.043,bronze,.044,'s')
                roll([(panel+(a-panel)*.909,center+(b-center)*.953) for a,b in pts],.057,.018,bronzelight,.014,'r')
                for v in (-1,1):
                    scroll(panel+sign*.102*k,.059,center+v*.461,.126*k,v*.202,.032,wood,sign,-pi*.52,1.29,13)
                    leaf(panel,.063,center+.031*v,sign*.187*k,v*.283,.053,.059,bronze,-.049*sign,True,True)
                    leaf(panel,.063,center+.081*v,sign*.049*k,v*.342,.05,.046,bronzelight,.022*sign,True)
        for c in (1.51,3.236):
            blossom(panel,.078,c,.105*k,bronzelight,8,gold,True)
        block(panel,.059,2.365,width-.046,.059,.088,wood)
        block(panel,.078,2.36,width-.135,.036,.019,bronzelight)
    if gate or lower:
        # The inner face is plainer than the exterior. The raised panels tie into the rail.
        frame(panel,.045,0,pi)
        for z,h in (((1.51,1.61),(3.236,1.63)) if gate else (((bot+start)*.5,start-bot-.182),)):
            border(0,.004,z,width-.157,h,.057,timber,.098,'b')
            border(0,.011,z,width-.225,h-.078,.021,bronze,.067,'b')
            blossom(0,.003,z,width*.14,wood,8,bronzelight)
        if gate:
            block(0,.006,2.365,width-.046,.042,.104,timber)
            block(0,.011,.666,width-.046,.037,.048,bronze)
        handle=(xp(.779 if gate else .841)-panel)*-1
        block(handle,-.014,1.908,.099,.086,.147,bronze)
        orb(handle,-.047,1.908,.045,.037,.046,bronzelight,11,6)
        g.arc(handle,-.078,1.862,.046,.062,.009,bronze,0,tau,16)
        frame()
        x=xp(.779 if gate else .841)
        # Dovetail the pull through the glazing rail into a separate shaped copper plate.
        plate(corner(x,1.908,.116,.18,.029),.039,.081,bronze)
        orb(x,-.081,1.908,.059,.039,.062,bronzelight,12,6)
        g.arc(x,-.116,1.854,.047,.066,.011,gold,0,tau,19)
        for z in (.85,2.496,4.078):
            block(xp(.123),.051,z,width*.227,.038,.044,bronze)
            orb(xp(.211),-.071,z,.013,.01,.013,bronzelight,8,4)
def surround(kind):
    w,b,sp,r=hole_spec(kind)
    gate=kind in ('gate','rear','sidegate')
    major=kind=='gate'
    sm=kind=='pair'
    k=.81 if sm else (1.12 if major else 1.)
    for j in (-1,1):
        x=j*(w*.5+.165*k)
        h=sp-b
        block(x,.087,b+h*.5,.303*k,.249,h+.008,stone)
        block(x,.211,b+h*.498,.194*k,.045,h-.455,marble)
        border(x,.229,b+h*.5,.169*k,h-.611,.026,cream,.015)
        for sign in (-1,1):
            block(x+.13*k*sign,.218,b+.5*h,.026*k,.069,h-.33,lite)
        cornice(x,-.011,b,.295*k,[(0,.087,.306),(.091,.087,.307),(.136,.039,.288),(.191,.008,.26),(.234,.021,.295),(.269,.033,.284),(.291,0,.238)],lite)
        cornice(x,0,sp-.287,.284*k,[(0,0,.252),(.041,.025,.253),(.084,.026,.264),(.13,.055,.276),(.158,.067,.302),(.19,.036,.281),(.222,.068,.315),(.282,.077,.317),(.299,.063,.291)],stone)
        # Small incised line on the inner arris of the jamb.
        block(j*(w*.5+.021),.087,b+h*.5,.046,.182,h,limestone)
    for wid,ri,d,th,m,style in ((.015,.024,.042,.075,deep,'b'),(.085,.096,.165,.103,lite,'s'),(.168,.164,.204,.112,stone,'r'),(.281,.257,.141,.105,lite,'b')):
        path=oval(0,sp,w*.5+wid*k,r+ri*k,34,0,pi)
        roll(path,d,th*k,m,.091*k,style)
    if not gate:
        p=w+.691*k
        cornice(0,0,b-.201,p,[(0,-.085,.155),(.051,-.043,.22),(.093,0,.318),(.158,.038,.341),(.189,.02,.312),(.206,.011,.225)],lite)
        # Upside-down escutcheon with an inset relief on the spandrel beneath the glass.
        s=p*.5-.134
        poly=[(-s,.822),(s,.822),(s,.686),(.828*s,.656),(.714*s,.524),(.308*s,.53),(.167*s,.47),(0,.43),
              (-.167*s,.47),(-.308*s,.53),(-.714*s,.524),(-.828*s,.656),(-s,.686)]
        plate(poly,.089,.202,limestone)
        contour(poly,.198,.052,lite,.043,'b')
        for j in (-1,1):
            leaf(0,.203,.6,j*.623*s,.146,.074,.046,lite,j*.021,True)
            scroll(j*.476*s,.206,.684,.193*s,.106,.042,stone,j,.16,1.03,11)
        blossom(0,.223,.631,.109,lite,7)
def bonnet(kind):
    """Crest sweeps over the opening, with carved drops either side of the springing."""
    w,b,sp,r=hole_spec(kind)
    big=kind=='gate'
    wing=kind in ('wing','flank','pair')
    k=.756 if kind=='pair' else (.93 if kind=='flank' else 1.)
    q=w*.5
    # Path from crown to the right return, then back along the intrados.
    xx=q+.68*k
    h=1.796 if big else (1.07 if wing else 1.30)
    a=r+.355*k
    back=[(0,h),(.241*k,h-.047),(.429*k,h-.193),(.681*k,h-.205),(.86*k,h-.285),
          (q+.166*k,h-.287),(q+.229*k,h-.419), (q+.428*k,h-.539),(xx-.079,h-.628),
          (xx-.107,.224*k),(xx-.075,.146*k),(xx,.056*k),(xx-.068,-.121*k),(q+.102*k,-.091*k)]
    if wing:
        back=[(0,h),(.342*k,h-.042),(.501*k,h-.078),(.68*k,h-.093),(.827*k,h-.153),
              (q+.309*k,.682*k),(xx-.092,.577*k),(xx-.069,.428*k),(xx-.042,.193*k),(xx,.086*k),
              (xx-.047,.021*k),(xx-.188,-.047*k),(q+.156*k,-.071*k)]
    back += [(q+.111*k,0)]+[(x,z) for x,z in oval(0,0,q+.121*k,r+.095*k,18,0,pi*.5)[1:]]
    poly=move(mirrorhalf(back),0,sp)
    plate(poly,.088,.217,limestone if big else marble)
    contour(poly,.199,.069*k,lite,.055,'b')
    path=oval(0,sp,q+.329*k,r+.315*k,40,0,pi)
    roll(path,.198,.081*k,stone,.088,'s')
    for j in (-1,1):
        x=j*(q+.161*k)
        scroll(x,.24,sp+.114*k,.244*k,.241*k,.089*k,lite,j,1.54,1.24,20)
        scroll(j*(q+.498*k),.196,sp+.327*k,.205*k,.262*k,.057*k,stone,j,1.82,1.08,18)
        # Outer acanthus crest and small leaves appearing from the upper edge of the arch.
        ctrl=[(.092,sp+r+.191*k),(.28,sp+r+.39*k),(.673*k,sp+r+.489*k),
              (q+.16*k,sp+.539*k),(q+.282*k,sp+.541*k),(q+.436*k,sp+.194*k),(q+.427*k,sp+.015*k)]
        roll([(x*j,z) for x,z in route(ctrl,6)],.232,.074*k,lite,.087,'b')
        for n in range(5):
            t=(n+.29)/5
            x=.116*k+(q+.112*k)*t
            z=sp+r+.183*k+.089*k*sin(pi*t)-(.319*k+r*.44)*t*t
            leaf(j*x,.246,z,j*k*(.099+.132*t),k*(.313-.176*t),k*.077,k*.117,stone,-j*.061*k,True,True)
        if not wing:
            for n in range(4):
                X=j*(q+.583*k+.059*k*sin(n*.97))
                z=sp+.342*k-.232*n*k
                leaf(X,.182,z,j*.141*k,-.341*k,.094*k,.132*k,stone,-j*.104*k,True,True)
                leaf(X,.19,z,-j*.112*k,-.298*k,.075*k,.126*k,lite,j*.082*k,True)
                orb(X,-.228,z-.186*k,.081*k,.103*k,.117*k,marble,10,5)
            blossom(j*(q+.472*k),.289,sp+.263*k,.146*k,cream,7)
    if wing:
        palmette(0,.267,sp+r+.024,.33*k,.321*k,lite,7)
        for j in (-1,1):
            scroll(j*.23*k,.24,sp+r+.386*k,.209*k,.136*k,.056*k,stone,j,1.89,1.13)
    else:
        h0=sp+r+.27
        for j in (-1,1):
            scroll(j*.39,.246,h0+.283,.324,.236,.064,stone,j,-.189,1.16,17)
            for k1 in range(3):
                leaf(j*.061,.249,h0+.034*k1,j*(.541-.127*k1),(.356+.15*k1)*(1.08 if big else .82),.13,.182,lite,-j*.048,True,True)
        blossom(0,.327,h0,.247 if big else .191,cream,8,stone,True)
        palmette(0,.24,h0+.169,.27 if big else .18,.447 if big else .283,stone,7)
        blossom(0,.241,sp+h-.118,.187 if big else .147,lite,6)
def assemble_portals():
    for i in range(3):
        group(('Y04　远瀛观 · 雕门与格扇','Y05　远瀛观 · 门础与券柱','Y06　远瀛观 · 石券与卷叶窗楣')[i])
        for name,face,l,h,openings in exterior():
            for k,(x,kind) in enumerate(openings):
                w=hole_spec(kind)[0]
                title=f'{name} · {1+k}'
                if i==0:
                    hinged=kind in ('gate','rear')
                    if hinged:
                        ctrl=at(('arch',kind),title+' · 上亮与门轴',partial(fanlight,kind),face,x,-.221)
                        ctrl['open_deg']=0.
                        strip=at(('meeting',kind),title+' · 中缝盖条',partial(meeting_strip,kind),face,x-w*.5+PIN,-.221-OFFSET)
                        drive_leaf(strip,ctrl,face[2],-1)
                        strip['构件用途']='门扇中缝压条，随左扇转动'
                        ctrl.id_properties_ui('open_deg').update(default=0.,min=0.,max=86.,soft_min=0.,soft_max=86.,description='两扇向内转动。度数取 0 至 86，可插入关键帧')
                        ctrl['开合']='调整 open_deg 后两扇同时开启。上部弧形门心留在石券内。分缝与合页按可动构造推拟。'
                    for j,b in ((-1,'左扇'),(1,'右扇')):
                        if hinged:
                            o=at(('leaf',kind,j),title+' · '+b,partial(hinge_leaf,kind,j),face,x+j*(w*.5-PIN),-.221-OFFSET)
                            drive_leaf(o,ctrl,face[2],j)
                        else:
                            o=at(('leaf',kind,j),title+' · '+b,partial(leaf_face,kind,j),face,x+w*j*.5,-.221)
                            o['转轴位置']='外侧铰链定位，连弧顶供拆件编辑'
                        o['构件用途']='门扇' if kind in ('gate','rear','sidegate') else '窗扇'
                elif i==1:at(('jamb',kind),title+' · 柱框',partial(surround,kind),face,x)
                else:at(('hood',kind),title+' · 券上花冠',partial(bonnet,kind),face,x)
