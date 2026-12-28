# Chure & Loewen 2020 Fig. 3 (idealised A. jimmadseni skull): outlines and widths
import numpy as np, json
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import measure
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
im=Image.open(B+'papers/chure_loewen2020_fig/hi/p6-000.png').convert('L'); a=np.asarray(im); k=3.24
def seg(x0,y0,x1,y1,thr=235):
    s=a[int(y0*k):int(y1*k),int(x0*k):int(x1*k)]<thr; s=ndi.binary_closing(s,iterations=3); l,n=ndi.label(s); big=1+np.argmax(ndi.sum(s,l,range(1,n+1))); return ndi.binary_fill_holes(l==big)
# scale bar
row=a[int(541*k),int(815*k):int(942*k)]<128; 
r=a[int(538*k):int(546*k),int(815*k):int(942*k)]<100; c=np.where(r.any(0))[0]; print('bar px',c.min()+815*k,c.max()+815*k,'len',c.max()-c.min()); s=100/(c.max()-c.min()); print('mm/px',s)
out={}
b=seg(0,440,745,680); ys,xs=np.where(b); print('dorsal px box',xs.min(),xs.max(),ys.min(),ys.max(),'len mm',(xs.max()-xs.min())*s,'width',(ys.max()-ys.min())*s)
mid=np.mean([np.where(b[:,xs.min()+q])[0].mean() for q in (15,30,60)])
L=596.
for d in (10,20,40,60,76,90,120,160,200,240,280,320,360,400,440,460,480,500,520,540,560,580,600,620):
    y=np.where(b[:,int(xs.min()+d/s)])[0]; print('dorsal t=%d mm (%.2f L): right %.0f left %.0f'%(d,d/L,(y.max()-mid)*s,(mid-y.min())*s),end=' | ')
print()
p=seg(755,120,1000,515); ys,xs=np.where(p); print('posterior box mm: width',(xs.max()-xs.min())*s,'height',(ys.max()-ys.min())*s)
cx=(xs.min()+xs.max())/2
for h in (5,20,40,60,80,100,120,140,160,180,200,220,240,260,280,300,320,330):
    i=int(ys.max()-h/s)
    if i<0: continue
    x=np.where(p[i])[0]; print('post h=%d: %.0f..%.0f'%(h,(x.min()-cx)*s,(x.max()-cx)*s),end=' | ')
