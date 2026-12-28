# nerve openings on DINO 2560 (Chure & Loewen 2020 Fig. 16A): small closed loops in the line drawing
import json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
im=Image.open(B+'papers/chure_loewen2020_fig/hi/p21-000.png').convert('RGB'); im=im.crop((0,0,2300,1700)); a=np.asarray(im).astype(int)
dark=a.sum(2)<330; lab,n=ndi.label(~dark); ar=ndi.sum(np.ones_like(lab),lab,np.arange(1,n+1)); ob=ndi.find_objects(lab)
s=.39526; X=lambda p:(2045-p)*s; Z=lambda p:(1045-p)*s
R=[]
for i in range(n):
    if 8<=ar[i]<=420:
        sl=ob[i]; h=sl[0].stop-sl[0].start; w=sl[1].stop-sl[1].start
        if max(h,w)>45 : continue
        cy,cx=ndi.center_of_mass(lab[sl]==i+1); cy+=sl[0].start; cx+=sl[1].start
        # tan surrounding? take ring pixels beyond the line
        y0,y1,x0,x1=max(0,sl[0].start-9),sl[0].stop+9,max(0,sl[1].start-9),sl[1].stop+9; box=a[y0:y1,x0:x1]; tan=((box[...,0]>235)&(box[...,2]<160)).mean()
        if tan<.25: continue
        R.append((X(cx),Z(cy),w*s,h*s,ar[i]*s*s,cx,cy))
R=np.array(R); print(len(R))
d=json.load(open(B+'work_head/dig/closed2560.json')); A=np.radians(d['closing_angle'])
ue=np.array(sorted(d['upper_tooth_edge'])); de=np.array(sorted(d['dentary_tooth_edge']))
up=lambda x:np.interp(x,ue[:,0],ue[:,1]); lo=lambda x:np.interp(x,de[:,0],de[:,1])
def rep(name,sel):
    q=R[sel]; print(name,len(q),'| height over/under edge: median %.0f, 10-90%% %.0f..%.0f'%(np.median(q[:,7]),*np.percentile(q[:,7],[10,90])),'| size (outer of loop, long side) median %.1f, max %.1f'%(np.median(q[:,2:4].max(1)),q[:,2:4].max()))
    return q
hu=R[:,1]-up(R[:,0]); xc=R[:,0]*np.cos(A)-R[:,1]*np.sin(A); zc=R[:,0]*np.sin(A)+R[:,1]*np.cos(A); hl=lo(xc)-zc
R=np.c_[R,hu]
pm=(R[:,0]>719)&(hu>0)&(R[:,1]<215); mx=(R[:,0]<719)&(R[:,0]>360)&(hu>0)&(hu<75)&(R[:,1]<190)
a1=rep('premaxilla',pm); a2=rep('maxilla',mx)
R2=R.copy(); R2[:,7]=hl; R2[:,0]=xc; R2[:,1]=zc; dn=(xc>420)&(xc<785)&(hl>0)&(hl<75)&(R[:,1]<-60)
q=R2[dn]; print('dentary',len(q),'depth below edge median %.0f, 10-90%% %.0f..%.0f'%(np.median(q[:,7]),*np.percentile(q[:,7],[10,90])),'size median %.1f max %.1f'%(np.median(q[:,2:4].max(1)),q[:,2:4].max()))
for n_,z in (('premaxilla',a1),('maxilla',a2),('dentary',q)):
    print(n_,[ (int(round(r[0])),int(round(r[7])),round(float(max(r[2],r[3])),1)) for r in z[np.argsort(-z[:,0])]])
json.dump({k:[[round(float(r[0]),1),round(float(r[1]),1),round(float(max(r[2],r[3])),1),round(float(r[7]),1)] for r in z] for k,z in (('premaxilla',a1),('maxilla',a2),('dentary_as_drawn',q))},open(B+'work_head/dig/foramina.json','w'))
D=ImageDraw.Draw(im)
for z,c in ((a1,(255,0,0)),(a2,(0,0,255)),(q,(0,140,0))):
    for r in z: D.ellipse([r[5]-13,r[6]-13,r[5]+13,r[6]+13],outline=c,width=3)
im.crop((0,300,1150,1650)).resize((1000,1174)).save(B+'work_head/dig/foramina_ov.png')
