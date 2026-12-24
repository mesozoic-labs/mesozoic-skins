import numpy as np
from scipy.ndimage import gaussian_filter1d, gaussian_filter
from scipy.signal import find_peaks
z=np.load('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/pop2_kymo.npz')
fps=30.; pxcm=102.
def edge(s,lo,hi,f0,f1,sg=3,ch=1,sign=+1):
    a=gaussian_filter(s[f0:f1,:,ch],(0.8,sg)); g=np.gradient(a,axis=1)*sign
    # follow: strongest step near the last place
    e=[]; p=None
    for r in g:
        w=np.arange(lo,hi)
        q=r[lo:hi].copy()
        if p is not None: q*=np.exp(-((w-p)/14.)**2)
        k=int(np.argmax(q)); 
        i=lo+k
        if 0<i<len(r)-1:
            d=(r[i-1]-2*r[i]+r[i+1]); o=0.5*(r[i-1]-r[i+1])/d if abs(d)>1e-6 else 0
        else: o=0
        p=i+np.clip(o,-1,1); e.append(p)
    return np.array(e)
for name,k,lo,hi,f0,f1,sign in (('top x=330',2,60,215,0,235,1),('top x=330 late',2,60,215,285,453,1),('rear line late',3,60,260,285,453,1)):
    s=z[f's{k}']; e=edge(s,lo,hi,f0,f1,sign=sign)
    t=np.arange(f0,f1)/fps
    e=gaussian_filter1d(e,1.5)
    tr=gaussian_filter1d(e,28,mode='nearest'); d=e-tr
    pk,_=find_peaks(d,distance=14,prominence=1.0); vl,_=find_peaks(-d,distance=14,prominence=1.0)
    print(name,'range',e.min().round(1),e.max().round(1)); print(' peaks s',t[pk].round(2),' gaps',np.diff(t[pk]).round(2)); print(' valleys',t[vl].round(2),np.diff(t[vl]).round(2))
    print(' amp peak-valley px', [(round(float(d[p]-d[v]),1)) for p,v in zip(pk,vl)])
from PIL import Image, ImageDraw
def pic(k,e,f0,out,zoom=4):
    s=z[f's{k}'].clip(0,255).astype(np.uint8); im=Image.fromarray(s).resize((s.shape[1]*zoom,s.shape[0]*2)); d=ImageDraw.Draw(im)
    d.line([(float(x)*zoom,(f0+i)*2) for i,x in enumerate(e)],fill=(255,0,0),width=1); im.save(out)
pic(2,np.concatenate([edge(z['s2'],60,215,0,235),np.full(50,np.nan)]) [:235],0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/pop2_edge_a.png')
pic(2,edge(z['s2'],60,215,285,453),285,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/pop2_edge_b.png')
pic(3,edge(z['s3'],60,260,285,453),285,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/pop2_edge_c.png')
a=[Image.open(f'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/pop2_edge_{c}.png') for c in 'abc']
W=sum(i.width for i in a); H=max(i.height for i in a); o=Image.new('RGB',(W,H)); x=0
for i in a: o.paste(i,(x,0)); x+=i.width
o.save('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/pop2_edges.png'); print(o.size)
