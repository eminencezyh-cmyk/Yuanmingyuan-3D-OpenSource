"""A reproducible independent reading of the metric plan and three historical line drawings.
Run --scan DIR with the local research scans. The redistributed audit has numeric points only.
"""
import sys, math, argparse
from pathlib import Path
import numpy as np
from evidence import DOC,write,sha,read
from math import hypot
BASE=45.17115
def radial(g,c,r,b):
    # Sample once per direction. A bolder stroke does not get to move the centre farther.
    t=np.arange(1440,dtype=float)*math.tau/1440
    s=np.arange(-b,b+.01,.5)
    for loop in range(6):
        x=c[0]+(r+s[None,:])*np.cos(t[:,None]);y=c[1]+(r+s[None,:])*np.sin(t[:,None])
        i=np.rint(x).astype(int);j=np.rint(y).astype(int)
        inside=(i>=0)&(i<g.shape[1])&(j>=0)&(j<g.shape[0])
        ink=np.zeros_like(x);ink[inside]=g[j[inside],i[inside]]
        wt=np.clip((ink-(48 if b<=4 else 90))/(65. if b<=4 else 100.),0.,1.)
        d=(wt*s[None,:]).sum(axis=1)/(wt.sum(axis=1)+1e-9)
        ok=(wt.sum(axis=1)>1.1)&(abs(d)<b*.88)
        A=np.column_stack([np.cos(t),np.sin(t),np.ones(len(t))])
        if loop:ok&=abs(d)<max(1.5,4*np.median(abs(d[ok])))
        assert ok.sum()>450
        u,v,q=np.linalg.lstsq(A[ok],d[ok],rcond=None)[0]
        c=[float(c[0]+u),float(c[1]+v)];r+=q
    err=np.percentile(abs(d[ok]),[50,95])
    return dict(center=[round(k,3)for k in c],radius=round(float(r),3),median_abs_px=round(float(err[0]),3),p95_abs_px=round(float(err[1]),3),
        accepted=int(ok.sum()),directions=len(t),diameter_m=round(2*float(r)/BASE,3))
def measure(cache):
    import cv2
    cv2.setNumThreads(1)
    def load(n):
        p=cache/n;g=cv2.imdecode(np.fromfile(p,np.uint8),0);assert g is not None
        labels[n]={'size_px':list(map(int,g.shape[::-1])),'sha256':sha(p)}
        return 255-g
    labels={};g=load('map7-3840.jpg')
    assert g.shape==(6148,3840)
    circles=[radial(g,[1890,1253],r,33)for r in [1325,1100,880,648,424,202]]
    for k,row in enumerate(circles):
        row['apertures']='EW' if k%2==0 else 'NS'
        row['ring']=k+1
    # Locate the rectilinear gateway and masonry outlines by reading their ends, not their fill.
    x7,y7=circles[0]['center']
    m7=dict(tower_east=[1926.12,6251.88],outer_ring=circles[0],hill_wall_gap=[1780.,2016.],inner_wall_v=2900.,outer_wall_v=5127.,
            scale_nominal=BASE,center_distance_east=round(31.60+(6251.88-y7)/BASE,3),aperture_m=round(236/BASE,3),rings=circles)
    del g
    g=load('map6-3840.jpg');assert g.shape==(5121,3840)
    m6=dict(scale_nominal=BASE,banks_u=[866,3006],gate_flanks_u=[1105,2760],middle_inner_u=[1732,2093],
        distance_bank_to_portal_px=[2704,3697],comments='OCR-free manual line samples. Curved reveals make the clear opening narrower than the inter-pier bay.')
    del g
    g=load('map5-3840.jpg');assert g.shape==(5951,3840)
    # Hand traced full boxes on the photographic sheet. Northern half is at screen left.
    north=[[1047,3410,281,105],[716,3171,474,90],[791,2897,472,114],[868,2626,366,106],[770,2348,506,109],[901,2054,223,117]]
    south=[[2732,3401,302,102],[2902,3144,472,93],[2794,2870,479,125],[2827,2598,371,117],[2802,2335,497,96],[2945,2038,210,114]]
    m5=dict(north_xywh=north,south_xywh=south,back_xywh=[999,1785,2056,125],center_front_steps_uv=[2010,4052])
    del g
    g=load('tup-Im2.jpg');assert g.shape==(891,2866)
    t=radial(g,[1812.,792.],62.4,3.8)
    towers=[radial(g,c,32.8,3.4)for c in ([1268.4,790.3],[1466.6,790.8])]
    m0=dict(bar_px=[[1965.5,450],[2278.5,450]],bar_m=100.,pair_span_m=63.20,west_east_towers=towers,hill=t,
        x_px={'west_front':1512.,'west_gate':1620.5,'inner_west':1696.,'inner_east':1931.6,'east_gate':2009.,'lake_w':2097.,'lake_e':2578.6,'town_front':2609.,'town_back':2701.5,'east_bound':2759.},
        y_px={'wall_n':687.,'wall_s':882.,'garden_axis':793.,'lake_n':713.5,'lake_s':854.5,'gate_w_n':738.5,'gate_w_s':841.5,'gate_e_n':749.,'gate_e_s':833.})
    for d in [t,*towers]:d['diameter_m']=round(2*d['radius']/(313/100),3)
    packet=dict(scans=labels,figure2=m0,D7=m7,D6=m6,D5=m5)
    write(DOC/'plan_observations.json',packet)
    return packet
def derive(obs):
    j=obs['figure2'];b=j['bar_px'];ppm=math.dist(*b)/j['bar_m'];west,east=[q['center']for q in j['west_east_towers']]
    p_t=math.dist(west,east)/j['pair_span_m']
    center=j['hill']['center'];tower=[(x+y)*.5 for x,y in zip(west,east)]
    meters=lambda x:round(x/ppm,3)
    seg=lambda a,b:round((j['y_px'][b]-j['y_px'][a])/ppm,3)
    px={k:meters(q-center[0])for k,q in j['x_px'].items()}
    check=dict(scale_bar_px_per_m=round(ppm,5),paired_tower_check=round(p_t,5),scale_difference_percent=round(100*(p_t/ppm-1),3),origin_on_plan_px=center,previous_origin_px=tower,
         east_from_tower_midpoint=meters(center[0]-tower[0]),north_from_tower_midpoint=meters(tower[1]-center[1]),
         d7_crosscheck=obs['D7']['center_distance_east'],positions=px,
         nominal_widths=dict(court=seg('wall_n','wall_s'),west=seg('gate_w_n','gate_w_s'),east=seg('gate_e_n','gate_e_s'),
         lake=seg('lake_n','lake_s'),lake_len=round(px['lake_e']-px['lake_w'],2),hill_total=j['hill']['diameter_m'],hill_ground=obs['D7']['outer_ring']['diameter_m']),
         d7_diameters=[r['diameter_m']for r in obs['D7']['rings']],
         d6_diameters={k:round(abs(q[1]-q[0])/BASE,3)for k,q in obs['D6'].items()if isinstance(q,list)},
         warning='标尺与塔距同取总图，不构成两组独立实测。D7 以 D8 名义比例换算，仅用于尺度交叉检查。D5、D6 的墙长与模型存在版次差异。')
    write(DOC/'registration_report.json',check)
    assert 3.07<p_t<3.23 and 138<check['east_from_tower_midpoint']<146
    assert min(r['accepted']for r in obs['D7']['rings'])>960
    return check
if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('--scan',type=Path)
    a=ap.parse_args()
    out=derive(measure(a.scan)if a.scan else read(DOC/'plan_observations.json'))
    print(out)