# flesh above and below the line of the vertebrae in the side view of MOR 693 (Chure and Loewen 2020 Fig. 3E, mirrored), square to that line; writes work_skel/mor693.json and an overlay
import json, numpy as np
from PIL import Image, ImageDraw
from scipy.interpolate import PchipInterpolator, CubicSpline
from scipy import ndimage as ni
from skimage import measure
EV='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'; PX=480.5; HX,HY=1857,288
m=np.load(EV+'work_skel/cl2020/mor693_mask.npz')['m'].copy()
# joints between the centra (px), from the skull backwards: head|C1, C1|C2 ... C9|B1, B1|B2 ... B14|S1, S5|Ca1
J=[(2872,110),(2858,103),(2828,97),(2785,92),(2738,100),(2690,118),(2645,148),(2612,175),(2590,215),(2550,255),(2515,262),(2480,262),(2445,261),(2410,259),(2375,257),(2337,255),(2296,250),(2255,245),(2210,238),(2162,230),(2110,224),(2060,222),(2012,222),(1964,230)]
N=['skull|C1','C1|C2','C2|C3','C3|C4','C4|C5','C5|C6','C6|C7','C7|C8','C8|C9','C9|B1']+['B%d|B%d'%(i,i+1) for i in range(1,14)]+['B14|S1']
S=[(1857,250),(1760,255),(1668,260)]
T=[(1622,264),(1581,271),(1541,278),(1500,286),(1463,292),(1425,295),(1387,297),(1349,299),(1311,299),(1271,299),(1230,296),(1188,292),(1143,287),(1097,279),(1053,272),(1005,268),(955,267),(904,265),(858,264),(812,264),(767,264),(720,266),(677,278),(638,288),(595,298),(553,308),(512,320),(472,333),(434,346),(397,358),(360,372),(325,386),(290,400),(255,415),(221,431),(189,445),(159,459),(131,474),(103,493),(75,511),(51,528),(32,546),(18,560)]
line=np.array(J+S+T,float); lab=N+['hip','S mid','S5|Ca1']+['tail %d'%i for i in range(1,len(T)+1)]
s=np.r_[0,np.cumsum(np.hypot(*np.diff(line,axis=0).T))]; fx,fy=PchipInterpolator(s,line[:,0]),PchipInterpolator(s,line[:,1])
# take the legs and the arm away below the body: lower edge drawn by hand where they hide it
cut=[(1640,517),(1668,531),(1692,553),(1720,560),(1760,572),(1830,584),(1897,588),(1960,604),(2010,614),(2050,617),(2070,606),(2090,593),(2134,581),(2174,571),(2214,565),(2254,557),(2294,546),(2334,533),(2374,518),(2414,502)]
im=Image.fromarray((m*255).astype('u1')); d=ImageDraw.Draw(im); d.polygon(cut+[(2414,1070),(1400,1070),(1400,600),(1640,600)],fill=0); m=np.asarray(im)>0
lb,n=ni.label(m); ar=ni.sum(m,lb,range(1,n+1)); m=lb==1+int(np.argmax(ar))
np.savez_compressed(EV+'work_skel/cl2020/mor693_body.npz',m=m)
def ray(p,u):
    d=0
    while d<420:
        x,y=p+u*d
        if not m[int(round(y)),int(round(x))]: break
        d+=0.5
    return d
rows=[]
for l,sv,(x,y) in zip(lab,s,line):
    w=12; dx,dy=fx(sv+w)-fx(sv-w) if sv>w and sv<s[-1]-w else fx(min(sv+w,s[-1]))-fx(max(sv-w,0)),fy(min(sv+w,s[-1]))-fy(max(sv-w,0)); t=np.array([dx,dy])/np.hypot(dx,dy) # toward the tail
    nup=np.array([-t[1],t[0]]); nup=nup if nup[1]<0 else -nup
    u,dn=ray(np.array([x,y]),nup),ray(np.array([x,y]),-nup)
    slope=np.degrees(np.arctan2(dy,-dx)) # front end up positive
    # vertical slice
    col=np.nonzero(m[:,int(x)])[0]
    rows.append(dict(at=l,x=round((x-HX)/PX,3),z_from_hip=round((HY-y)/PX,3),slope=round(float(slope),1),up=round(u/PX,3),down=round(dn/PX,3),vertical_top=round((HY-col.min())/PX,3),vertical_bottom=round((HY-col.max())/PX,3)))
    print('%-9s x %6.3f z %6.3f slope %6.1f up %.3f down %.3f  | top %6.3f bottom %6.3f'%tuple(rows[-1].values()))
c=max(measure.find_contours(m.astype(float),0.5),key=len); c=measure.approximate_polygon(np.c_[c[:,1],c[:,0]],1.2)[:-1]
json.dump(dict(rows=rows,line_px=line.tolist(),labels=lab,body_px=c.round(1).tolist()),open(EV+'work_skel/mor693.json','w'))
o=Image.open(EV+'work_skel/cl2020/E_mirror.png').convert('RGB'); d=ImageDraw.Draw(o); q=[tuple(v) for v in c]; d.line(q+[q[0]],fill=(255,0,0),width=3); d.line([tuple(v) for v in line],fill=(0,90,255),width=3)
for v in line: d.ellipse([v[0]-4,v[1]-4,v[0]+4,v[1]+4],outline=(0,200,0),width=2)
o.save(EV+'work_skel/cl2020/ov_mor693.png'); print(len(c))
