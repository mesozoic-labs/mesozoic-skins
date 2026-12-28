import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from head_teethtab import R
import re
def f(x):
    try: return round(float(x),1)
    except: return None
rows=[]
for d in R[3:]:
    t=str(d.get('C',''))+str(d.get('B',''))
    if 'llosaur' not in t: continue
    p=(d.get('E') or ''); m=re.search(r'(pmx|pm|mx|dt|d)0?(\d+)',p)
    if not m: continue
    q={'pm':'pmx','d':'dt'}.get(m.group(1),m.group(1)); n=int(m.group(2))
    rows.append((q,n,d.get('F','')[:4],d.get('D','')[:46],f(d.get('P')),f(d.get('Q')),f(d.get('R')),f(d.get('S')),f(d.get('AG')),f(d.get('AJ')),(d.get('AP') or '')[:60]))
rows.sort(key=lambda r:({'pmx':0,'mx':1,'dt':2}[r[0]],r[1],r[2]))
print('pos sp specimen CBL CBW CH AL MC DC wear')
for r in rows: print(r[0]+str(r[1]),r[2],r[3],*r[4:10],'|',r[10])
