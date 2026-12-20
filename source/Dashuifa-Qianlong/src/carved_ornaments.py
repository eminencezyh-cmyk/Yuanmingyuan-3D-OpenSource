"""Tower cartouches and the canopy bearers, after prints XV and XVI.

Dimensions in metres in the current craft frame. Each casting is closed
including the submerged backs of the strokes. The caller owns the frame,
materials, collection and flush, including the unchanged curtain fittings.
"""
from math import sin, cos, pi, sqrt
import numpy as np
from hunt_mesh import Cast, X, Y, Z, vec, arc, cinterp, unit, profile


class _Carving(Cast):
    """Reflect a whole sculpt, reversing the winding only once."""
    def __init__(self, g, sign):
        super().__init__(g, dict(index=17, scale=1.))
        self.sign = sign

    def add(self, v, f, m, smooth=True):
        if self.sign < 0:
            v = vec(v) * (-1., 1., 1.)
            f = [face[::-1] for face in f]
        super().add(v, f, m, smooth)


def _sheet(at, a, b, m):
    """Close a curved rectangular field with a reverse and a thin rim."""
    n, k = a.shape[:2]
    size = n*k
    grid = np.arange(size).reshape(n,k)
    q = np.stack((grid[:-1,:-1],grid[1:,:-1],grid[1:,1:],grid[:-1,1:]),axis=2).reshape(-1,4)
    edge = np.r_[grid[:-1,0],grid[-1,:-1],grid[:0:-1,-1],grid[0,:0:-1]]
    e2 = np.roll(edge,-1)
    f = np.vstack((q,q[:,::-1]+size,np.column_stack((e2,edge,edge+size,e2+size))))
    v = np.vstack((a.reshape(-1,3),b.reshape(-1,3)))
    # The grid may open out in either direction across the figure.
    x,y,z,w = (v[f[:,k]]-v[0] for k in range(4))
    if np.sum(x*(np.cross(y,z)+np.cross(z,w))) < 0:
        f = f[:,::-1]
    at.add(v,f,m)


# X, mid-height, vertical radius, depth of the high point from the ground.
# Narrow the peduncle and arch the shoulder, then turn down to the mouth.
_FISH = [
    (-.869,3.091,.021,.065),(-.775,3.061,.071,.086),
    (-.658,3.089,.098,.109),(-.526,3.170,.131,.142),
    (-.365,3.254,.178,.180),(-.162,3.290,.222,.211),
    ( .032,3.277,.247,.231),( .205,3.228,.266,.233),
    ( .398,3.148,.252,.213),( .572,3.092,.222,.186),
    ( .737,3.067,.168,.142),( .851,3.043,.093,.098),
    ( .912,3.033,.044,.053),( .924,3.029,.013,.019)
]


