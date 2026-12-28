"""Read coordinates only. Measure the transition from warm sky to distant blue ridges in our painting.
Output is a list of points for the physical wooden support, never a new or altered image.
Optional offline regeneration with Pillow and NumPy. The measured points ship in docs.
"""
from PIL import Image
import numpy as np
from evidence import ROOT,DOC,sha,write
def measure():
    file=ROOT/'assets/Fanghe-Hills.png'
    with Image.open(file)as image:
        assert image.size==(2172,724)
        pixels=np.asarray(image,dtype='f')
    cut=pixels[428:534,:,0]-pixels[428:534,:,2]
    sm=sum(k*np.roll(cut,j,axis=1)for j,k in zip(range(-2,3),[1,4,6,4,1]))/16.
    boundary=np.argmax(sm<-2.88,axis=0)+428.
    smooth=np.convolve(boundary,np.array([1,4,6,4,1])/16.,mode='same')
    pts=[]
    for u in range(554,1619,4):
        y=np.percentile(smooth[u-2:u+3],79.)
        pts.append((u,round(float(y+.82),2)))
    levels=np.array([p[1]for p in pts],dtype='d')
    for j in range(3):
        x=np.pad(levels,(2,2),mode='edge')
        levels=np.maximum(levels,np.median(np.stack([x[t:t+len(pts)]for t in range(5)]),0))
        levels=np.convolve(np.pad(levels,(2,2),mode='edge'),np.array([1,3,6,3,1])/14.,'valid')
    pts=[(u,round(float(m),2))for (u,v),m in zip(pts,levels)]
    assert len(pts)>240 and min(y for x,y in pts)>437 and max(y for x,y in pts)<525
    write(DOC/'ridgeline.json',dict(sha256=sha(file),source=file.name,size=[2172,724],pivot_x=1086.,
        span=1016.,bottom=635.75,construction='Sample the colour transition every four artwork pixels. Use a slight inset to keep the warm painted sky off the edge of the board.',points=pts))
    print(len(pts),min(y for x,y in pts),max(y for x,y in pts))
if __name__=='__main__':measure()
