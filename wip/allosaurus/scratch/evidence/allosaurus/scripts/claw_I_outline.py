# hand claw I of USNM 4734 from Gilmore 1920 plate 7 fig. 3 (page 179 of the PDF at 200 dpi), scale 3.2 px per mm from ulna 263 mm and radius 222 mm on the same photograph
import json, numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import splprep, splev
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
S=3.2
top=[(950,1199),(962,1185),(980,1170),(1003,1154),(1030,1141),(1062,1130),(1100,1124),(1150,1122),(1200,1126),(1250,1138),(1290,1155),(1320,1174),(1345,1196),(1366,1221),(1385,1250),(1398,1277),(1408,1303)]
tip=[(1406,1312)]
under=[(1392,1307),(1372,1294),(1345,1274),(1312,1253),(1280,1240),(1250,1232),(1222,1232),(1203,1240),(1192,1255),(1186,1275),(1180,1296),(1168,1312),(1148,1322),(1120,1327),(1092,1329),(1072,1326)]
joint=[(1060,1312),(1054,1290),(1048,1264),(1036,1240),(1018,1223),(995,1213),(970,1207)]
bone=np.array(top+tip+under+joint,float)
def smooth(p,n,closed=False,s=2.0):
    p=np.array(p,float)
    if closed: p=np.vstack([p,p[:1]])
    t,_=splprep(p.T,s=s*len(p),per=closed); return np.array(splev(np.linspace(0,1,n),t)).T
def arc(p): return np.r_[0,np.cumsum(np.hypot(*np.diff(p,axis=0).T))]
outer=smooth(top+tip,120); inner=smooth(under[:7]+[(1203,1240)],60)
Lo=arc(outer)[-1]/S; chord=np.hypot(*(outer[-1]-outer[0]))/S
hollow=np.array([1036,1240.]); jt=np.hypot(*(outer[-1]-hollow))/S
print('outer curve %.0f mm, chord upper lip to tip %.0f mm, joint hollow to tip %.0f mm'%(Lo,chord,jt))
# circle through the last 60 percent of the outer curve
q=outer[45:]; A=np.c_[2*q,np.ones(len(q))]; b=(q**2).sum(1); c=np.linalg.lstsq(A,b,rcond=None)[0]; ctr=c[:2]; r=np.sqrt(c[2]+ctr@ctr); print('radius of the outer curve %.0f mm'%(r/S))
# curvature angle in the manner of Feduccia: between the normals at the two ends of the outer curve
a=lambda p: np.degrees(np.arctan2(*(p-ctr)[::-1])); print('arc from start to tip', a(outer[-1])-a(outer[45]))
from scipy.interpolate import PchipInterpolator
from scipy.spatial import cKDTree
def sheath(f,wall=3.0,R=110.0,at_tip=14.0,under_wall=3.0):
    """horn sheath: the outer curve grows to f times its length, the added part bends with radius R mm (flatter than the bone); wall mm of horn on top at the root"""
    ext=(f-1)*Lo*S; n0=(outer[-1]-ctr); n0/=np.hypot(*n0); c2=outer[-1]-n0*R*S; th0=np.arctan2(n0[1],n0[0]); ths=th0+np.linspace(0,ext/(R*S),60)
    o=np.vstack([outer[10:],(c2+np.c_[np.cos(ths),np.sin(ths)]*R*S)[1:]]); L=arc(o); o=np.c_[np.interp(np.linspace(0,L[-1],240),L,o[:,0]),np.interp(np.linspace(0,L[-1],240),L,o[:,1])]; L=arc(o)
    d=np.gradient(o,axis=0); n=np.c_[d[:,1],-d[:,0]]; n/=np.hypot(*n.T)[:,None]            # outward (up in the picture)
    u=L/L[-1]; o2=o+n*(wall*(1-u)**0.7*S)[:,None]
    sb=arc(outer)[-1]-arc(outer[:11])[-1]                                                   # where the bone ends along the curve
    ins=np.array(inner); tr=cKDTree(ins)
    # thickness of the bone below the outer curve where the underside lies under it
    s0=0.50*sb; bone_t=np.array([tr.query(p)[0] for p in o])/S
    W=PchipInterpolator([s0,0.75*sb,sb,sb+0.5*ext,sb+ext],[np.interp(s0,L,bone_t)+under_wall,max(np.interp(0.75*sb,L,bone_t)+under_wall+1.5,19),at_tip,at_tip*0.52,0.0])
    k=L>=s0; low=o[k]-n[k]*(W(L[k])*S)[:,None]
    first=ins[np.argsort(-ins[:,0])]; first=ins[ins[:,0]<low[0,0]-6]; first=first[np.argsort(first[:,0])]+np.array([0,under_wall*S])
    low=smooth(list(first[::8])+list(low[::12])+[tuple(low[-1])],90,s=1.5)
    return np.vstack([o2,low[::-1]]),o2
im=Image.open(B+'work_surface/g179-179.png').convert('RGB'); k=2.6; x0,y0,x1,y1=880,1080,1500,1520
v=im.crop((x0,y0,x1,y1)).resize((int((x1-x0)*k),int((y1-y0)*k)),Image.LANCZOS); d=ImageDraw.Draw(v)
P=lambda p:[((x-x0)*k,(y-y0)*k) for x,y in p]
bs=np.vstack([outer,smooth(tip+under+joint+[(950,1199)],160,s=1.0)])
d.line(P(bs)+P(bs[:1]),fill=(220,0,0),width=2)
res={}
for f,col in ((1.30,(0,90,230)),):
    sh,o2=sheath(f); d.line(P(sh)+P(sh[:1]),fill=col,width=2); res[f]=sh; print('sheath',f,'outer curve %.0f mm, chord from the upper lip of the bone %.0f mm, joint hollow to tip %.0f mm'%(arc(o2)[-1]/S+arc(outer[:15])[-1]/S,np.hypot(*(sh[len(o2)-1]-outer[0]))/S,np.hypot(*(sh[len(o2)-1]-hollow))/S))
v.save(B+'figures/overlay_claw_thumb_USNM4734_gilmore1920_pl7.png')
mm=lambda p:[[round(float((x-hollow[0])/S),1),round(float(-(y-hollow[1])/S),1)] for x,y in p]
w=lambda i:0
json.dump(dict(bone=mm(bs[::4]),sheath_1_30=mm(res[1.30][::3]),outer_curve_mm=round(Lo,1),chord_mm=round(float(chord),1),joint_to_tip_mm=round(float(jt),1),radius_mm=round(float(r/S),1)),open(B+'work_surface/claw_I.json','w'))
# depth of the bone claw at its root and in the middle
print('depth at the root (upper edge to lower knob) %.0f mm'%((1329-1124)/S),'depth at mid length %.0f mm'%((1232-1138)/S))
