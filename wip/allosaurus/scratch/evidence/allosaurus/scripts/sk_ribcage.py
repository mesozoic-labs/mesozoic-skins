# hang the ribs of Madsen 1976 (plates 21, 22) on the rib facets of his back vertebrae (plates 17-20): width and depth of the chest against the backward slope of the ribs
import json, numpy as np
EV='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
R=json.load(open(EV+'work_skel/ribs_madsen.json'))
# facets in mm from the middle of the centrum: x forward, y outward, z up; read on the plates (px / bar)
F={'rib_3':dict(pp=(14,50,-4),dp=(-34,131,118)),'rib_5':dict(pp=(27,48,51),dp=(-72,117,155)),'rib_7':dict(pp=(31,49,55),dp=(-105,101,160)),'rib_9':dict(pp=(36,52,71),dp=(-86,130,128)),'rib_11':dict(pp=(31,48,79),dp=(-90,123,148))}
# ribs 7 and 9 of USNM 8367 in Gilmore 1920 fig. 36 (1/4 nat. size, right side seen from the front: the midline is at the right), points read on the picture at 0.4 of the scan: 0.7257 mm per px
def gil(H,T,pts):
    H=np.array(H,float); f=lambda p:(np.array(p,float)-H)*[-0.7257,-0.7257]
    return dict(centre_line=np.vstack([f(H),f(pts)]).tolist(),tubercle=f(T).tolist())
R['rib_7_USNM8367']=gil((808,205),(522,203),[(700,235),(600,275),(530,330),(503,440),(480,550),(472,650),(472,750),(478,850),(490,950),(500,1030),(508,1100),(521,1200),(552,1310),(585,1388)])
R['rib_9_USNM8367']=gil((612,118),(345,152),[(520,160),(430,185),(355,240),(310,310),(283,390),(265,470),(257,560),(262,650),(283,745),(322,840),(370,920),(408,980),(442,1042)])
sc=lambda d,k:{a:tuple(k*x for x in b) for a,b in d.items()}
F['rib_7_USNM8367']=sc(F['rib_7'],310/285.); F['rib_9_USNM8367']=sc(F['rib_9'],333/298.)
out={}
for n,f in F.items():
    r=R[n]; C=np.array(r['centre_line']); T=np.array(r['tubercle']); pp,dp=np.array(f['pp'],float),np.array(f['dp'],float)
    u=T/np.hypot(*T); v=np.array([u[1],-u[0]])   # in the page: along head-tubercle, and across it toward the shaft
    a1=C@u; a2=C@v; L=np.hypot(*T)
    e1=(dp-pp)/np.linalg.norm(dp-pp); mid=pp   # head kept on its facet
    # base: direction across e1 that points most straight down
    d=np.array([0,0,-1.]); d-=d@e1*e1; d/=np.linalg.norm(d); b=np.cross(e1,d)
    L2=np.r_[0,np.cumsum(np.hypot(*np.diff(np.vstack([T,C[np.argmin(np.hypot(*(C-T).T)):]]),axis=0).T))][-1]; print(n,'tubercle to end along curve',round(L2),'straight',round(np.hypot(*(C[-1]-T))),'facets',round(np.linalg.norm(dp-pp)),'mm apart, rib',round(L),'mm')
    rows=[]
    for ph in range(-60,61,5):
        e2=np.cos(np.radians(ph))*d+np.sin(np.radians(ph))*b
        P=mid+np.outer(a1,e1)+np.outer(a2,e2); tub=mid+L*e1; end=P[-1]; c=end-tub
        sweep=np.degrees(np.arctan2(-c[0],-c[2])); out_=np.degrees(np.arctan2(c[1],-c[2]))
        rows.append((ph,sweep,out_,P[:,1].max(),end[1],end[2],end[0]))
    for r_ in rows:
        if 0<=r_[1]<=60 and -20<r_[2]<50: print('  roll %4d  backward slope %5.1f  outward slope %5.1f  widest %4.0f  end y %4.0f z %5.0f x %5.0f'%r_)
    out[n]=rows
json.dump({k:[list(map(float,q)) for q in v] for k,v in out.items()},open(EV+'work_skel/ribcage.json','w'))
