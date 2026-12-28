# strict check of skeleton.json: labels, sources, figures, numbers, geometry
import json, math, os, re, numpy as np
EV='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'; d=json.load(open(EV+'skeleton.json')); bad=[]
OK={'measured','estimated','chosen'}
def walk(o,p=''):
    if isinstance(o,float) and not math.isfinite(o): bad.append(('not finite',p))
    if isinstance(o,dict):
        for k,v in o.items():
            if k=='status' and v not in OK: bad.append(('label',p,v))
            walk(v,p+'/'+str(k))
    elif isinstance(o,list): [walk(v,p+'/%d'%i) for i,v in enumerate(o)]
walk(d)
ids=[m['id'] for m in d['measurements']]; bad+=[('double id',i) for i in set(ids) if ids.count(i)>1]
src={s['id'] for s in d['sources']}
def names(t): return [x.strip() for x in re.split(r',| and ',t) if x.strip()]
for m in d['measurements']:
    for k in('id','what','value','unit','specimen','source','where','status','how'):
        if k not in m: bad.append(('field',m.get('id'),k))
    for x in names(m['source']):
        if x not in src and x!='own': bad.append(('source',m['id'],x))
for n,o in d['outlines'].items():
    for k in('source','figure','scale','points','status'):
        if k not in o: bad.append(('outline field',n,k))
    if len(o['points'])<5: bad.append(('few points',n,len(o['points'])))
    for x in names(o['source']):
        if x not in src: bad.append(('outline source',n,x))
for s in d['statements']:
    for x in names(s['source']):
        if x not in src: bad.append(('statement source',s['topic'],x))
for f in d['figures']:
    if not os.path.exists(f['path']): bad.append(('figure missing',f['path']))
for s in d['sources']:
    for p in re.findall(r'/tmp/[^\s;)]+',s['local_path']):
        if not os.path.exists(p): bad.append(('path missing',s['id'],p))
r=d['recommendation']; J={(j['name']):np.array(j['position']) for j in r['joints']}; dist=lambda a,b:round(float(np.linalg.norm(J[a]-J[b])),3)
print('hip-knee',dist('hip','knee'),'knee-ankle',dist('knee','ankle'),'ankle-toe III',dist('ankle','base of toe III (middle)'),'shoulder-elbow',dist('shoulder','elbow'),'elbow-wrist',dist('elbow','wrist'))
sp=r['spine_centres']['points']; print('vertebrae',len(sp),sp[0]['vertebra'],sp[-1]['vertebra'],'stations',len(r['body_stations']),'neck slices',len(r['neck_slices']['slices']),'joints',len(J),'spine joints',len(r['spine_joints']),'bony points',len(r['bony_points']['points']))
low=min((float(v[2]),k) for k,v in J.items()); print('lowest joint',low)
for k,v in r['limb_slices'].items():
    if isinstance(v,dict) and 'slices' in v: print(k,'slices',len(v['slices']))
# bony points inside the flesh of trunk and tail?
st=sorted(r['body_stations'],key=lambda s:s['x']); X=[s['x'] for s in st]; out=[]
for b in r['bony_points']['points']:
    x,y,z=b['position']
    if not(X[0]<x<X[-1]): continue
    t=np.interp(x,X,[s['top'] for s in st]); o=np.interp(x,X,[s['bottom'] for s in st]); w=np.interp(x,X,[s['half_width'] for s in st]); c=np.interp(x,X,[s['widest_at_z'] for s in st])
    h=(t-c) if z>c else (c-o); q=(abs(z-c)/h)**2.3+(abs(y)/w)**2.3
    if q>1: out.append((b['name'],[round(v,3) for v in b['position']],round(q,2)))
print('bony points outside the trunk slices (n=2.3):'); [print('  ',o) for o in out]
print('PROBLEMS:',len(bad)); [print('  ',b) for b in bad[:60]]
