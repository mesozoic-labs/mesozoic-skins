"""Segment the plate photographs (white background) of Maidment et al. 2015 Figs 78-84, find the scale bar, list pieces with size in mm."""
import numpy as np, sys, json
from PIL import Image
from scipy import ndimage as nd
D='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/papers/maidment2015/figs/'
Image.MAX_IMAGE_PIXELS=None
def seg(fig,thr=236):
    im=np.asarray(Image.open(D+fig).convert('RGB')).astype(int)
    m=im.min(2)<thr
    m=nd.binary_opening(m,iterations=1)
    lab,n=nd.label(m,structure=np.ones((3,3)))
    ob=nd.find_objects(lab); out=[]
    for i,s in enumerate(ob):
        h=s[0].stop-s[0].start; w=s[1].stop-s[1].start
        a=(lab[s]==i+1).sum()
        if a<800: continue
        mean=im[s][lab[s]==i+1].mean()
        out.append(dict(i=i+1,x0=s[1].start,x1=s[1].stop,y0=s[0].start,y1=s[0].stop,w=w,h=h,area=int(a),solid=a/(w*h),mean=mean))
    return im,lab,out
if __name__=='__main__':
    for f in ['g078.png','g079.png','g080.png','g081.png','g082.png','g083.png','g084.png']:
        im,lab,out=seg(f)
        bars=[o for o in out if o['solid']>0.96 and o['mean']<30]
        print(f,im.shape,'bar',[(b['x0'],b['y0'],b['w'],b['h']) for b in bars])
        if not bars: continue
        b=max(bars,key=lambda b:max(b['w'],b['h'])); s=100./max(b['w'],b['h'])
        for o in out:
            if o['area']<20000: continue
            print('   comp %4d box x %5d-%5d y %5d-%5d  -> %.0f x %.0f mm (w x h)'%(o['i'],o['x0'],o['x1'],o['y0'],o['y1'],o['w']*s,o['h']*s))
