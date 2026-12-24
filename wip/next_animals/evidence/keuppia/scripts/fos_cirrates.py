"""Medians of finned octopods with a mantle of 60-150 mm from the rows gathered for Nanaimoteuthis (read only)."""
import json,statistics as st,collections
R=json.load(open('/tmp/claude-0/s/175075497205/scratchpad/evidence/nanaimoteuthis/papers/living_rows.json'))
print(type(R),len(R)); R=R if isinstance(R,list) else R['rows']
print(R[0])
def num(v):
    try: return float(v)
    except Exception: return None
sel=[r for r in R if num(r.get('ML')) and 60<=num(r['ML'])<=150]
print(len(sel),collections.Counter(r['species'] for r in sel))
g=collections.defaultdict(list)
for r in sel: g[r['species'].split()[0]].append(r)
g['ALL']=sel
for k,v in g.items():
    out={}
    for key in ('MW','HW','FL','FW','FS','ED','WA','WB','WC','WD','WE','sucker_max','funnel','weight_g'):
        q=[num(r.get(key))/num(r['ML']) for r in v if num(r.get(key))]
        if q: out[key]=(round(st.median(q),3),round(min(q),3),round(max(q),3),len(q))
    q=[]
    for r in v:
        a=[num(r.get(x)) for x in ('A1','A2','A3','A4')]; a=[x for x in a if x]
        if a: q.append(max(a)/num(r['ML']))
    if q: out['longest arm']=(round(st.median(q),2),round(min(q),2),round(max(q),2),len(q))
    print(k,len(v),'ML',sorted(num(r['ML']) for r in v)[:1],sorted(num(r['ML']) for r in v)[-1:],out)
for r in sel[:60]: print({k:r.get(k) for k in ('species','ML','MW','HW','FL','FW','ED','A1','A4','WA','sucker_max','funnel','weight_g','source')})