def _fish_body(at, y):
    g = at.g
    def surf(x, h, d=0.):
        # Record a tool path directly on the ellipsoid. h is relative to
        # local body height, so the scales contract with the tail.
        z, r, depth = profile(np.asarray(x), _FISH)
        depth = .5*((depth-.041)+(depth+.041)*np.sqrt(np.maximum(0.,1.-h*h)))
        return np.stack((x, y-depth-d, z+h*r), axis=-1)

    x = np.linspace(-.869,.924,52)
    z, r, d = profile(x, _FISH)
    c,s = arc(20)
    rings = (np.column_stack((x,y-(d-.041)*.5,z))[:,None,:] +
             (c[None,:]*((d+.041)*.5)[:,None])[:,:,None]*Y +
             (s[None,:]*r[:,None])[:,:,None]*Z)
    at.skin(rings, g.stone)

    # The free margin of each scale faces the tail. Stagger each tier and
    # let the strokes disappear beneath the next scale at the two corners.
    for j in range(-3,4):
        for k in range(11):
            q = (k+.5*(j%2))/10
            x0 = -.656+.994*q
            if x0 > .337 or abs(j) > 1+q*4.3:
                continue
            t = np.linspace(-1,1,7)
            h = (j+t*.94)*.205
            xx = x0-.0505*np.sqrt(1.-t*t) + .026*h
            pts = surf(xx,h,-.0026)
            taper = min(1., .386+2.04*q)
            at.tube(pts,vec([.003,.008,.011,.012,.011,.008,.003])*taper,g.lite,
                    5,1,norm=Y,depth=vec([.004,.009,.013,.014,.013,.009,.004])*sqrt(taper))

    def stroke(hp,width,m,shift=.0):
        p = cinterp(hp,3)
        at.tube(surf(p[:,0], p[:,1],shift),cinterp(width,3),m,7,1,norm=Y)

    # Operculum and cheek. The engraved lines follow the same local surface.
    stroke([(.455,.882),(.381,.571),(.333,.225),(.359,-.315),(.510,-.804)],
           [.005,.018,.022,.021,.004],g.lite)
    stroke([(.485,.756),(.429,.387),(.403,-.074),(.437,-.456),(.528,-.729)],
           [.005,.012,.014,.013,.004],g.limestone,-.003)
    stroke([(.523,.609),(.585,.705),(.688,.684),(.784,.511)],
           [.006,.019,.016,.003],g.lite)
    stroke([(.685,-.294),(.764,-.317),(.851,-.216),(.905,-.055)],
           [.003,.012,.013,.005],g.deep,.002)
    stroke([(.698,-.401),(.774,-.486),(.851,-.464),(.917,-.241)],
           [.004,.016,.022,.011],g.lite)
    stroke([(.704,-.24),(.797,-.108),(.856,.079),(.915,.162)],
           [.004,.017,.019,.014],g.cream,.002)

    # Pitch the eye tangent to the cheek rather than aiming straight out.
    center = surf(.628,.275,-.005)
    forward = unit((.24,-.946,.225))
    right = unit(np.cross(Z,forward))
    up = np.cross(forward,right)
    at.oval(center,.080*right,.074*up,.035*forward,g.limestone,14,6)
    at.ring(center,.061*right,.057*up,forward,
            [(-.004,1.13,g.stone),(.018,1.24,g.cream),(.033,.993,g.lite),
             (.028,.815,g.stone),(.008,.787,g.deep)],16)
    at.oval(center+.025*forward,.041*right,.041*up,.019*forward,g.deep,12,5)
    at.oval(surf(.807,.326,-.002),.020*right,.012*up,.011*forward,g.deep,9,4)
    # A short, recurved barbel passes down into the wave trough.
    at.tube([(.84,y-.078,3.031),(.946,y-.069,3.035),(1.010,y-.055,2.981),
             (1.048,y-.044,2.895),(1.148,y-.037,2.863),(1.199,y-.027,2.912)],
            [.012,.021,.017,.014,.009,.003],g.cream,6,3,norm=Y,
            depth=[.018,.032,.041,.047,.044,.032])


