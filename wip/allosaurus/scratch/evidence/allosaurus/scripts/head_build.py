# Assembles head.json from the parts in scripts/head_parts/*.json (each part: dict with any of the output keys).
import json,glob,os
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
keys=['measurements','outlines','statements','sources','figures','not_found','conflicts','recommendation']
out={'part':'head','species':'Allosaurus fragilis','individual':'USNM 4734 (neotype), see recommendation.skull','frame':'','measurements':[],'outlines':{},'statements':[],'sources':[],'figures':[],'not_found':[],'conflicts':[],'recommendation':{}}
for f in sorted(glob.glob(B+'scripts/head_parts/*.json')):
    d=json.load(open(f))
    for k,v in d.items():
        if k in ('outlines','recommendation'): out[k].update(v)
        elif k in ('measurements','statements','sources','figures','not_found','conflicts'): out[k].extend(v)
        else: out[k]=v
ids=[m['id'] for m in out['measurements']]
dup={i for i in ids if ids.count(i)>1}
if dup: print('DUPLICATE ids',dup)
for m in out['measurements']:
    assert m['status'] in ('measured','estimated','chosen'),m
    for k in ('id','what','value','unit','specimen','source','where','status','how','note'): m.setdefault(k,'')
sid={s['id'] for s in out['sources']}
for m in out['measurements']:
    for s in str(m['source']).split('+'):
        if s.strip() and s.strip() not in sid: print('unknown source',s,'in',m['id'])
json.dump(out,open(B+'head.json','w'),indent=1,ensure_ascii=False)
print({k:(len(out[k])) for k in keys}, os.path.getsize(B+'head.json'))
