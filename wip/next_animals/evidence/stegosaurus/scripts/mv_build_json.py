"""Builds movement.json from the parts in scripts/mvj (own code)."""
import sys,os,json,glob,importlib
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,os.path.join(HERE,'mvj'))
import base
for f in sorted(glob.glob(os.path.join(HERE,'mvj','p*.py'))):
    n=os.path.basename(f)[:-3]; mod=importlib.import_module(n); mod.add()
out=base.ROOT+'movement.json'; tmp=out+'.tmp'
json.dump(base.D,open(tmp,'w'),indent=1,ensure_ascii=False); json.load(open(tmp)); os.replace(tmp,out)
ids={s['id'] for s in base.D['sources']}
miss=sorted({q['source'] for q in base.D['measurements']+base.D['statements'] for q_ in [0] if q['source'] not in ids})
print({k:len(v) for k,v in base.D.items()},os.path.getsize(out),'sources without entry:',miss)
from collections import Counter
print(Counter(q['status'] for q in base.D['measurements']))