def _fins(at,y):
    g = at.g
    def fan(spines,ma=g.stone,tall=False):
        # Each lobe consists of diverging, overlapping ribs with lenticular
        # sections. The ridge of the ray stays on the convex face.
        field = np.stack([cinterp(q,2) for q in cinterp(spines,4)])
        field = np.stack((field[:,:,0],y-field[:,:,2],field[:,:,1]),axis=2)
        _sheet(at,field-.014*Y,field+.013*Y,ma)
        for i,path in enumerate(cinterp(spines,2)):
            pts = np.column_stack((path[:,0],y-path[:,2],path[:,1]))
            r = np.array([.032,.060,.060,.046,.017])*(.853 if tall else 1.)
            d = np.array([.033,.048,.047,.035,.015])
            if not tall:
                d = np.maximum(d,path[:,2]+.013)
            at.tube(pts,r,ma,7,2,norm=Y,depth=d)
            fillet = pts.copy()
            fillet[:,1] -= .945*d
            at.tube(fillet,[.004,.011,.009,.006,.0016],g.lite,5,2,norm=Y)

    # Emarginate tail catches the curve of the upper wave.
    fan([ [(-.718,3.105,.019),(-.928,3.222,.032),(-1.024,3.396,.037),(-1.170,3.493,.029),(-1.364,3.517,.011)],
          [(-.718,3.082,.021),(-.934,3.166,.043),(-1.079,3.291,.046),(-1.187,3.376,.041),(-1.351,3.411,.013)],
          [(-.738,3.067,.017),(-.927,3.102,.034),(-1.081,3.190,.042),(-1.197,3.248,.037),(-1.311,3.278,.011)] ])
    fan([ [(-.744,3.054,.027),(-.907,3.055,.042),(-1.057,3.043,.043),(-1.165,3.085,.024),(-1.248,3.151,.008)],
          [(-.736,3.047,.021),(-.934,3.003,.036),(-1.068,2.982,.041),(-1.188,2.996,.025),(-1.317,3.078,.013)],
          [(-.725,3.024,.016),(-.883,2.957,.032),(-1.050,2.891,.039),(-1.214,2.903,.023),(-1.369,2.982,.015)] ])
    # Dorsal and ventral fins are in lower relief than the diamond scales.
    fan([ [(-.351,3.345,.022),(-.395,3.429,.027),(-.478,3.489,.022),(-.596,3.495,.016),(-.760,3.465,.006)],
          [(-.157,3.455,.021),(-.247,3.501,.029),(-.332,3.535,.034),(-.444,3.544,.023),(-.577,3.534,.011)],
          [(.021,3.442,.022),(-.026,3.540,.028),(-.145,3.581,.023),(-.289,3.586,.017),(-.403,3.570,.009)] ],g.limestone)
    fan([ [(-.261,3.120,.026),(-.324,3.030,.029),(-.468,2.988,.024),(-.605,2.990,.013),(-.692,3.023,.009)],
          [(-.194,3.107,.028),(-.274,2.995,.032),(-.388,2.941,.026),(-.526,2.930,.019),(-.666,2.951,.009)] ],g.limestone)
    # The projecting paired fin sits on the shoulder and sweeps back down.
    fan([ [(.341,3.112,.213),(.200,3.091,.226),(.096,3.053,.208),(-.031,3.033,.164),(-.119,3.035,.117)],
          [(.347,3.085,.206),(.237,3.022,.202),(.125,2.968,.169),(.024,2.947,.128),(-.101,2.956,.076)],
          [(.350,3.062,.194),(.275,2.967,.157),(.179,2.892,.122),(.068,2.857,.087),(-.022,2.882,.037)] ],g.cream,True)


