# outlines of single objects on toned scans or photos: python sk_scan_outline.py SRC OUT.json OVERLAY.png x0 y0 x1 y1 MODE THR CLOSE OPEN [TOL]
# MODE gray: darker than THR; sat: colour distance from the page tone larger than THR
import sys, json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ni
from skimage import measure
src,out,ov=sys.argv[1:4]; x0,y0,x1,y1=map(int,sys.argv[4:8]); mode=sys.argv[8]; thr=float(sys.argv[9]); c=int(sys.argv[10]); o=int(sys.argv[11]); tol=float(sys.argv[12]) if len(sys.argv)>12 else 1.5
im=Image.open(src).convert('RGB'); a=np.asarray(im).astype(float)[y0:y1,x0:x1]
if mode=='gray': m=a.mean(2)<thr
elif mode=='light': m=a.mean(2)>thr
else:
    b=np.median(np.concatenate([a[:8].reshape(-1,3),a[-8:].reshape(-1,3),a[:,:8].reshape(-1,3),a[:,-8:].reshape(-1,3)]),0); m=np.sqrt(((a-b)**2).sum(2))>thr
P=15; m=np.pad(m,P); m=ni.binary_closing(m,iterations=c); m=ni.binary_fill_holes(m); m=ni.binary_opening(m,iterations=o) if o else m
lab,n=ni.label(m); ar=ni.sum(m,lab,range(1,n+1)); m=ni.binary_fill_holes(lab==1+int(np.argmax(ar)))
q=max(measure.find_contours(m.astype(float),0.5),key=len); q=measure.approximate_polygon(np.c_[q[:,1],q[:,0]],tol)[:-1]; q+= [x0-P,y0-P]
json.dump(q.round(1).tolist(),open(out,'w')); d=ImageDraw.Draw(im); w=max(2,im.size[0]//500); L=[tuple(v) for v in q]; d.line(L+[L[0]],fill=(255,0,0),width=w); im.save(ov)
print(out,len(q),'points, box px',q.min(0).round(1),q.max(0).round(1),'size',(q.max(0)-q.min(0)).round(1))
