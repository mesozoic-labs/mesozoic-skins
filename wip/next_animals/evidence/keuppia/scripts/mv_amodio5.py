import numpy as np, json
from scipy.signal import find_peaks
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/'
z=np.load(R+'amodio_cycle.npz'); t,W,L,v=z['t'],z['W'],z['L'],z['v']
def ext(sig,lo,hi,mx=True):
    m=(t>=lo)&(t<=hi); i=np.where(m)[0]; j=i[np.argmax(sig[i]*(1 if mx else -1))]
    if 0<j<len(t)-1:
        a,b,c=sig[j-1],sig[j],sig[j+1]; d=a-2*b+c; return t[j]+(0.5*(a-c)/d if abs(d)>1e-9 else 0)*(t[1]-t[0])
    return t[j]
mx=[ext(W,7.2,7.7),ext(W,8.2,8.5),ext(W,8.85,9.1),ext(W,9.6,9.95)]; mn=[ext(W,7.9,8.2,False),ext(W,8.6,8.85,False),ext(W,9.3,9.6,False)]
vp=[ext(v,7.8,8.2),ext(v,8.5,8.9),ext(v,9.2,9.6)]; vm=[ext(v,7.1,7.5,False),ext(v,8.15,8.4,False),ext(v,8.85,9.1,False),ext(v,9.6,9.9,False)]
print('widest',np.round(mx,2),'narrowest',np.round(mn,2)); print('speed peaks',np.round(vp,2),'speed lows',np.round(vm,2))
print('periods (widest to widest)',np.diff(mx).round(2),'mean',np.diff(mx).mean().round(2)); print('contraction s',(np.array(mn)-np.array(mx[:3])).round(2),'share',((np.array(mn)-np.array(mx[:3]))/np.diff(mx)).round(2)); print('filling s',(np.array(mx[1:])-np.array(mn)).round(2))
print('width drop %',[round(100*(np.interp(b,t,W)/np.interp(a,t,W)-1),1) for a,b in zip(mx,mn)],'rise %',[round(100*(np.interp(b,t,W)/np.interp(a,t,W)-1),1) for a,b in zip(mn,mx[1:])])
print('length at narrowest vs widest %',[round(100*(np.interp(b,t,L)/np.interp(a,t,L)-1),1) for a,b in zip(mx,mn)])
print('speed peaks',np.interp(vp,t,v).round(2),'lows',np.interp(vm,t,v).round(2))
ph=np.linspace(0,1,21); CW=[];CL=[];CV=[]
for a,b in zip(mx,mx[1:]):
    tt=a+ph*(b-a); w=np.interp(tt,t,W)/np.interp(tt,[a,b],np.interp([a,b],t,W)); l=np.interp(tt,t,L)/np.interp(tt,[a,b],np.interp([a,b],t,L)); s=np.interp(tt,t,v); CW.append(w); CL.append(l); CV.append(s/s[:-1].mean())
CW,CL,CV=map(np.array,(CW,CL,CV))
print('phase width length speed'); 
for i,p in enumerate(ph): print(f'{p:.2f} {CW[:,i].mean():.3f} ({CW[:,i].min():.3f}-{CW[:,i].max():.3f})  {CL[:,i].mean():.3f}  {CV[:,i].mean():.2f} ({CV[:,i].min():.2f}-{CV[:,i].max():.2f})')
m=(t>=mx[0])&(t<=mx[-1]); print('mean speed over 3 cycles DML/s',v[m].mean().round(2))
json.dump({'phase':ph.round(2).tolist(),'width':CW.mean(0).round(3).tolist(),'width_min':CW.min(0).round(3).tolist(),'width_max':CW.max(0).round(3).tolist(),'length':CL.mean(0).round(3).tolist(),'speed':CV.mean(0).round(2).tolist(),'speed_min':CV.min(0).round(2).tolist(),'speed_max':CV.max(0).round(2).tolist(),'widest_s':np.round(mx,2).tolist(),'narrowest_s':np.round(mn,2).tolist(),'speed_peak_s':np.round(vp,2).tolist(),'speed_low_s':np.round(vm,2).tolist()},open(R+'amodio_cycle.json','w'))
