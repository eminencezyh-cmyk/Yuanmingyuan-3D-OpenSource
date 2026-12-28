"""Local earth relief shared by the surface generator and nursery."""
import layout as L
from layout import RINGS,TRACK_R,gap_axis,mound
from math import *
def ripple(r,a):
    # Only unpaved shoulders receive relief. Zero at every route and landing.
    x,y=r*cos(a),r*sin(a)
    if r<4.62:return 0.
    outer=L.finish((30.96-r)/.42)
    zone=0.
    for i,rr in enumerate(TRACK_R):
        b=RINGS[i+1]
        if b<=r<RINGS[i]:
            zone=L.finish((rr-.88-r)/.53)*L.finish((r-b-.32)/.57)
            zone*=L.finish((r*abs(sin(a-gap_axis(i+1)))-1.35)/1.4)
            break
    if r>29.59:
        zone=L.finish((r-29.6)/.45)*L.finish((abs(y)-1.7)/1.5)
    return zone*outer*(.065*sin(x*2.79-.8*y)*sin(y*2.15+.71*x)+.031*cos(4.78*x-1.54*y)+.026*sin(7.19*y+1.76*x))
def elevation(r,a):return mound(r,a)+ripple(r,a)

def grow_z(r,a):return elevation(r,a)