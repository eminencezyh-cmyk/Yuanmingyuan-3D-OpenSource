"""Twelve independent figures for the Haiyantang water clock. Call build(common)."""
from sculpt_heads import catalog
from sculpt_robes import robe, tokens

branch='子丑寅卯辰巳午未申酉戌亥'
def build(g):
    outlets={}
    for s in g.seats:
        name=s['name']; idx=s['idx']; stem=branch[idx]
        tag=stem+name
        g.group('Z%02d %s · %s'%(idx+1,tag,tokens[name]))
        g.frame(*s['origin'],s['yaw'])
        try:
            robe(name)
            body=g.flush(name+' · 汉白玉交领宽袍坐像 · '+tokens[name],center=s['origin'])
            q=catalog[name]()
            head=g.flush(name+' · 紫红铜兽首 · 通水口',center=s['origin'])
            outlets[name]=g.world(q)
            head.parent=body
            head.matrix_parent_inverse=body.matrix_basis.inverted()
            body['地支生肖']=head['地支生肖']=tag
            body['造型依据']='据海晏堂西面铜版图及清宫玉生肖姿态推拟'
            body['手势']=tokens[name]
            head['造型依据']=('参考现存铜首公开照片重塑' if name in '鼠牛虎兔马猴猪' else '参照清宫生肖、铜版图及后世复原例推拟')
            head['出水口 · 相对座面中心，米']=list(g.V(outlets[name])-g.V(s['origin']))
        finally:
            g.frame()
    return outlets
