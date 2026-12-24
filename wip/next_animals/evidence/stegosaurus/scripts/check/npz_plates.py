import numpy as np, json
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
z=np.load(B+'standing_bones_checked.npz',allow_pickle=True); v=z['v']; f=z['f']; b=z['bone']; N=[str(n) for n in z['names']]
R=json.load(open(B+'work_check/fixed.json'))['rec']
print([n for n in N if 'plate' in n.lower() or 'spike' in n.lower()])
for p in R['plates']:
    n=[q for q in N if q.lower() in ('plate_%02d'%p['number'],'plate_%d'%p['number'],'plate%02d'%p['number'])]
    if not n: print('no mesh',p['number']); continue
    i=np.unique(f[b==N.index(n[0])]); P=v[i]; k=P[:,2].argmax(); print(p['number'],p['side'],n[0],len(P),'top',P[k].round(3),'pack highest',p.get('highest_point'),p['apex'],'| y range',P[:,1].min().round(3),P[:,1].max().round(3),'| lowest z',P[:,2].min().round(3),'x',P[:,0].min().round(3),P[:,0].max().round(3),'moved',p['moved_outward_mm'])
for q in R['spikes']: print(json.dumps(q)[:700])
