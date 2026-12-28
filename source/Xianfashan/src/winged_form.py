"""Sculpt the garden pavilion's recurring hip beast. The eighteenth plate gives the silhouette,
but not a construction drawing. The paired wings, oblique eye and scroll crest are interpretations.
Run offline with NumPy, SciPy and scikit-image. Blender loads the closed indexed casting.
"""
from pathlib import Path
from math import *
import gc
import numpy as np
from scipy.ndimage import label,binary_fill_holes,gaussian_filter
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from skimage.measure import marching_cubes
from evidence import write,sha,DOC,ROOT
def sculpt(d):
    a=np.array([-1.315,-.322,-.172],dtype='f')
    u,v,w=np.ogrid[0:int(1.829/d),0:int(.644/d),0:int(1.174/d)]
    X=(u*d+a[0]).astype('f');Y=(v*d+a[1]).astype('f');Z=(w*d+a[2]).astype('f')
    # This is an object-space carving, symmetric across Y. Bending the long axis shapes the wing.
    def ell(x,z,l,b,h,tilt=0.,cy=0.,q=0.):
        c,s=cos(tilt),sin(tilt)
        A=(X-x)*c+(Z-z)*s
        B=(Z-z)*c-(X-x)*s
        if q:A=A+q*Y*Y
        return (np.sqrt((A/l)**2+((Y-cy)/b)**2+(B/h)**2)-1.)*min(l,b,h)
    def smooth(p,q,r):
        if r<.0001:return np.minimum(p,q)
        k=np.maximum(r-np.abs(p-q),0.)
        return np.minimum(p,q)-k*k*(.25/r)
    F=ell(-.379,.251,.452,.153,.174,.028)
    def add(r,*args):
        nonlocal F
        F=smooth(F,ell(*args),r)
    def cut(r,*args):
        nonlocal F
        F=-smooth(-F,ell(*args),r)
    # The keel descends into the ridge and rises again at the tail.
    add(.057,-.253,.126,.246,.157,.118,-.112)
    add(.059,-.696,.316,.343,.124,.126,-.206)
    add(.046,-.87,.386,.252,.092,.088,-.407)
    add(.052,-.103,.224,.232,.192,.189,.317)
    add(.052,-.031,.142,.126,.174,.142)
    add(.069,-.016,.382,.137,.138,.198,.396)
    add(.06,.058,.456,.107,.145,.144,-.501)
    # Skull, high forehead and jaws, with an overhanging upper lip.
    add(.068,.132,.536,.187,.173,.193,.234)
    add(.049,.232,.486,.113,.146,.113,-.223)
    add(.046,.311,.473,.102,.114,.073,-.202,.0,.55)
    add(.026,.281,.411,.115,.098,.052,-.047)
    add(.026,.263,.389,.077,.079,.046,-.292)
    for j in (-1,1):
        add(.033,.159,.427,.125,.081,.087,.442,j*.105)
        add(.034,.247,.577,.093,.071,.069,-.234,.107*j)
        add(.026,.050,.585,.102,.069,.081,-.313,.128*j)
        add(.021,.354,.492,.043,.051,.044,-.354,j*.073)
    # Combed-back flame/leaf rising off the brow, crest curling over itself.
    add(.042,.135,.686,.11,.098,.125)
    add(.039,.076,.745,.112,.074,.074,-.409)
    add(.018,.006,.754,.058,.055,.066,.137)
    # Pierced shoulders and cut shadow lines define the mouth and nostrils.
    cut(.011,.371,.421,.109,.151,.016,.075)
    for j in (-1,1):
        cut(.012,.214,.532,.069,.05,.047,-.278,j*.157)
        cut(.005,.363,.491,.022,.024,.019,.286,j*.109)
        cut(.014,.104,.46,.058,.043,.019,-.597,.172*j)
        cut(.015,-.273,.144,.084,.055,.037,-.597,.173*j)
        cut(.021,-.481,.21,.26,.038,.028,.168,.149*j)
    cut(.017,.167,.284,.156,.164,.106,-.23)
    cut(.012,.002,.714,.043,.101,.022,.226)
    # Group the pedestal and collar into the same ceramic blank to avoid floating neck or jaw.
    F=gaussian_filter(F,.00281/d)
    assert all(min(F.take(0,axis=i).min(),F.take(-1,axis=i).min())>0 for i in range(3))
    lab,num=label(F<0);chosen=1+np.argmax(np.bincount(lab.ravel())[1:])
    keep=binary_fill_holes(lab==chosen)
    A=np.maximum(.000016,np.abs(F))
    G=np.where(keep,-A,A).astype('f');del lab,F,A;gc.collect()
    v,f,_,_=marching_cubes(G,0.,spacing=(d,)*3,gradient_direction='ascent',allow_degenerate=False)
    v+=a[None,:];f=f.astype('i',copy=True)
    left=f.ravel();right=f[:,(1,2,0)].ravel()
    ends=left.astype('int64')*len(v)+right;starts=right.astype('int64')*len(v)+left
    assert np.array_equal(np.sort(ends),np.sort(starts))and len(ends)==np.unique(ends).size
    g=csr_matrix((np.ones(len(left),'uint8'),(left,right)),shape=(len(v),len(v)))
    assert connected_components(g,directed=False,return_labels=False)==1
    # Small volume-preserving relaxation. Each face stays on the original sweep.
    neighbors=1./np.bincount(left,minlength=len(v))[:,None]
    for strength in (.49,-.428,.418,-.318,.382):
        v+=strength*((g@v)*neighbors-v)
    p,q,r=(v[f[:,i]].astype('d')for i in range(3));normal=np.cross(q-p,r-p)
    area=np.linalg.norm(normal,axis=1)*.5;vol=(p*normal).sum()/6.
    if vol<0:f=f[:,::-1].copy()
    assert area.min()>1.e-11
    record=dict(vertices=len(v),faces=len(f),components=1,min_mm2=round(float(area.min())*1.e6,6),
       volume_litres=round(float(abs(vol)*1.e3),5),genus=1-(len(v)-len(ends)//2+len(f))//2,
       open_edges=0,bounds=[v.min(0).round(6).tolist(),v.max(0).round(6).tolist()])
    return v,f,record
if __name__=='__main__':
    forms={};doc={}
    for suffix,step in [('coarse',.0152),('mid',.0094),('fine',.00545)]:
        v,f,stats=sculpt(step)
        print(suffix,len(v),len(f),stats['min_mm2'],stats['genus'],flush=True)
        doc[suffix]=stats
        forms['v_'+suffix]=v;forms['f_'+suffix]=f
    out=ROOT/'assets'/'Winged-Hip.npz'
    np.savez_compressed(out,**forms)
    write(DOC/'hip.json',dict(file=out.name,sha256=sha(out),variants=doc))
