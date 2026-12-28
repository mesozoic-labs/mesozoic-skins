# centre line, length along the curve and width of the ribs on plates 21 and 22 of Madsen 1976; writes work_skel/ribs_madsen.json
import json, numpy as np, sys
from PIL import Image, ImageDraw
from skimage.morphology import skeletonize
from skimage.graph import route_through_array
from scipy import ndimage as ni
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
import sk_outline as so
EV=so.EV
# head tip, tubercle tip, lower end on the page (px); read on the grid pictures
P={'rib_1':((332,1052),(552,985),(647,1765)),'rib_3':((352,880),(568,762),(833,1735)),'rib_5':((520,712),(722,580),(963,1655)),'rib_7':((812,585),(1026,455),(1190,1600)),
   'rib_9':((335,962),(590,862),(855,1897)),'rib_11':((490,768),(785,758),(1012,1582)),'rib_13':((668,684),(908,642),(1152,1382))}
out={}
for n,pg,box,bar,flip,k,why in so.C:
    if n not in P: continue
    t,c=so.PAR.get('rib'); m,(ox,oy)=so.mask(pg,box,t,c,opn=3); dist=ni.distance_transform_edt(m)
    cost=np.where(m,1/(dist+0.5)**1.5,1e4); s=100./bar
    def near(p):
        x,y=int(p[0]-ox),int(p[1]-oy); yy,xx=np.nonzero(m); i=np.argmin((xx-x)**2+(yy-y)**2); return yy[i],xx[i]
    H,T,L=[near(p) for p in P[n]]
    a=np.array(route_through_array(cost,H,L,fully_connected=True,geometric=True)[0],float)
    def smooth(a,w=21):
        a=np.pad(a,((w,w),(0,0)),mode='edge'); f=ni.gaussian_filter1d(a,w/3,axis=0)[w:-w]; return f
    a[:]=smooth(a); seg=np.r_[0,np.cumsum(np.hypot(*np.diff(a,axis=0).T))]*s
    # where the tubercle meets the centre line: nearest point
    j=int(np.argmin(np.hypot(a[:,0]-T[0],a[:,1]-T[1])))
    Lh,Ls=seg[j],seg[-1]-seg[j]
    chord=np.hypot(*(np.array(T)-np.array(L)))*s; HT=np.hypot(*(np.array(T)-np.array(H)))*s; HL=np.hypot(*(np.array(H)-np.array(L)))*s
    # shaft from the tubercle tip to the lower end along the curve: tubercle to centre line plus rest
    arc=Ls+np.hypot(*(a[j]-np.array(T)))*s
    q=np.linspace(0,seg[-1],13); cx=np.interp(q,seg,a[:,1]); cy=np.interp(q,seg,a[:,0]); w=np.interp(q,seg,2*dist[a[:,0].round().astype(int),a[:,1].round().astype(int)]*s)
    pts=np.c_[(cx-H[1])*s,-(cy-H[0])*s]; tub=[(T[1]-H[1])*s,-(T[0]-H[0])*s]
    # greatest bow of the shaft from the chord tubercle-lower end
    v=np.array([L[1]-T[1],L[0]-T[0]],float); v/=np.hypot(*v); r=np.c_[a[j:,1]-T[1],a[j:,0]-T[0]]; bow=float(np.abs(r[:,0]*v[1]-r[:,1]*v[0]).max()*s)
    out[n]=dict(head_to_lower_end_along_curve=float(seg[-1]),tubercle_to_lower_end_along_curve=float(arc),tubercle_to_lower_end_straight=float(chord),head_to_tubercle=float(HT),head_to_lower_end_straight=float(HL),bow=bow,centre_line=pts.round(1).tolist(),width=w.round(1).tolist(),tubercle=np.round(tub,1).tolist(),page=pg)
    print(n,{k:(round(v) if isinstance(v,float) else None) for k,v in out[n].items() if isinstance(v,float)},'widths',w.round(0).astype(int).tolist())
json.dump(out,open(EV+'work_skel/ribs_madsen.json','w'))
