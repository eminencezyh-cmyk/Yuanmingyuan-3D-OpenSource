"""Yuanyingguan, south-facing hall on the platform above Dashuifa, c.1783.

Coordinates are shared with the site. One unit equals a metre. The coordinates in
the builders are measured east and north of (-34, 0, 4.50). The world objects
retain physical joint origins, separately hinged doors and linked stonework.
"""
import common as shared
import yy_detail as kit
import yy_fabric as shell
import yy_portals as portals
import yy_relief as carved
import yy_perimeter as edges
import yy_roof as roof
import yy_inside as inside

def _roof_material(g,name,colour,rough,metal):
    for i,m in enumerate(g.mats):
        if getattr(m,'name',None)==name:return i
    return g.material(name,colour,rough,metal,3)
def build(g):
    if g is not shared:
        raise ValueError("Yuanyingguan expects the site's current common module")
    if g.pts:
        raise ValueError("Prior collection has vertices awaiting flush")
    kit.clear()
    roof.glaze(_roof_material(g,'03y　远瀛观 · 靛蓝琉璃','214663',.27,.07),
               _roof_material(g,'03z　远瀛观 · 天青筒瓦','2A5771',.255,.06))
    shell.fabric()
    portals.assemble_portals()
    carved.facade()
    edges.trim()
    roof.roofwork()
    inside.furnishings()
    g.frame()
    if g.pts:
        raise ValueError("Uncommitted geometry in Yuanyingguan")
    return list(kit._PARTS)
