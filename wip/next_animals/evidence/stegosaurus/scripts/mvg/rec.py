"""rig.py with the RECOMMENDED skeleton of the bone researcher (standing_bones_sophie.npz) in place of the older posed one (own code; his file is only read)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvg')
import numpy as np, json, rig
R0='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
z=np.load(R0+'standing_bones_sophie.npz'); V,F,bone,names=z['v'].astype(float),z['f'],z['bone'],[str(n) for n in z['names']]
SK=json.load(open(R0+'skeleton.json'))['recommendation']; REC={p['number']:p for p in SK['plates']}
num=lambda n:int(''.join(c for c in n if c.isdigit())[:2])
def kind(n):
    if n.startswith(('CV','C1','neck_rib')): return 'axial'
    if n.startswith(('CD','chevron')): return 'axial'
    if n.startswith(('femur','shin','foot','humerus','forearm','hand','scapula')) or n in('skull','jaw'): return n
    if n.startswith(('plate','spike')): return 'axial'
    return 'trunk'
rng=np.random.default_rng(1); a,b,c=V[F[:,0]],V[F[:,1]],V[F[:,2]]; ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2; k=rng.choice(len(F),700000,p=ar/ar.sum()); r=np.sort(rng.random((700000,2)),axis=1)
rig.Q=a[k]*r[:,:1]+b[k]*(r[:,1:]-r[:,:1])+c[k]*(1-r[:,1:]); bk=bone[k]
part=np.array([kind(n) for n in names]); rig.PT=part[bk]
code=np.full(len(names),-1); rig.plate={}; rig.ARM={}; rig.spk={}
for i,n in enumerate(names):
    if n.startswith('plate'): code[i]=1000+num(n); rig.plate[1000+num(n)]=num(n); rig.ARM[str(num(n))]=dict(base_centre=rig.S[REC[num(n)]['over_vertebra']])
    if n.startswith('spike'): code[i]=2000+i; rig.spk[2000+i]='CD36' if n[-1]=='1' else 'CD39'
rig.RK=code[bk]
sp={'left front':'L1','right front':'R1','left rear':'L2','right rear':'R2'}
rig.SP.clear()
for s in SK['spikes']: q=sp[s['name']]; rig.SP[q]=dict(over='CD36' if q[-1]=='1' else 'CD39',tip=s['tip_bone'],rank=-5)
