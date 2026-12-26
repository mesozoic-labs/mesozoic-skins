"""Does every name of a block, outline, measurement or file that a text of evidence.json mentions exist?"""
import json,re,os,sys
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
E=json.load(open(B+'evidence.json')); keys=set(); ids={q['id'] for q in E['measurements']}|{q['id'] for q in E['sources']}; outs=set(E['outlines'])
def ks(o):
    if isinstance(o,dict):
        for k,v in o.items(): keys.add(str(k)); ks(v)
    elif isinstance(o,list):
        for v in o: ks(v)
ks(E); vals=set(); bad={}
def path(p):
    o=E
    for k in p.split('.'):
        if isinstance(o,dict) and k in o: o=o[k]
        elif isinstance(o,list) and any(isinstance(q,dict) and k in q for q in o): o=[q[k] for q in o if isinstance(q,dict) and k in q][0]
        else: return False
    return True
def walk(o,p):
    if isinstance(o,dict):
        for k,v in o.items(): walk(v,p+'.'+str(k))
    elif isinstance(o,list):
        for i,v in enumerate(o): walk(v,p+'[%d]'%i)
    elif isinstance(o,str): look(o,p)
def look(s,p):
    for t in re.findall(r'recommendation(?:\.\w+)+',s):
        if not path(t.rstrip('.')): bad.setdefault(t,[]).append(p)
    for t in re.findall(r'/tmp/claude-0/[^\s,;()"\']+',s):
        t=t.rstrip('.:'); 
        if not os.path.exists(t) and not os.path.exists(t.split('*')[0].rsplit('/',1)[0]): bad.setdefault(t,[]).append(p)
    for t in re.findall(r'(?<![\w/.])[A-Za-z][A-Za-z0-9]*(?:_[A-Za-z0-9]+)+(?![\w/])(?!\.(?:py|json|npz|png|md))',s):
        if t in keys or t in ids or t in outs or t in vals: continue
        if any(k.startswith(t) for k in outs|ids|keys): continue
        bad.setdefault(t,[]).append(p)
names=set()
def allv(o):
    if isinstance(o,dict):
        for v in o.values(): allv(v)
    elif isinstance(o,list):
        for v in o: allv(v)
    elif isinstance(o,str) and re.fullmatch(r'\w+',o): vals.add(o)
allv(E); walk(E,'')
print(len(bad),'names without a target')
for k,v in sorted(bad.items()): print(k,len(v),v[:3])
