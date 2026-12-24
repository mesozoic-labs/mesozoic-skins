"""Tick spacing of the rulers in the uncropped photographs embedded in Treatise Online 138 fig. 31 and 83 fig. 12."""
import numpy as np
from PIL import Image, ImageOps
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work_check/'
def load(n): return np.asarray(Image.open(K+n).convert('L')).astype(float)
def per(line,lo,hi):
    s=line-np.convolve(np.pad(line,15,'edge'),np.ones(31)/31,'valid'); n=16384
    F=np.abs(np.fft.rfft(s*np.hanning(len(s)),n)); f=np.fft.rfftfreq(n); m=(f>1/hi)&(f<1/lo); k=np.argmax(F*m); return 1/f[k],F[k]/np.median(F[m])
g=load('t138img/i-007.png'); print('close-up',g.shape)
for y0,y1 in ((698,720),(735,765),(748,769)):
    l=g[y0:y1].mean(0)
    for x0,x1 in ((0,1025),(0,350),(330,680),(680,1025)):
        print(y0,x0,x1,'period %.3f px  p/m %.1f'%per(l[x0:x1],18,40))
h=load('t83img/i-009.png'); print('hyperbolaris',h.shape)
Image.open(K+'t83img/i-009.png').convert('RGB').crop((1880,0,2048,1536)).resize((168*4,1536),Image.LANCZOS).rotate(0).save(K+'hyp_ruler.png')
p=load('t138img/i-004.png'); print('Palaeoctopus',p.shape)
Image.open(K+'t138img/i-004.png').convert('RGB').crop((150,0,280,1014)).resize((130*5,1014*2),Image.LANCZOS).save(K+'pal_ruler.png')
