"""Snap hand-read arm lines to the middle of the arm (colour mask of the frame), write work/ol/trail_snapped.json and the overlay."""
import sys,subprocess,io,json,numpy as np; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/mv')
import ol_trail as o
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
r=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss','15.75','-i',R+'papers/bluecrab2025/s002.mp4','-frames:v','1','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
im=Image.open(io.BytesIO(r)).convert('RGB'); a=np.array(im).astype(float); g=gaussian_filter(a[...,1],1.2)
def dens(l,step=12):
    l=np.array(l,float); s=np.r_[0,np.cumsum(np.hypot(*np.diff(l,axis=0).T))]; t=np.linspace(0,s[-1],int(s[-1]/step)+1); return np.c_[np.interp(t,s,l[:,0]),np.interp(t,s,l[:,1])]
out={}
for n,l in o.arms.items():
    p=dens(l); t=np.gradient(p,axis=0); t/=np.hypot(*t.T)[:,None]; nrm=np.c_[-t[:,1],t[:,0]]; q=[];w=[]
    for (x,y),(nx,ny) in zip(p,nrm):
        k=np.arange(-24,25); X=x+k*nx; Y=y+k*ny; v=g[np.clip(Y.round().astype(int),0,1079),np.clip(X.round().astype(int),0,1919)]
        best=None; c=np.argmin(v+0.35*np.abs(k)); base=np.percentile(v,85)
        if base-v[c]>14:
            h=(base+v[c])/2; i=c; j=c
            while i>0 and v[i-1]<h: i-=1
            while j<len(k)-1 and v[j+1]<h: j+=1
            if i>0 and j<len(k)-1 and k[j]-k[i]<=34: best=((k[i]+k[j])/2,k[j]-k[i]+1)
        q.append((x+best[0]*nx,y+best[0]*ny) if best else (np.nan,np.nan)); w.append(best[1] if best else np.nan)
    q=np.array(q); w=np.array(w); ok=~np.isnan(q[:,0]); 
    d=q-p; dd=np.where(ok,(d*nrm).sum(1),np.nan)
    # fill the gaps with the neighbours' shift, smooth
    idx=np.arange(len(p)); dd=np.interp(idx,idx[ok],dd[ok]); dd=np.convolve(np.pad(dd,2,mode='edge'),np.ones(5)/5,'valid'); s=p+dd[:,None]*nrm
    out[n]={'points':s.round(1).tolist(),'width':[None if np.isnan(v) else float(v) for v in w]}
    print(n,'points',len(p),'found',int(ok.sum()),'mean shift',np.nanmean(dd).round(1),'widths',[int(v) if v==v else 0 for v in w][::4])
json.dump(out,open(R+'work/ol/trail_snapped.json','w'))
b=im.copy(); d=ImageDraw.Draw(b); cs=[(255,0,0),(255,160,0),(255,255,0),(0,255,0),(0,255,255),(80,120,255),(255,0,255),(255,255,255)]
for (n,v),c in zip(out.items(),cs): l=[tuple(x) for x in v['points']]; d.line(l,fill=c,width=2); d.text((l[-1][0]+4,l[-1][1]),n,fill=c)
w=Image.new('RGB',(1500,1100)); box=(500,30,1000,820)
for k,i in enumerate((im,b)): w.paste(i.crop(box).resize((696,1100),Image.BICUBIC),(k*730,0))
w.save(R+'figures/swim_jet_arms_trailing_octopus_vulgaris_1.6kg_bluecrab2025_overlay.png')