def _water(at,y):
    g = at.g
    def wave(path, w, m, lift=.0):
        xz = cinterp(path,3)
        widths = cinterp(w,3) if np.ndim(w) else np.full(len(xz),w)
        d = widths*.73+lift
        at.tube(np.column_stack((xz[:,0],y-d,xz[:,1])),widths,m,7,1,
                norm=Y,depth=d+.014)

    # The smaller parallel ridges are left at a lower plane than the crest.
    lanes = [
        [(-1.390,2.793),(-1.156,2.717),(-.814,2.747),(-.304,2.884),
         (-.034,2.874),(.506,2.724),(.852,2.700),(1.169,2.761),(1.386,2.839)],
        [(-1.392,2.640),(-1.001,2.611),(-.677,2.669),(-.314,2.756),
         (.001,2.735),(.349,2.626),(.706,2.592),(1.026,2.619),(1.406,2.747)],
        [(-1.376,3.229),(-.977,3.336),(-.685,3.473),(-.408,3.543),
         (.014,3.508),(.508,3.328),(.882,3.286),(1.180,3.354),(1.369,3.431)]]
    for i,p in enumerate(lanes):
        wave(p, [.004,.028,.034,.026,.033,.035,.023,.026,.003], g.limestone,-.002)
        wave([(x,z+.056) for x,z in p],[.003,.012,.011,.015,.017,.014,.010,.009,.003],g.stone,-.001)

    wave([(.529,2.707),(.859,2.817),(1.153,2.795),(1.331,2.905),
          (1.381,3.067),(1.315,3.148),(1.199,3.117),(1.185,3.040),(1.238,3.017)],
         [.008,.048,.054,.055,.058,.053,.043,.025,.006],g.stone,.010)
    wave([(-1.402,2.686),(-1.226,2.832),(-.961,2.886),(-.757,2.867),
          (-.537,2.763),(-.383,2.755),(-.254,2.821),(-.233,2.919),
          (-.298,2.959),(-.363,2.931),(-.360,2.888)],
         [.011,.047,.056,.052,.048,.061,.055,.042,.038,.033,.009],g.stone,.012)
    wave([(.097,3.551),(.355,3.477),(.687,3.467),(.893,3.556),
          (1.056,3.550),(1.117,3.467),(1.081,3.399),(1.010,3.398),(.987,3.441)],
         [.007,.056,.049,.063,.058,.045,.039,.027,.007],g.stone,.009)
    for x,z,dx,dz in ((1.32,3.196,.061,.059),(1.155,3.183,-.056,.053),
                      (-.287,3.007,-.079,.043),(.902,3.509,-.081,.065),
                      (1.147,3.506,.062,.07),(-.171,2.958,.066,.049)):
        wave([(x,z),(x+dx*.68,z+dz*.55),(x+dx,z+dz)],
             [.005,.024,.009],g.lite,.002)


def cartouche(g,y):
    # The two illustrated fronts have handed compositions. Continue this
    # convention around the unseen returns of the corresponding tower.
    at = _Carving(g,1 if g.world((0.,0.,0.))[1] < 0 else -1)
    _water(at,y)
    _fish_body(at,y)
    _fins(at,y)

# Profile in the west bird's frame. Positive X is away from the throne.
# Successive sections run from the root of the tail into the bill in one
# surface. The narrow neck curves outwards, then returns above the shoulder.
# x, y, height, radius across the silhouette, transverse radius.
_CRANE = [
    (-.184,.079,.824,.015,.027),(-.157,.057,.903,.092,.105),
    (-.109,.014,1.026,.162,.163),(-.041,-.011,1.185,.212,.203),
    (.032,-.020,1.352,.231,.217),(.103,-.023,1.506,.209,.193),
    (.166,-.018,1.616,.160,.152),(.196,-.013,1.733,.104,.099),
    (.184,-.016,1.855,.073,.066),(.141,-.019,2.012,.060,.057),
    (.131,-.023,2.119,.057,.055),(.155,-.028,2.230,.057,.056),
    (.209,-.032,2.374,.060,.058),(.219,-.037,2.485,.062,.061),
    (.182,-.041,2.582,.065,.064),(.111,-.044,2.657,.068,.067),
    (.021,-.046,2.701,.073,.071),(-.061,-.047,2.714,.088,.082),
    (-.129,-.047,2.711,.099,.086),(-.203,-.047,2.698,.091,.079),
    (-.270,-.049,2.682,.067,.060),(-.315,-.051,2.675,.047,.043),
    (-.345,-.054,2.673,.016,.024)
]


