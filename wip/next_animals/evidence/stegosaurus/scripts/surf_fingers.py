import numpy as np, sys, json
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import morphology as mo, measure
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_surface/maid/'
J=[('im-005.jpg',1.66,{'plate10 left':(10,20,790,850),'plate11 left':(860,20,1701,800)}),('im-007.jpg',1.10,{'plate12 left':(0,60,515,600),'plate13 left':(525,60,1170,730),'plate15 left':(1200,95,1695,680)})]
R={}
for f,s,B in J:
    a=np.asarray(Image.open(b+f).convert('L')).astype(int)
    for n,(x0,y0,x1,y1) in B.items():
        m=a[y0:y1,x0:x1]<238; l,k=ndi.label(m); m=l==1+np.argmax(ndi.sum(m,l,range(1,k+1))); m=ndi.binary_fill_holes(m)
        r=int(14*s); d=mo.disk(r); P=np.pad(m,r+5); c=ndi.binary_erosion(ndi.binary_dilation(P[::1],d),d)[r+5:-r-5,r+5:-r-5]
        g=c&~m; l,k=ndi.label(g); out=[]
        cy=np.where(m.any(1))[0].min(); H=np.ptp(np.where(m.any(1))[0])
        for q in measure.regionprops(l):
            L=q.axis_major_length/s; w=q.axis_minor_length/s
            if L>8 and q.area/s/s>12 and q.centroid[0]<0.72*H: out.append((q.centroid[1]+x0,q.centroid[0]+y0,round(L),round(q.area/s/s/L,1),round(90-abs(np.degrees(q.orientation)) if 0 else np.degrees(q.orientation))))
        out.sort(); C=np.array([(o[0],o[1]) for o in out]); D=np.hypot(*np.diff(C,axis=0).T)/s if len(C)>1 else np.array([0])
        print(n,'height %.0f mm'%(H/s),'gaps',len(out),'depth mm median %.0f max %.0f'%(np.median([o[2] for o in out]),max(o[2] for o in out)),'gap width median %.1f'%np.median([o[3] for o in out]),'gap spacing median %.0f (10-90%% %.0f-%.0f)'%(np.median(D),np.percentile(D,10),np.percentile(D,90)))
        R[n]=dict(gaps=len(out),depth_median=float(np.median([o[2] for o in out])),depth_max=float(max(o[2] for o in out)),gap_width=float(np.median([o[3] for o in out])),spacing=float(np.median(D)),height=float(H/s))
json.dump(R,open(b+'../fingers.json','w'),indent=1)
