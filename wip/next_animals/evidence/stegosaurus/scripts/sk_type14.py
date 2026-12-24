"""Largest plate (No. 14) of the type USNM 4934, digitised from Gilmore 1914 pl. 14, and the version scaled for Sophie's lost plate 14."""
import json,numpy as np
from PIL import Image,ImageDraw
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; D=E+'work_skel/gilpl/'
C=[(125,1170),(170,1186),(230,1200),(300,1218),(380,1220),(500,1208),(580,1206),(700,1218),(770,1236),(820,1262),(890,1266),(950,1285),(1000,1276),(1050,1290),(1140,1293),(1200,1278),(1265,1235),(1300,1188),(1345,1140),(1352,1060),(1385,1000),(1405,970),(1395,900),(1405,860),(1388,780),(1350,690),(1386,630),(1385,550),(1400,480),(1418,380),(1410,290),(1395,220),(1380,130),(1350,125),(1300,130),(1290,97),(1240,115),(1190,155),(1140,180),(1060,205),(1010,228),(990,275),(930,292),(870,305),(820,325),(760,360),(700,368),(650,388),(600,402),(550,440),(500,478),(430,495),(350,520),(295,542),(215,600),(165,655),(165,720),(130,805),(112,900),(105,1000),(110,1100)]
im=Image.open(D+'p-181.png').convert('RGB').crop((2500,230,3270,920)).resize((1540,1380),Image.LANCZOS); d=ImageDraw.Draw(im); d.line(C+C[:1],fill=(230,0,0),width=3); d.line([(125,1300),(125+100/.598,1300)],fill=(0,0,0),width=4); d.text((130,1310),'100 mm; front is LEFT in this drawing',fill=(0,0,0)); im.save(E+'figures/overlay_type_largest_plate14_Gilmore_pl14_USNM4934.png')
P=np.array(C,float); k=785/np.ptp(P[:,0]); Q=np.c_[-P[:,0]*k,-P[:,1]*k]     # front to +x
def norm(Q):
    Q=Q-[0,Q[:,1].min()]; H=Q[:,1].max(); y=.08*H; q=np.r_[Q,Q[:1]]; xs=[a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1]) for a,b in zip(q[:-1],q[1:]) if (a[1]-y)*(b[1]-y)<0]; return Q-[(min(xs)+max(xs))/2,0]
T=norm(Q); S=norm(T*[600/np.ptp(T[:,0]),580/np.ptp(T[:,1])])
json.dump(dict(type_mm=T.round(1).tolist(),sophie_mm=S.round(1).tolist(),mm_per_px=k),open(E+'work_skel/type_plate14.json','w'))
print('type: length %.0f height %.0f mm, apex x %.0f'%(np.ptp(T[:,0]),np.ptp(T[:,1]),T[T[:,1].argmax(),0]),'| recommended for Sophie: length %.0f height %.0f apex x %.0f'%(np.ptp(S[:,0]),np.ptp(S[:,1]),S[S[:,1].argmax(),0]))
