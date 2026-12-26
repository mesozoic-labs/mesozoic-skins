"""Is everything the brief names or numbers in the pack? Code names against keys, outlines and files; every number against the numbers of the pack."""
import json, os, re, sys, fnmatch
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
E=json.load(open(B+'evidence.json')); T=open(sys.argv[1] if len(sys.argv)>1 else B+'BRIEF.md').read()
keys=set(); nums=set(); strs=set()
def walk(o):
    if isinstance(o,dict):
        for k,v in o.items(): keys.add(k); note(k); walk(v)
    elif isinstance(o,(list,tuple)):
        for v in o: walk(v)
    elif isinstance(o,bool) or o is None: pass
    elif isinstance(o,(int,float)): nums.add(abs(float(o)))
    else: note(o); strs.add(o)
def note(s):
    for t in re.findall(r'\d+(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?|\.\d+',str(s)): nums.add(float(t.replace(',','')))
walk(E)
names=set(E['outlines'])|keys|strs
files=set(os.listdir(B))|{f for f in os.listdir(B+'figures')}|{'figures/'+f for f in os.listdir(B+'figures')}
bad=[]
for c in sorted(set(re.findall(r'`([^`]+)`',T))):
    ok=c in names or c in files or os.path.exists(B+c) or all(p in keys for p in c.split('.'))
    pat=c.replace('NN','*').replace('...','*')
    ok=ok or ('*' in pat and any(fnmatch.fnmatch(k,pat) for k in names)) 
    if not ok: bad.append(c)
print('code names not found:',bad)
arr=sorted(nums)
import bisect
def has(v,d):
    e=0.5*10**-d+1e-9; i=bisect.bisect_left(arr,v-e); return i<len(arr) and arr[i]<=v+e
miss={}
for ln,l in enumerate(T.split('\n'),1):
    l2=re.sub(r'`[^`]*`|doi \S+|#[0-9a-f]{6}','',l)
    for t in re.findall(r'(?<![\w.])\d+(?:,\d{3})+(?:\.\d+)?|(?<![\w.])\d+(?:\.\d+)?',l2):
        v=float(t.replace(',','')); d=len(t.split('.')[1]) if '.' in t else 0
        cand=[v]+([v/1000,v/100] if d==0 else [v*1000])
        if not has(v,d) and not (d==0 and (has(v/1000,3) or has(v/100,2))) and not (d>0 and has(v*1000,max(0,d-3))): miss.setdefault(ln,[]).append(t)
print('numbers not found:',miss)
