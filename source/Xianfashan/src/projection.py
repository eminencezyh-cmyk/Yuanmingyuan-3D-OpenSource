"""Render frame selections from the saved scene in a separate process. Resumable and read-only on the input."""
from pathlib import Path
import bpy,sys,os,time,argparse,json,ctypes,math,gc,zlib,struct,shutil
sys.path.insert(0,str(Path(__file__).resolve().parent))
from evidence import write,read,sha
from camera_book import plan,shot_pose
def parse():
    p=argparse.ArgumentParser()
    p.add_argument('folder',type=Path)
    p.add_argument('--ids',default='1-22')
    p.add_argument('--frames',default='')
    p.add_argument('--times',default='m')
    p.add_argument('--width',type=int,default=1920)
    p.add_argument('--samples',type=int,default=48)
    p.add_argument('--device',choices=['CPU','OPTIX','CUDA','HIP','METAL','ONEAPI'],default='CPU')
    p.add_argument('--threshold',type=float,default=.021)
    p.add_argument('--proxy',action='store_true')
    p.add_argument('--tile',type=int,default=0)
    p.add_argument('--fast',action='store_true')
    p.add_argument('--no-motion',action='store_true')
    p.add_argument('--no-focus',action='store_true')
    p.add_argument('--no-cache',action='store_true')
    p.add_argument('--lowram',action='store_true')
    p.add_argument('--replace',action='store_true')
    p.add_argument('--tee',default='')
    p.add_argument('--host-denoise',action='store_true')
    return p.parse_args(sys.argv[sys.argv.index('--')+1:])
def numbers(s):
    out=[]
    for part in s.split(','):
        f=part.split('-');a=int(f[0]);b=int(f[-1])
        out.extend(range(a,b+1))
    return list(dict.fromkeys(out))
def select(a):
    shots=plan();lookup={f:s['id']for s in shots for f in range(s['first'],s['last']+1)}
    if a.frames:
        return [(lookup[f],f,'f%04d'%f)for f in numbers(a.frames)]
    out=[]
    for i in numbers(a.ids):
        s=shots[i-1]
        for t in a.times:
            f={'a':s['first'],'m':s['mid'],'b':s['last']}[t]
            out.append((i,f,f'{i:02d}{t}'))
    return out
def verify(p,w,h):
    with p.open('rb')as src:
        assert src.read(8)==b'\x89PNG\r\n\x1a\n'
        while True:
            size,kind=struct.unpack('>I4s',src.read(8))
            payload=src.read(size)
            assert zlib.crc32(kind+payload)==struct.unpack('>I',src.read(4))[0]
            if kind==b'IHDR':assert struct.unpack('>IIBB',payload[:10])==(w,h,8,2)
            if kind==b'IEND':break
        assert not src.read()
def run(a):
    assert bpy.app.background and bpy.data.filepath
    S=bpy.context.scene;R=S.render;C=S.cycles;fs=select(a)
    assert len(S.timeline_markers)==22
    assert 1<=a.samples<=4096 and 128<=a.width<=8192
    R.resolution_x=a.width;R.resolution_y=round(a.width*9/16);R.resolution_percentage=100
    R.image_settings.file_format='PNG';R.image_settings.color_mode='RGB';R.image_settings.color_depth='8'
    R.image_settings.compression=16;R.use_persistent_data=not a.no_cache
    R.use_motion_blur=not a.no_motion and not a.fast
    if a.no_focus:
        for cam in bpy.data.cameras:cam.dof.use_dof=False
    C.use_denoising=True;C.denoiser='OPENIMAGEDENOISE';C.samples=a.samples
    C.use_adaptive_sampling=True;C.adaptive_threshold=a.threshold;C.adaptive_min_samples=min(5,a.samples)
    C.device='CPU';device='CPU'
    if a.device!='CPU':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type=a.device;prefs.refresh_devices()
        found=[]
        for d in prefs.devices:
            d.use=d.type==a.device
            if d.use:found.append(d.name)
        assert found,('No matching device',a.device)
        C.device='GPU';device=' | '.join(found)
    if hasattr(C,'denoising_use_gpu'):C.denoising_use_gpu=not a.host_denoise and C.device=='GPU'
    if hasattr(C,'use_auto_tile'):C.use_auto_tile=bool(a.tile)
    if a.tile and hasattr(C,'tile_size'):C.tile_size=a.tile
    if a.fast:
        C.max_bounces=3;C.diffuse_bounces=1;C.glossy_bounces=2;C.transmission_bounces=3
        C.transparent_max_bounces=3
    if a.proxy:
        for col in bpy.data.collections:
            if col.name.startswith(('07　','08　')):col.hide_render=True
            if col.name.startswith('预览　'):
                col.hide_render=False;col.hide_viewport=False
                for obj in col.objects:obj.hide_render=False
    if a.lowram or a.proxy:
        for obj in bpy.data.objects:
            for mod in obj.modifiers:
                if mod.type=='BEVEL'and mod.segments>2:mod.segments=2
                if mod.type=='WEIGHTED_NORMAL'and a.proxy:mod.show_render=False
    if a.tee:
        keep=set(a.tee.split(','))
        for col in S.collection.children:
            if col.name[:2].isdigit() and col.name[:2]not in keep|{'09'}:col.hide_render=True
    a.folder.mkdir(parents=True,exist_ok=True)
    data=a.folder/'settings.json'
    signature=dict(master=sha(Path(bpy.data.filepath)),samples=C.samples,threshold=a.threshold,
       width=R.resolution_x,height=R.resolution_y,focus=not a.no_focus,motion=R.use_motion_blur,proxy=a.proxy,
       lowram=a.lowram,tee=a.tee,fast=a.fast,blender=bpy.app.version_string)
    m=read(data)if data.is_file()else dict(settings=signature,frames={})
    if m['settings']!=signature:
        if not a.replace:raise RuntimeError('Output settings differ. Use a new folder.')
        m=dict(settings=signature,frames={})
    print('PROJECTION',device,len(fs),signature,flush=True)
    for i,f,key in fs:
        dest=a.folder/(key+'.png')
        if dest.exists()and key in m['frames']and m['frames'][key]['sha256']==sha(dest):
            verify(dest,R.resolution_x,R.resolution_y)
            continue
        if dest.exists()and not a.replace:raise RuntimeError('Untracked file '+str(dest))
        assert shutil.disk_usage(a.folder).free>2*1024**3
        S.frame_set(f);assert S.camera['镜号']==i,(f,i,S.camera.name)
        tmp=a.folder/('.stage-'+key+'-'+str(os.getpid())+'.png');R.filepath=str(tmp)
        t=time.perf_counter()
        print('FRAME',key,S.camera.name,f,time.strftime('%H:%M:%S'),flush=True)
        assert 'FINISHED'in bpy.ops.render.render(write_still=True)
        verify(tmp,R.resolution_x,R.resolution_y)
        elapsed=round(time.perf_counter()-t,4)
        rec=dict(id=i,camera=S.camera.name,frame=f,device=device,seconds=elapsed,size=tmp.stat().st_size,sha256=sha(tmp))
        os.replace(tmp,dest);m['frames'][key]=rec
        pending=data.with_suffix('.update');write(pending,m);os.replace(pending,data)
        print('READY',key,elapsed,rec['size'],flush=True)
        gc.collect()
    print('RENDERED',len(fs),'total',len(m['frames']),flush=True)
if __name__=='__main__':
    inhibit=ctypes.windll.kernel32.SetThreadExecutionState if sys.platform=='win32'else lambda x:None
    inhibit(0x80000001)
    try:run(parse())
    finally:inhibit(0x80000000)
