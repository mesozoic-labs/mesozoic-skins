"""Check surface.json: parses, words, source ids, paths, empty fields."""
import json, os, re, sys, collections
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
d=json.load(open(K+'surface.json')); bad=[]
ok={'measured','estimated','chosen'}
src={s['id'] for s in d['sources']}; mid={m['id'] for m in d['measurements']}; sid={s['id'] for s in d['statements']}
print({k:len(v) for k,v in d.items()})
c=collections.Counter(m['status'] for m in d['measurements']); print('measurement status',c)
for m in d['measurements']:
    if m['status'] not in ok: bad.append(('status',m['id'],m['status']))
    [bad.append(('source',m['id'],q)) for q in m['source'].split('; ') if q not in src]
    for k in ('what','value','unit','specimen','where','how'):
        if m.get(k) in (None,''): bad.append(('empty '+k,m['id']))
for s in d['statements']:
    if s['status'] not in ok: bad.append(('status',s['id'],s['status']))
    [bad.append(('source',s['id'],q)) for q in s['source'].split('; ') if q not in src]
for n,o in d['outlines'].items():
    if o['status'] not in ok: bad.append(('outline status',n,o['status']))
    [bad.append(('outline source',n,q)) for q in o['source'].split('; ') if q not in src]
    if len(o['points'])<2: bad.append(('outline points',n))
for f in d['figures']:
    if not os.path.exists(f['path']): bad.append(('figure missing',f['path']))
for s in d['sources']:
    p=s['local_path']
    if p and not os.path.exists(p): bad.append(('source file missing',s['id'],p))
    if s['opened'] not in ('full text','figures only','abstract only','not opened'): bad.append(('opened',s['id'],s['opened']))
# words used in the recommendation
def walk(x,path):
    if isinstance(x,dict):
        if 'basis' in x and x['basis'] not in ok: bad.append(('basis',path,x['basis']))
        for k,v in x.items(): walk(v,path+'/'+str(k))
    elif isinstance(x,list):
        for i,v in enumerate(x): walk(v,path+'[%d]'%i)
    elif isinstance(x,str):
        for ch in x:
            if ord(ch)>0x2190 and ord(ch) not in (0x2212,): bad.append(('odd character',path,hex(ord(ch)))); break
walk(d['recommendation'],'rec')
ids=mid|src|sid
print('ids unique', len(mid)==len(d['measurements']), len(src)==len(d['sources']), len(sid)==len(d['statements']))
for b in bad: print(b)
print('problems',len(bad))
