"""Sample ONLY the architectural silhouettes of our earlier Dashuifa project.
Run on Dashuifa-Dawn.blend in a new background process. No source materials or image data are embedded.
This step is optional. The resulting array is bundled with the Xianfashan source package.
"""
import sys,re,json,hashlib
from pathlib import Path
import bpy,numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import read,write,sha
step=.117
def tone(s):
    t=s.lower()[-3:]if s.startswith('朝露')else s.lower()[:3]
    if '楠木' in s:return 5
    if t.startswith(('09','e0','g0','11c')) or '树冠'in s or '树叶'in s:return 6
    if t.startswith(('11','08')):return 7
    if t.startswith('03'):
        return 2 if t in {'03f','03e','03b'}else 3
    if t.startswith('04'):return 4 if t in {'04a','04b','04g'}else 5
    if t.startswith(('05','07')):return 5
    if t in {'01f','01h','01c','01g'}:return 1
    return 0
def sample(obj):
    q=obj.data
    t=np.array(obj.matrix_world,dtype='d')
    v=np.empty((len(q.vertices),3),'f');q.vertices.foreach_get('co',v.ravel())
    v=v@t[:3,:3].T+t[:3,3]
    v[:,1]=np.minimum(45.77,v[:,1])
    q.calc_loop_triangles()
    f=np.empty((len(q.loop_triangles),3),'i');q.loop_triangles.foreach_get('vertices',f.ravel())
    faces=np.empty(len(f),'i');q.loop_triangles.foreach_get('polygon_index',faces)
    c=np.empty(len(q.polygons),'i');q.polygons.foreach_get('material_index',c)
    names=[m.name for m in q.materials if m]
    colors=np.asarray([tone(m)for m in names]or[0],dtype='u1')[c[faces]]
    # Grid clustering conserves the mean position. Remove folded and sub-pixel triangles.
    x,y,z=(np.rint(v/step).astype(np.int64)+8192).T
    _,lookup=np.unique(x+16384*(y+16384*z),return_inverse=True)
    lookup=lookup.reshape(-1);counts=np.bincount(lookup)
    w=np.array([np.bincount(lookup,weights=axis)/counts for axis in v.T]).T.astype('f')
    mapped=lookup[f]
    a,b,d=w[mapped].transpose(1,0,2);norm=np.cross(b-a,d-a)
    ok=(norm**2).sum(axis=1)>.00000026
    mapped=mapped[ok];colors=colors[ok]
    i,j,k=np.sort(mapped,axis=1).T
    n=len(w)
    _,unique=np.unique(i+n*(j+n*k),return_index=True)
    used,simple=np.unique(mapped[unique].ravel(),return_inverse=True)
    return w[used],simple.reshape(-1,3).astype('i'),colors[unique],len(f),names
def run():
    assert bpy.app.background and bpy.data.filepath
    root=Path(sys.argv[sys.argv.index('--')+1]).resolve();root.mkdir(parents=True,exist_ok=True)
    blend=Path(bpy.data.filepath)
    assert sha(blend)=='92b02da131cf4d7495dd4489fbe4665013c2726ddbda13e21752200c50f8af5d'
    wanted={'pagodas':['T02','T12'],'hall':['Y%02d'%n for n in (1,2,3,4,5,7,9,11,13,14,15,16,17)],'arch':['A%02d'%n for n in (1,2,3,5,8,9)]+['G01','G06','P01','T01','T11']}
    data={};notes={};palette=set()
    for label,ids in wanted.items():
        keys=set(c for c in bpy.data.collections if c.name[:3]in ids)
        items=sorted(set(o for c in keys for o in c.objects if o.type=='MESH' and not o.hide_render and '远地接山野' not in o.name and len(o.data.polygons)>10 and not o.name.startswith('朝露')),key=lambda o:o.name)
        m=0;p=[];tri=[];colors=[];count=0
        for o in items:
            w,f,s,k,tones=sample(o);palette.update(tones)
            if not len(f):continue
            count+=k;p.append(w);tri.append(f+m);colors.append(s);m+=len(w)
        assert m>20,(label,m,list(keys))
        positions=np.vstack(p);faces=np.vstack(tri);shade=np.concatenate(colors)
        data.update({label+'_xyz':positions,label+'_tri':faces,label+'_material':shade})
        notes[label]=dict(source=ids,items=len(items),original_triangles=count,triangles=len(faces),vertices=m,
              lo=np.round(positions.min(0).astype('d'),4).tolist(),hi=np.round(positions.max(0).astype('d'),4).tolist())
        print(label,notes[label],flush=True)
    file=root/'Dawn-West.npz';np.savez_compressed(file,**data)
    print(file,len(palette),sorted(palette)[:28])
    write(root/'Dawn-West.json',dict(original=blend.name,sha256_source=sha(blend),file=file.name,sha256=sha(file),
        unit='m',cluster=step,parts=notes,provenance='Original geometry from our Dashuifa-Dawn model. Geometry only, simplified for a distant skyline and assigned new materials.'))
if __name__=='__main__':run()
