"""Trackway 1CA (holotype of Deltapodus ibericus, El Castellar, Teruel): positions read off the map in Castanera et al. 2024, supplement Fig. S1 (own reading, 400 dpi, 124 px = 1 m)."""
import numpy as np, json
from PIL import Image,ImageDraw,ImageFont
PX=124.0
# n: side, heel (rear end), toe (front end) or None, centre, hand centre or None ; pixels of the page rendered at 400 dpi
T={1:('R',(1460,3182),(1473.3,3125),(1470,3153),None),3:('R',(1463.3,2998.3),(1493.3,2966.7),(1482.3,2982.3),(1500,2939.3)),4:('L',(1433.3,2891.7),(1411.7,2843.3),(1420.7,2868.3),(1434.3,2830)),
5:('R',(1484,2803),(1513,2765),(1498,2783),(1524,2746)),6:('L',(1475,2695),(1460,2658),(1466.7,2675),(1460.7,2641)),7:('R',(1555,2618.3),(1566.7,2575),(1564.7,2597.3),(1585,2556.7)),
8:('L',(1553.3,2523.3),(1531.7,2473.3),(1540,2499),(1516.7,2460)),9:('R',(1601.7,2458.3),(1635,2413.3),(1618.3,2434),(1656,2406.7)),11:('R',(1638.3,2271.7),(1663.3,2216.7),(1652.3,2245),(1676.7,2206)),
13:('R',(1648.3,2061.7),(1678.3,2005),(1664,2033.3),(1708.3,1988.3)),15:('R',(1691.7,1889.3),(1718.3,1843.3),(1707.3,1866.7),(1715,1798)),16:('L',(1670,1790.7),(1643.3,1740),(1652.3,1766.7),None),
17:('R',(1707.7,1728.3),(1750,1685),(1731.7,1706.7),None),18:('L',None,None,(1683.3,1640.7),None),19:('R',None,None,(1776.7,1528.3),None),20:('L',None,None,(1725,1425),None),
21:('R',(1826.7,1391.7),(1861.7,1346.7),(1845,1369.3),(1868.3,1315)),22:('L',(1808.3,1278.3),(1806,1233.3),(1806.7,1255.7),(1831.7,1198.3)),23:('R',(1883.3,1203.3),(1930,1178.3),(1907.3,1190),(1945,1161.7)),
24:('L',(1886.7,1110.7),(1878.3,1061.7),(1882.3,1085),None),25:('R',(1968.3,1016.7),(2008.3,973.3),(1991,995.7),None),26:('L',None,None,(1950,891.7),None),27:('R',(2008.3,849.3),(2055,806),(2032.3,826),(2065,770.7)),
29:('R',(2023.3,671.7),(2040,608.3),(2025,643.3),(2040,593)),30:('L',(1981.7,558.3),(1965,515),(1971.7,536),(1966.7,506.7))}
xy=lambda p: np.array([p[0],-p[1]])/PX            # metres, x to the right of the map, y up the map (= about the direction of travel)
C={n:xy(v[3]) for n,v in T.items()}; side={n:v[0] for n,v in T.items()}
# midline: average of the left row and the right row, each as a smooth function of the count
ns=np.array(sorted(C)); P=np.array([C[n] for n in ns]); sgn=np.array([1. if side[n]=='R' else -1. for n in ns])
# model: centre(n) = polynomial(n) + sgn * half width * normal(n)
deg=5; tn=(ns-15.5)/15
def direction(cx,cy,t):
    dx,dy=np.polyval(np.polyder(cx),t),np.polyval(np.polyder(cy),t); L=np.hypot(dx,dy); return dx/L,dy/L
from scipy.optimize import least_squares
def model(q):
    cx,cy,w=q[:deg+1],q[deg+1:2*deg+2],q[-1]; ux,uy=direction(cx,cy,tn); return np.c_[np.polyval(cx,tn)+sgn*w*uy,np.polyval(cy,tn)-sgn*w*ux]
