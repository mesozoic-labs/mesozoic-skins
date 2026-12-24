"""Places of the plates along the back: type USNM 4934 (Gilmore p. 100), quarry map of Sophie (M15 Fig 3), end-to-end rule, museum mount -> recommended x. Importable: PLACE[n]=dict."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
import json,numpy as np
from sk_spine_clean import CEN,NAMES,HEADJ
from sk_flesh import ST
A=np.array(ST); top=lambda x:np.interp(x,A[:,0],A[:,1])
P=np.array([HEADJ]+[CEN[k] for k in NAMES]); S=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]
IDX={k:i+1 for i,k in enumerate(NAMES)}
def arc(v):               # vertebra number with a fraction, e.g. ('CV',10.5) ; counted along the list
    base={'CV':0,'D':13,'S':27,'CD':31}[v[0]]; i=base+v[1]; return float(np.interp(i,np.arange(len(P)),S))
def skin(s):              # arc length along the vertebra bodies -> point of the skin square above it
    c=np.array([np.interp(s,S,P[:,0]),np.interp(s,S,P[:,1])]); a=np.array([np.interp(s-.09,S,P[:,0]),np.interp(s-.09,S,P[:,1])]); b=np.array([np.interp(s+.09,S,P[:,0]),np.interp(s+.09,S,P[:,1])])
    t=(a-b)/np.linalg.norm(a-b); n=np.array([-t[1],t[0]]); 
    for h in np.arange(.02,.6,.002):
        q=c+n*h
        if q[1]>=top(q[0]): return q,h
LEN={1:45,2:48,3:54,4:57,5:162,6:185,7:199,8:283,9:376,10:473,11:488,12:464,13:584,14:600,15:446,16:428,17:272,18:206,19:114}
TYPE={1:('CV',1),2:('CV',2),3:('CV',3.5),4:('CV',4.5),5:('CV',5.5),6:('CV',6.5),7:('CV',8),8:('CV',10),9:('CV',13.5),10:('D',4),11:('D',7),12:('D',11),13:('CD',2),14:('CD',8)}
MAP={1:('CV',2),2:('CV',3.2),3:('CV',4),6:('CV',5.4),8:('CV',10.5),9:('CV',13.3),10:('D',3.5),16:('CD',21.1),17:('CD',26.1),18:('CD',30)}
MOUNTX={1:2.38,2:2.316,3:2.209,4:2.084,5:1.969,6:1.738,7:1.536,8:1.323,9:1.082,10:.792,11:.427,12:.098,13:-.322,14:-.672,15:-1.095,16:-1.453,17:-1.837,18:-2.063,19:-2.299}
total=sum(LEN.values())/1000.; k=.925; cum=0; RULE={}
for n in LEN: RULE[n]=k*(cum+LEN[n]/2000.); cum+=LEN[n]/1000.
CH={1:.060,2:.110,3:.165,4:.225,5:.315,6:.450,7:.610,8:.810,9:1.115,10:1.470,11:1.900,12:2.360,13:2.900,14:3.400,15:3.865,16:4.275,17:4.595,18:4.785,19:4.925}
near=lambda s:NAMES[int(np.argmin(np.abs(S[1:]-s)))]
def colslope(s): a,b=s-.09,s+.09; return float(np.degrees(np.arctan2(np.interp(a,S,P[:,1])-np.interp(b,S,P[:,1]),np.interp(a,S,P[:,0])-np.interp(b,S,P[:,0]))))
PLACE={n:dict(pitch_column=colslope(CH[n]),arc=CH[n],over=near(CH[n]),skin=[round(float(v),3) for v in skin(CH[n])[0]],type_arc=arc(TYPE[n]) if n in TYPE else None,map_arc=arc(MAP[n]) if n in MAP else None,rule_arc=RULE[n]) for n in LEN}
if __name__=='__main__':
    print('sum of plate lengths %.2f m, back from the neck joint to CD35 %.2f m'%(total,arc(('CD',35))))
    f=lambda v:'  -  ' if v is None else '%.3f'%v
    for n,q in PLACE.items():
        g='' if n==1 else ' step %.3f, half lengths %.3f, overlap %+.0f mm'%(CH[n]-CH[n-1],(LEN[n]+LEN[n-1])/2000.,(LEN[n]+LEN[n-1])/2.-1000*(CH[n]-CH[n-1]))
        print(n,'type',f(q['type_arc']),'map',f(q['map_arc']),'rule',f(q['rule_arc']),'-> arc %.3f over %s, skin x %.3f z %.3f'%(q['arc'],q['over'],*q['skin']),'| mount centre x',MOUNTX[n],g)
