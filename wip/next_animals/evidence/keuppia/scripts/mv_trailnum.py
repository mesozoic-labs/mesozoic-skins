import sys,json,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/mv')
import ol_trail as o
from scipy.interpolate import UnivariateSpline
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/ol/'
A={k:np.array([(x,y) for x,y,_ in v],float) for k,v in o.arms.items()}
# axis of the bundle: from the head (905,45) to the mean of the points at y=450..500
mid=np.mean([[np.interp(475,a[:,1],a[:,0]),475] for a in A.values() if a[-1,1]>475],axis=0); ax=mid-np.array([905,45.]); ax/=np.hypot(*ax); nr=np.array([ax[1],-ax[0]])   # to the left in the picture?
print('axis',np.degrees(np.arctan2(ax[1],ax[0])).round(1),'mid',mid.round(0))
out={}; Lmax=max(np.hypot(*np.diff(a,axis=0).T).sum() for a in A.values())
for k,a in A.items():
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(a,axis=0).T))]; u=np.linspace(0,s[-1],41); sm=len(s)*4.0; q=np.c_[UnivariateSpline(s,a[:,0],s=sm)(u),UnivariateSpline(s,a[:,1],s=sm)(u)]
    d=np.gradient(q,axis=0); th=np.degrees(np.unwrap(np.arctan2(d@nr,d@ax))); p=(q-np.array([905,45.])); X=p@ax; Y=p@nr
    out[k]=dict(length_px=round(float(s[-1])),length_share=round(float(s[-1]/Lmax),2),dir_first=round(float(th[3])),dir_mid=round(float(th[20])),dir_tip=round(float(th[-3])),turn_total=round(float(np.abs(np.diff(th[2:-2])).sum())),line=[[round(float(a_)),round(float(b_))] for a_,b_ in zip(X[::4],Y[::4])])
    print(k,{a_:b_ for a_,b_ in out[k].items() if a_!='line'})
tips=np.array([v['line'][-1] for v in out.values()]); print('tips',tips.tolist())
print('Lmax px',Lmax)
# angle between the outermost arms (chords)
def ch(k): a=A[k]; v=a[-1]-a[0]; return np.degrees(np.arctan2(v@nr,v@ax))
print({k:round(float(ch(k)),1) for k in A})
json.dump(out,open(R+'trail_num.json','w'))
