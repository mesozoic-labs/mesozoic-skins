import json,re,os
P='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; E=json.load(open(P+'evidence.json')); B=open(P+'BRIEF.md').read(); C=open(P+'MODEL_COMPARISON.md').read(); ids={s['id'] for s in E['sources']}
keys=set()
for m in re.findall(r'\[([^\]]{4,120})\]',B): 
    for k in re.split(r'[,;] ?',m):
        k=k.strip()
        if re.match(r'^[a-z_]+\d{4}[a-z]?(_[a-z0-9]+)?$',k): keys.add(k)
print('source keys in the text',len(keys),'unknown:',keys-ids)
lines=E['outlines']
for n in set(re.findall(r'`([A-Za-z_]+[a-z0-9_]*)`',B)): 
    if n.startswith(('pupil','recommended_fin','profile')): print(n, n in lines or n in E['recommendation']['suckers'])
def get(path):
    o=E['recommendation']
    for k in path.split('.'): 
        if k=='recommendation': continue
        o=o[k]
    return o
for n in sorted(set(re.findall(r'`((?:recommendation|motion|shell_inside|colours|stations|joints)\.[A-Za-z_.]+)`',B+C))):
    try: get(n); print('ok  ',n)
    except Exception as e: print('BAD ',n,repr(e))
for f in set(re.findall(r'`((?:surface/)?[A-Za-z0-9_.]+\.(?:png|jpg))',B)): 
    if not os.path.exists(P+'figures/'+f): print('missing figure',f)
bad=[f['path'] for f in E['figures'] if not os.path.exists(f['path'])]; print('figures in the pack',len(E['figures']),'missing',bad)
print('lines',B.count('\n'),'emojis',re.findall(r'[\U0001F300-\U0001FAFF\u2600-\u27BF]',B+C))
