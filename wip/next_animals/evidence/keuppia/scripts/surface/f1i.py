"""f1i.py: measure the fresh Octopus conispadiceus suckers in Fuchs et al. 2021 Fig. 1i (bar in the picture)."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage import color, measure
b='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
im=np.asarray(Image.open(b+'work_surface/f21/fig1i.png').convert('RGB')).astype(float)
# scale bar: white column between black edges at x 72..88
col=im[800:960,76:84].mean((1,2)); k=np.where(col>240)[0]+800; print('white bar rows',k.min(),k.max(),k.max()-k.min()+1)
bk=im[800:960,68:72].mean((1,2)); k2=np.where(bk<60)[0]+800; print('black edge rows',k2.min(),k2.max(),k2.max()-k2.min()+1)
# colour samples (as printed)
def s(n,x0,y0,x1,y1):
    p=im[y0:y1,x0:x1].reshape(-1,3); print(n,'median',np.median(p,0).astype(int),'p10',np.percentile(p,10,0).astype(int),'p90',np.percentile(p,90,0).astype(int))
s('dish pale (right)',1020,540,1150,760); s('dish near orifice',1480,760,1580,820); s('orifice',1230,600,1420,680); s('rim band left sucker',380,600,640,650); s('rim band right sucker',1160,900,1300,950); s('sucker outer wall',250,800,500,1000); s('wall right',1000,880,1080,960); s('skin with dots',1500,980,1780,1050)
# chromatophores on the skin lower right (1450..1799, 950..1055)
def dots(x0,y0,x1,y1,px,name):
    g=color.rgb2lab(im[y0:y1,x0:x1]/255.)[...,0]; d=ndi.gaussian_filter(g,1.2)-ndi.gaussian_filter(g,9)
    mn=(ndi.minimum_filter(d,7)==d)&(d<-2.5); n=mn.sum(); A=(x1-x0)*(y1-y0)/px**2
    print(name,'dots',n,'area mm2 %.1f'%A,'density/mm2 %.0f'%(n/A),'spacing mm %.3f'%np.sqrt(A/n))
    w=d<-2.5; lab,m=ndi.label(w); ar=ndi.sum(w,lab,range(1,m+1)); ar=ar[ar>6]; print('  dot diameter px median %.1f mm %.3f'%(np.median(2*np.sqrt(ar/np.pi)),np.median(2*np.sqrt(ar/np.pi))/px))
px=float(k.max()-k.min()+1)
dots(1560,960,1790,1050,px,'skin beside sucker'); dots(480,590,640,640,px,'rim band left')