def _plumage(at, plume):
    """An engraved edge, tips of mantle feathers and a narrow cheek stripe."""
    g = at.g
    form = vec(_CRANE)
    center = cinterp(form[:,:3],4)
    rings = at.tube(form[:,:3],form[:,3],plume,24,4,norm=Y,depth=form[:,4])

    def trace(indices, angles, widths, m):
        # Cross-section angle in units of a 24th-turn. Interpolate between
        # the actual polygons so a vein cannot hover above the neck.
        ii = np.array(indices,dtype=int)
        angles = np.broadcast_to(angles,ii.shape)
        k = np.floor(angles).astype(int)
        pp = rings[ii,k%24] + (angles-k)[:,None]*(rings[ii,(k+1)%24]-rings[ii,k%24])
        at.tube(pp,widths,m,5,1,norm=pp-center[ii])

    # Slim chased lines taper into the top of the shoulder on both sides.
    for s in (-1,1):
        ii = np.arange(23,81)
        t = (ii-23.)/57.
        trace(ii,s*(4.01+.58*np.sin(2*pi*t)-.21*t),
              .0011+.0021*np.sin(pi*t)**.72,g.gold)
        ii = np.arange(26,77)
        t = (ii-26.)/50.
        trace(ii,s*(8.56-.65*np.sin(pi*t)+.3*t),
              .0012+.0039*np.sin(pi*t)**.63,g.bronze)
        ii = np.arange(63,81)
        trace(ii,s*np.linspace(8.41,6.07,len(ii)),
              .0011+.0043*np.sin(np.linspace(0,pi,len(ii))),g.gold)
        for row in range(5):
            # Overlapping scallops continue over both the breast and back.
            for j in range(6-row//2):
                ctr = 2.06+j*1.69+.827*(row%2)+.55*(row//2)
                low = 5+row*4+round((ctr-6.)**2*.14)
                h = np.array([low+5,low+3,low+1,low,low+1,low+3,low+5])
                a = s*(ctr+np.array([-.823,-.738,-.495,0,.495,.738,.823]))
                trace(h,a,[.001,.002,.0031,.0036,.0029,.002,.001],
                      g.bronze if (j+row)%4 else g.gold)


def _face(at):
    g = at.g
    # The copper cap is seated into the flattened crown. The open, tapering
    # red patch is shallow, not a bead mounted on top of the head.
    at.tube([(-.242,-.047,2.752),(-.201,-.047,2.777),
             (-.126,-.047,2.803),(-.056,-.047,2.795),(.014,-.046,2.764)],
            [.004,.015,.015,.014,.002],g.copper,14,3,norm=Y,
            depth=[.009,.042,.051,.044,.011])
    for s in (-1,1):
        eye = vec((-.208,-.047+s*.074,2.707))
        n = unit((-.194,s,.158))
        u = unit(np.cross(n,Z))
        v = np.cross(u,n)
        at.oval(eye,.031*u,.025*v,.012*n,g.dark,14,6)
        at.ring(eye,.017*u,.016*v,n,
                [(.002,1.03,g.bronze),(.009,1.114,g.gold),(.014,.882,g.bronzelight),
                 (.013,.698,g.bronze),(.003,.699,g.dark)],14)
        at.oval(eye+.012*n,.0121*u,.0124*v,.0061*n,g.eye,12,5)
        # A hooked brow and lower eyelid, with no painted highlights.
        for j in (-1,1):
            points = [eye+a*u+j*b*v+h*n for a,b,h in
                      [(-.041,.003,-.003),(-.026,.018,.003),(.0,.022,.004),
                       (.019,.016,.004),(.034,.004,-.003)]]
            at.tube(points,[.001,.003,.0042,.0034,.001],g.bronze,6,2,norm=n)

    # The existing 68 mm diameter canopy rod starts 433 mm inboard. The
    # flattened inner surfaces of the mandibles bear against its two faces.
    # End the taper before the cap at x=-.566, well outside the valance.
    for s in (-1,1):
        x = np.array([-.266,-.304,-.337,-.367,-.398,-.421,-.433,-.458,-.481,-.496,-.501])
        y = np.array([-.048,-.050,-.052,-.055,-.057,-.058,-.059,-.059,-.059,-.059,-.059])
        gap = np.array([.000,.000,.004,.011,.020,.029,.0322,.0324,.0325,.034,.036])
        height = np.array([.049,.050,.047,.043,.037,.030,.026,.021,.014,.009,.004])
        width = np.array([.051,.049,.044,.038,.034,.030,.027,.021,.014,.008,.003])
        c,k = arc(14)
        z = 2.666+s*(gap[:,None]+height[:,None]*(.5+.5*k[None,:])**1.63)
        p = x[:,None,None]*X+(y[:,None]+width[:,None]*c)[:,:,None]*Y+z[:,:,None]*Z
        at.skin(p,g.gold,flip=s>0)
        pp = p[:,3,:]
        at.tube(pp,[.001,.003,.0038,.0032,.003,.0027,.0024,.0018,.0014,.001,.0005],
                g.bronzelight,6,1,norm=Y)
    for s in (-1,1):
        n = unit((-.24,s,.235))
        p = (-.344,-.052+.039*s,2.690)
        at.oval(p,unit((1.,s*.25,.0))*.020,Z*.0055,n*.0042,g.oxide,10,4)


def _feet(at):
    g = at.g
    for s in (-1,1):
        # The hocks are slightly staggered. Both feet fit inside the narrowest
        # return of the existing fluted plinth. Three forward toes and a hallux.
        heel = vec((s*.073,s*.019+.018,.326))
        bend = vec((s*.087-.016,s*.037+.046,.613+s*.038))
        shoulder = vec((.101*s-.038,s*.051-.014,1.104))
        p = [heel,heel*.84+bend*.16,heel*.36+bend*.64,bend-.041*Z,
             bend,bend+.044*Z,bend*.61+shoulder*.39,bend*.32+shoulder*.68,shoulder]
        at.tube(p,[.019,.016,.015,.019,.026,.021,.025,.043,.071],g.bronze,12,3)
        at.oval(bend,X*.029,Y*.028,Z*.038,g.bronzelight,12,6)
        at.oval(heel,X*.030,Y*.031,Z*.023,g.bronze,12,5)
        for j in (-1,0,1):
            reach = vec((.057*j-.005,-(.132-.031*abs(j))+.003*s,.0))
            end = heel+reach
            knuckle = heel+.47*reach
            at.tube([heel+.008*Z,heel+.16*reach-.004*Z,knuckle-.008*Z,
                     heel+.715*reach-.004*Z,end-.015*Z],
                    [.014,.013,.011,.011,.006],g.bronzelight,8,2,
                    norm=Z,depth=[.014,.015,.013,.012,.009])
            at.tube([end-.014*Z,end+.061*reach-.014*Z,end+.123*reach-.023*Z],
                    [.007,.0045,.0011],g.gold,7,2,norm=Z)
        at.tube([heel,heel+(.014*s,.042,-.010),heel+(.012*s,.073,-.017),
                 heel+(.015*s,.094,-.023)],[.015,.010,.007,.001],g.bronzelight,7,2,norm=Z)
        # Low scale ridges on the tarsus follow the changing diameter.
        for j in range(9):
            t = .095+.080*j
            q = heel*(1-t)+bend*t
            r = .016+.002*cos(2*pi*t)
            a = np.linspace(-1.39,1.39,7)
            pp = q+(r*np.sin(a))[:,None]*X-(r*np.cos(a))[:,None]*Y
            pp[:,2] += .003*np.cos(a*1.6)
            at.tube(pp,[.001,.0016,.002,.002,.002,.0016,.001],g.gold,5,1)


def _wing(at, side, plume):
    """Swept primaries and two rows of coverts on a curved, closed wing."""
    g = at.g
    if side>0:
        # Leading and trailing contours, including the wrist.
        lead = [( .083,.050,1.450),(.185,.062,1.532),(.322,.081,1.607),
                (.456,.082,1.626),(.557,.049,1.597),(.641,.009,1.516)]
        tips = [(-.040,.048,.981),(.095,.043,1.013),(.246,-.004,1.123),
                (.387,-.026,1.168),(.512,-.035,1.252),(.641,-.019,1.342)]
    else:
        lead = [(.104,.062,1.435),(.016,.063,1.508),(-.121,.094,1.598),
                (-.231,.080,1.674),(-.335,.059,1.690),(-.394,.012,1.595)]
        tips = [(-.113,.072,.896),(-.182,.056,.919),(-.255,.005,.998),
                (-.321,-.013,1.109),(-.360,-.013,1.237),(-.395,-.004,1.365)]

    def path(points,u):
        p = vec(points)
        t = min(u*(len(p)-1),len(p)-1-.000001)
        i = int(t); q = t-i
        a,b = p[i],p[i+1]
        m = (b-p[i-1])*.5 if i else b-a
        n = (p[i+2]-a)*.5 if i+2<len(p) else b-a
        return a+(b-a)*q*q*(3.-2*q)+q*(1-q)*(m*(1-q)-n*q)

    def field(u,t):
        a,b = path(lead,u),path(tips,u)
        bow = 1.-.85*u**3
        return a+(b-a)*t+sin(pi*t)*bow*(.038*side*X-.041*Y)
    def depth(u,t):
        return (.026+.040*(1-u))*(1.-.70*t)

    coords = [(u,t) for u in np.linspace(.015,.978,17) for t in np.linspace(.0,.82,8)]
    pos = np.array([field(u,t) for u,t in coords]).reshape(17,8,3)
    d = np.array([depth(u,t) for u,t in coords]).reshape(17,8,1)
    _sheet(at,pos-d*Y,pos+d*Y,plume)
    at.tube(lead,[.062,.058,.056,.051,.045,.019],plume,10,3,norm=Y)
    # The long primaries are full thickness and can be seen underneath.
    # Separate ridges are worked into both faces of the casting.
    for j in range(10):
        u = (j+.5)*.1
        p = np.array([field(u,t) for t in (.14,.30,.51,.72,.90,1.0)])
        r = np.array([.027,.045,.048,.044,.029,.006])*(1 if side>0 else .825)
        d = np.array([depth(u,t)+.008 for t in (.14,.30,.51,.72,.90,1.0)])
        d[-1] = .004
        at.tube(p,r,g.bronze if j%3 else g.dark,8,2,norm=Y,depth=d)
        for f in (-1,1):
            at.tube(p[1:]+d[1:,None]*Y*f*.944,[.002,.004,.004,.0029,.0009],
                    g.gold if j%2==0 else g.bronzelight,5,2,norm=Y)

    for f in (-1,1):
        for row,count in enumerate((8,7)):
            for j in range(count):
                u = (j+.5)/count
                start = .036 if row else .128
                end = (.495 if row else .734)+.024*cos(4*u*pi)
                v = np.linspace(start,end,6)
                p = np.array([field(u,t)+Y*f*(depth(u,t)+.004+row*.012) for t in v])
                r = np.array([.031,.052,.057,.052,.032,.004])*(1 if side>0 else .871)
                d = np.array([.016,.023,.022,.016,.009,.003])
                at.tube(p,r,plume if not row else g.bronze,8,2,norm=Y,depth=d)
                at.tube(p[1:]+d[1:,None]*Y*f*.94,[.002,.003,.003,.002,.001],
                        g.gold if row else g.bronze,5,1,norm=Y)
        edge = [p+Y*f*r for p,r in zip(vec(lead),[.056,.054,.052,.049,.042,.016])]
        at.tube(edge,[.002,.006,.006,.006,.004,.001],g.gold,7,3,norm=Y)


def crane(g, sign, plume):
    """Add one crane between the existing foot block and rod ends."""
    at = _Carving(g,sign)
    _plumage(at,plume)
    _face(at)
    _feet(at)
    for side in (-1,1):
        _wing(at,side,plume)
    for j in range(-3,4):
        # Long tapered tertials descending behind the two legs.
        t = j/3
        p = [(-.064+.052*t,.124,1.228),(-.117+.072*t,.181,1.114),
             (-.167+.063*t,.189,1.003),(-.198+.057*t,.176,.904),
             (-.253+.044*t,.126,.759+.054*t*t)]
        at.tube(p,[.024,.055,.045,.036,.002],g.bronze if j%2 else plume,
                8,3,norm=Y,depth=[.027,.034,.031,.026,.002])
