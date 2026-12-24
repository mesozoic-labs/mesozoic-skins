import numpy as np
from scipy.ndimage import gaussian_filter1d, gaussian_filter
from scipy.signal import find_peaks
from PIL import Image, ImageDraw
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/'
z=np.load(B+'pop1_kymo.npz'); fps=19.
for k,y0 in ((0,60),(1,80)):
    s=z[f's{k}']   # rgb
    # the background is orange-brown: red much larger than green; blue almost 0. use g/(r+1) and b
    v=gaussian_filter(s[...,2]+0.6*s[...,1],(0.6,1.2)); g=np.gradient(v,axis=1)
    e=[]; p=None
    for r in g:
        w=np.arange(len(r)); q=np.where((w>2)&(w<70),r,0.)
        if p is not None: q=q*np.exp(-((w-p)/9.)**2)
        # first strong rise from the background
        i=int(np.argmax(q)); e.append(i); p=i
    e=np.array(e,float); es=gaussian_filter1d(e,1.0); tr=gaussian_filter1d(es,25,mode='nearest'); d=es-tr; t=np.arange(len(e))/fps
    pk,_=find_peaks(-d,distance=9,prominence=2.0); vl,_=find_peaks(d,distance=9,prominence=2.0)
    print('column',k,'inflated (edge highest) s',t[pk].round(1)); print(' gaps',np.diff(t[pk]).round(2),'median',np.median(np.diff(t[pk])).round(2))
    a=[]
    for i in pk:
        j=vl[vl>i]; 
        if len(j): a.append(e[j[0]]-e[i])
    print(' fall of the edge per breath, px',np.array(a).round(0),' mm',np.round(np.array(a)/12.0,2))
    im=Image.fromarray(s.clip(0,255).astype(np.uint8)).resize((s.shape[1]*3,s.shape[0]*2)); dr=ImageDraw.Draw(im); dr.line([(x*3+1,i*2) for i,x in enumerate(e)],fill=(255,0,0)); im.save(B+f'pop1_edge{k}.png')
a=Image.open(B+'pop1_edge1.png'); h=a.height//2; o=Image.new('RGB',(a.width*2,h)); o.paste(a.crop((0,0,a.width,h)),(0,0)); o.paste(a.crop((0,h,a.width,2*h)),(a.width,0)); o.save(B+'pop1_edges.png'); print(o.size)
