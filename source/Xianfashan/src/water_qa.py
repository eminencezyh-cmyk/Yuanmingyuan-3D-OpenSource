"""Audit world-space floating contacts from the stored animation with no reliance on the path generator."""
import bpy
from math import *
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from mathutils import Vector,Quaternion
import numpy as np
import river,layout as L
from survey import coords,curves,edges
def tests(gate):
    water=bpy.data.collections[river.POOL].all_objects[0];mesh=water.data
    leaf=bpy.data.collections[river.EDDY].all_objects[0]
    vc=coords(mesh)
    top=vc[vc[:,2]>L.WATER_Z-.086]
    xs=np.unique(top[:,0]);ys=np.unique(top[:,1]);nx=len(xs);ny=len(ys)
    assert nx*ny==len(top)
    assert np.array_equal(vc[:len(top)],top)
    chan=curves(leaf);forms=mesh.shape_keys;wave=curves(forms)
    actions=[wave[key.path_from_id('value'),0]for key in list(forms.key_blocks)[1:]]
    db={};sample_count=0
    def xyz(i,j):
        k=int(i+nx*j)
        if k not in db:
            home=np.asarray(vc[k],dtype='d')
            steps=np.array([tuple(key.data[k].co)for key in list(forms.key_blocks)[1:]],dtype='d')-home
            db[k]=(home,steps)
        home,delta=db[k]
        return home+weights@delta
    def height(p):
        nonlocal sample_count
        i=int(np.searchsorted(xs,p.x))-1;j=int(np.searchsorted(ys,p.y))-1
        sample_count+=1
        for a,b in [(0,0),(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,-1),(-1,1)]:
            x=i+a;y=j+b
            q=[xyz(x,y),xyz(x+1,y),xyz(x+1,y+1),xyz(x,y+1)]
            picks=[]
            for i0,i1,i2 in [(0,1,2),(0,2,3),(0,1,3),(1,2,3)]:
                x0,y0,z0=q[i0];dx,dy,dz=q[i1]-q[i0];ex,ey,ez=q[i2]-q[i0]
                det=dx*ey-dy*ex
                u=((p.x-x0)*ey-(p.y-y0)*ex)/det;v=((p.y-y0)*dx-(p.x-x0)*dy)/det
                if u>=-.000002 and v>=-.000002 and u+v<=1.000002:picks.append(z0+u*dz+v*ez)
            if len(picks)>=2:return float(min(picks)),float(max(picks))
        raise AssertionError('outside the basinal grid '+repr(p))
    signed=[];spread=[];highest=[];lowest=[];norms=[];travel=[];first=[];margin=[]
    points=coords(leaf.data)
    # Positions from the crown-mesh centreline sampled at 17 sites, independent of its custom properties.
    which=np.array([22*k+5 for k in (0,6,13,20,28,35,42,49,56,63,70,77,84,91,98,108,118)])
    assert points[which[0],0]<-.07 and points[which[-1],0]>.06
    body=[Vector(a)for a in points[which]]
    end=0.
    for f in range(1,3601):
        p=Vector([chan['location',i].evaluate(f)for i in range(3)])
        rot=Quaternion([chan['rotation_quaternion',i].evaluate(f)for i in range(4)])
        norms.append(abs(rot.magnitude-1.))
        rot.normalize()
        weights=np.asarray([v.evaluate(f)for v in actions])
        low,high=height(p)
        signed.append(max(abs(p.z-low),abs(p.z-high)));spread.append(high-low)
        margin.append(p.y-L.RIVER_W-4.063-.112)
        if f>1:travel.append((p-prev).length)
        prev=p
        if f%15!=1 and not 2566<=f<=2715:continue
        highpt=[];lowpt=[]
        for v in body:
            pos=p+rot@v
            lo,hi=height(pos)
            highpt.append(pos.z-hi);lowpt.append(pos.z-lo)
        highest.append(max(highpt));lowest.append(min(lowpt))
        if min(lowpt)>.00025 or max(highpt)<-.00025:first.append((f,min(lowpt),max(highpt)))
    def mm(x):return round(float(x)*1000,5)
    shore=bpy.data.collections[river.BANK]
    count=sum(int(o.get('分块',0))for o in shore.all_objects)
    actual=edges(leaf.data)
    gate(not actual['single'] and not actual['multiple'] and not actual['loose'],'floating_leaf_topology',actual)
    gate(max(signed)<.0019,'waterline_deviation',mm(max(signed)))
    gate(not first,'contact_failure',first[:6])
    gate(min(margin)>.193,'steps_clearance',min(margin))
    gate(max(travel)<.012 and max(norms)<.0001,'leaf_animation',max(travel))
    gate(count>600,'masonry',count)
    return dict(frames=len(signed),water_vertices=nx*ny,water_grid=[nx,ny],upper_bound_immersion_deviation_mm=mm(max(signed)),
        grid_diagonal_ambiguity_mm=mm(max(spread)),leaf_sections=len(highest),height_probes=sample_count,
        consecutive_step_max_mm=mm(max(travel)),top_clearance_min_mm=mm(min(highest)),
        centre_below_surface_min_mm=-mm(max(lowest)),shore_clearance_lower_bound_mm=mm(min(margin)),
        failed_contact=len(first),first=first[:6],leaf_topology=actual,landing_blocks=count,
        scope='All frames at the animated leaf origin. Also 17 points along the central vein every 15th frame and at every frame of shot 17. The surface test uses both possible triangles across the moving four-corner grid and reports the larger distance.')

if __name__=='__main__':
    import sys,json
    import evidence
    assert bpy.app.background and bpy.data.filepath
    issues=[]
    def judge(flag,label,detail):
        if not flag:issues.append([label,str(detail)[:361]])
    result=tests(judge)
    evidence.write(evidence.Path(sys.argv[sys.argv.index('--')+1]),dict(quality=result,flags=issues))
    print('WATER_QA',result,issues)
    assert not issues,issues