q0=np.r_[np.polyfit(tn,P[:,0],deg),np.polyfit(tn,P[:,1],deg),0.25]
r=least_squares(lambda q:(model(q)-P).ravel(),q0); q=r.x; cx,cy,w=q[:deg+1],q[deg+1:2*deg+2],q[-1]
out=[]; 
for n,t in zip(ns,tn):
    ux,uy=direction(cx,cy,t); u=np.array([ux,uy]); rgt=np.array([uy,-ux]); s=1 if side[n]=='R' else -1; mid=np.array([np.polyval(cx,t),np.polyval(cy,t)])
    e=dict(n=int(n),side=side[n],beside=float((C[n]-mid)@rgt*s))
    if T[n][1] is not None:
        a=xy(T[n][2])-xy(T[n][1]); e['length']=float(np.linalg.norm(a)); e['turned_out']=float(np.degrees(np.arctan2(a@rgt*s,a@u)))
    if T[n][4] is not None:
        h=xy(T[n][4]); e['hand_beside']=float((h-mid)@rgt*s); d=h-C[n]; e['hand_ahead']=float(d@u); e['hand_out']=float(d@rgt*s)
    out.append(e)
st=[(int(a),float(np.linalg.norm(C[a+2]-C[a]))) for a in ns if a+2 in C]; pc=[(int(a),float(np.linalg.norm(C[a+1]-C[a]))) for a in ns if a+1 in C]
pa=[]; 
for a in ns:
    if a+1 in C and a+2 in C:
        v1,v2=C[a]-C[a+1],C[a+2]-C[a+1]; pa.append((int(a+1),float(np.degrees(np.arccos(v1@v2/np.linalg.norm(v1)/np.linalg.norm(v2))))))
f=lambda v:(round(float(np.mean(v)),3),round(float(np.std(v,ddof=1)),3),round(float(min(v)),3),round(float(max(v)),3),len(v))
g=lambda k:[e[k] for e in out if k in e]
R=dict(stride=f([x[1] for x in st]),pace=f([x[1] for x in pc]),pace_angle=f([x[1] for x in pa]),foot_beside=f(g('beside')),foot_length=f(g('length')),foot_turned_out=f(g('turned_out')),hand_beside=f(g('hand_beside')),hand_ahead=f(g('hand_ahead')),hand_out=f(g('hand_out')),path_length=float(np.sum(np.hypot(*np.diff(np.array([[np.polyval(cx,t),np.polyval(cy,t)] for t in np.linspace(tn[0],tn[-1],400)]),axis=0).T))),halfwidth_fit=float(w))
print('mean, sd, min, max, n'); [print(k,v) for k,v in R.items()]
print('strides',[(a,round(b,2)) for a,b in st]); print('paces',[(a,round(b,2)) for a,b in pc]); print('pace angles',[(a,round(b)) for a,b in pa])
for e in out: print({k:(round(v,2) if isinstance(v,float) else v) for k,v in e.items()})
R['strides']=st; R['paces']=pc; R['pace_angles']=pa; R['prints']=out; R['scale_px_per_m']=PX
json.dump(R,open('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work/trackway_1CA.json','w'),indent=0)
# overlay for checking
I=Image.open('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/papers/castanera2024_tracks/supp/pg/h-02.png').convert('RGB'); d=ImageDraw.Draw(I); F=ImageFont.load_default(size=22)
for n,v in T.items():
    c=(220,0,0) if v[0]=='R' else (0,60,230)
    if v[1]: d.line([v[1],v[2]],fill=c,width=5); x,y=v[2]; d.ellipse([x-6,y-6,x+6,y+6],fill=c)
    x,y=v[3]; d.ellipse([x-5,y-5,x+5,y+5],outline=c,width=3); d.text((x-60,y-10),str(n),fill=c,font=F)
    if v[4]: x,y=v[4]; d.rectangle([x-5,y-5,x+5,y+5],outline=(0,140,0),width=3)
L=[(np.polyval(cx,t)*PX,-np.polyval(cy,t)*PX) for t in np.linspace(tn[0],tn[-1],200)]; d.line(L,fill=(200,0,200),width=3)
I.crop((1350,440,2150,3260)).save('/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/figures/overlay_trackway_1CA_deltapodus_ibericus.png')
