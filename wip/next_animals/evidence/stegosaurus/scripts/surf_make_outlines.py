# writes work_surface/outl_skin.json from the two digitised photographs, and the overlay/figure PNGs
import sys, json, math, numpy as np, shutil
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from surf_scales import *
import surf_rosette as R5
from PIL import Image
im4=Image.open(IMG+'f-003.jpg').convert('L'); b4=bar(im4); s4=b4[0]/20.0
im5=Image.open(IMG+'f-004.jpg').convert('L'); b5=bar(im5); s5=b5[0]/10.0
H4=im4.height; H5=im5.height
C=cells(S4,n=24)
def mm(p,s,H): return [[round(x/s,2),round((H-y)/s,2)] for x,y in p]
g={}
st=[]
for i,(p,q) in enumerate(zip(C,S4)):
    g['scale_%02d'%i]=mm(p,s4,H4); f=feret(p); st.append((2*math.sqrt(area(p)/s4**2/math.pi),f[0]/s4,f[1]/s4,q[4]))
st=np.array(st)
R=[R5.clip(R5.poly(e,20),R5.BIG,[o for o in R5.RING if o is not e],e) for e in R5.RING]
r={'large_1':mm(R5.BIG,s5,H5)}
for i,p in enumerate(R): r['ring_%02d'%i]=mm(p,s5,H5)
P=np.array([(q[0],q[1]) for q in S4],float)/s4; D=np.hypot(*(P[:,None]-P[None]).transpose(2,0,1)); np.fill_diagonal(D,1e9)
D2=np.sort(D,1)
cl=st[:,3]>0
out=dict(ground=g,rosette=r,stat=dict(px_per_mm_fig4=s4,px_per_mm_fig5=s5,n=len(C),n_clear=int(cl.sum()),eq_median=float(np.median(st[:,0])),eq_mean=float(st[:,0].mean()),eq_sd=float(st[:,0].std()),eq_min=float(st[:,0].min()),eq_max=float(st[:,0].max()),
  long_median=float(np.median(st[:,1])),long_max=float(st[:,1].max()),short_median=float(np.median(st[:,2])),ratio_median=float(np.median(st[:,1]/st[:,2])),nn1=float(np.median(D2[:,0])),nn3=float(np.median(D2[cl][:,:3].mean(1))),
  clear_eq_median=float(np.median(st[cl,0])),faint=[i for i,q in enumerate(S4) if not q[4]]))
# directions between neighbours closer than 5.6 mm
ang=[]
for i in range(len(P)):
    for j in range(i):
        d=P[i]-P[j]
        if np.hypot(*d)<5.6: ang.append(math.degrees(math.atan2(-d[1],d[0]))%180)
h,_=np.histogram(ang,bins=np.arange(0,181,15)); out['stat']['neighbour_dirs_15deg']=h.tolist()
ro=[feret(p) for p in R]; out['stat']['ring_long']=[round(f[0]/s5,1) for f in ro]; out['stat']['ring_short']=[round(f[1]/s5,1) for f in ro]
f=feret(R5.BIG); out['stat']['large_long']=f[0]/s5; out['stat']['large_short']=f[1]/s5; out['stat']['large_area']=area(R5.BIG)/s5**2
json.dump(out,open(B+'work_surface/outl_skin.json','w'))
print(json.dumps(out['stat'],indent=0))
