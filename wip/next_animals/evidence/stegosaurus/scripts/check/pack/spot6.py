# spot check: skull length in head axes, spike length and direction from the bones themselves, plate 13 greatest measure, plate 13 standing height in the scan
import numpy as np, json
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
d=np.load(B+'standing_bones_checked.npz',allow_pickle=True); v,f,b,n=d['v'].astype(float),d['f'],d['bone'],[str(x) for x in d['names']]
def pts(name): return v[np.unique(f[b==n.index(name)])]
S=np.vstack([pts('skull')]); a=np.deg2rad(20); hx=(S[:,0]-2.483)*np.cos(a)-(S[:,2]-1.239)*np.sin(a); hz=(S[:,0]-2.483)*np.sin(a)+(S[:,2]-1.239)*np.cos(a)
print('skull in head axes x %.0f to %.0f = %.0f mm long; y %.0f to %.0f = %.0f wide; z %.0f to %.0f'%(1000*hx.min(),1000*hx.max(),1000*np.ptp(hx),1000*S[:,1].min(),1000*S[:,1].max(),1000*np.ptp(S[:,1]),1000*hz.min(),1000*hz.max()))
R=json.load(open(B+'work_check/fixed.json'))['rec']
for q in R['spikes']:
    P=pts({'left front':'spike_L1'}.get(q['name'],'')) if q['name'] in('left front',) else None
    print(q['name'],q['base'],q['tip_bone'],q['direction'],q['length_m'],q['rise_deg'])
for k in('spike_L1','spike_R1','spike_L2','spike_R2'):
    P=pts(k); c=P.mean(0); u,s,w=np.linalg.svd(P-c,full_matrices=False); ax=w[0]*np.sign(-w[0][0]); t=(P-c)@ax; print(k,'main axis',ax.round(3),'rise %.1f deg, outward %.1f deg'%(np.degrees(np.arcsin(ax[2])),np.degrees(np.arctan2(abs(ax[1]),-ax[0]))),'length along it %.3f'%np.ptp(t))
p=next(q for q in R['plates'] if q['number']==13); P=pts('plate_13'); fw,up=np.array(p['forward_unit']),np.array(p['up_unit']); print('plate 13 along up %.3f, along forward %.3f'%(np.ptp(P@up),np.ptp(P@fw)),{k:p[k] for k in('height_m','length_m','tilt_outward_deg','base_line_pitch_deg','highest_point','in_the_skin_m')})
