"""Follow the millimetre ticks of the ruler beside the holotype by phase, and fit the lens distortion."""
import numpy as np, json
from PIL import Image
import pymupdf
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
o=np.asarray(Image.open(K+'work_check/t138img/i-005.png').convert('L')).astype(float); H,W=o.shape
# placement of the photograph on the page
d=pymupdf.open(K+'papers/fuchs2020_treatise138/paper.pdf'); pg=d[44]
for im in pg.get_images(full=True):
    if im[2]==923 and im[3]==1230:
        for r,m in pg.get_image_rects(im[0],transform=True): print('placed',r,m); R=r
sx=(R.x1-R.x0)/923; sy=(R.y1-R.y0)/1230
def T_to_native(p):  # T = 600 dpi crop with its corner at 62.9,292.8 pt
    p=np.asarray(p,float); x=62.9+p[:,0]*72/600; y=292.8+p[:,1]*72/600
    return np.c_[(x-R.x0)/sx,(y-R.y0)/sy]
print('native px per T px',72/600/sx,72/600/sy, 'T(0,0)->',T_to_native([(0,0)]),'T(597,1387)->',T_to_native([(597,1387)]))
# signal along the ruler
def xc(y): return 860.5+(842-860.5)*(y-200)/(1090-200)
from scipy.ndimage import map_coordinates
ys=np.arange(172,1118,0.25)
best=None
for off in range(-4,10,1):
    s=np.mean([map_coordinates(o,[ys,xc(ys)+off+dx],order=1) for dx in range(0,4)],axis=0)
    s=s-np.convolve(np.pad(s,20,'edge'),np.ones(41)/41,'valid')
    e=s*np.exp(-2j*np.pi*ys/3.68)
    w=np.hanning(161); w/=w.sum(); a=np.convolve(e,w,'same')
    q=np.abs(a)[80:-80]/ (np.sqrt(np.convolve(s**2,w,'same'))[80:-80]+1e-9)
    if best is None or q.mean()>best[0]: best=(q.mean(),off,a,q)
q,off,a,qq=best; print('offset',off,'coherence',q, 'min',qq.min())
ph=np.unwrap(np.angle(a)); N=ys/3.68+ph/(2*np.pi)   # number of ticks from the picture's top
loc=np.gradient(ys,N)
for y in range(200,1100,75): i=np.argmin(abs(ys-y)); print(y,'local px/mm %.3f'%loc[i],'N %.2f'%N[i],'coh %.2f'%(np.abs(a)[i]))
np.savez(K+'work_check/ruler.npz',ys=ys,N=N,loc=loc)
