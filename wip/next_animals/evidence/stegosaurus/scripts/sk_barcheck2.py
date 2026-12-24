"""Photographs of M15 Figs 67-74: length, narrowest shaft width and end widths of each view in pixels, in mm by the bar, and the length that the printed shaft width would give."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; Image.MAX_IMAGE_PIXELS=None
def run(n,bar,views):
    a=np.array(Image.open(E+'papers/maidment2015/figs/g%03d.png'%n).convert('L')).astype(int); m=np.abs(a-255)>28; m=nd.binary_closing(m,iterations=2); lab,k=nd.label(m); ob=nd.find_objects(lab)
    for (x,y),nm,L0,w0 in views:
        i=[i for i,o in enumerate(ob,1) if abs(o[1].start-x)<4 and abs(o[0].start-y)<4][0]; q=nd.binary_fill_holes(lab[ob[i-1]]==i); 
        if q.shape[1]>q.shape[0]: q=q.T
        yy,xx=np.nonzero(q); P=np.c_[xx,yy].astype(float); c=P.mean(0); w,e=np.linalg.eigh(np.cov((P-c).T)); ax=e[:,1]; t=(P-c)@ax; s=(P-c)@e[:,0]; lo,hi=t.min(),t.max(); H=hi-lo
        g=np.array([np.ptp(s[(t>=lo+f*H-1.5)&(t<=lo+f*H+1.5)]) for f in np.linspace(.02,.98,97)]); mid=g[28:72]; k=100./bar
        print('Fig %d %-30s length %4d px = %4.0f mm by the bar (printed %d); narrowest shaft %3d px = %3.0f mm (printed %s); ends %3.0f and %3.0f mm; length if the printed shaft width is right %s'%(n,nm,H,H*k,L0,mid.min(),mid.min()*k,w0,g[:28].max()*k,g[-28:].max()*k,'%.0f'%(H*w0/mid.min()) if w0 else '-'))
run(67,166,[((72,6),'humerus R A front',450,101),((443,13),'humerus R B rear',450,101)])
run(68,236,[((6,6),'ulna R A front',412,65),((389,19),'ulna R B rear',412,65),((807,20),'ulna R C',412,65),((1129,20),'ulna R D',412,65)])
run(69,336,[((6,8),'radius R A front',312,56),((519,6),'radius R B rear',312,56),((1046,16),'radius R C',312,None),((1371,16),'radius R D',312,None)])
run(72,143,[((33,7),'femur L A front',857,123),((552,26),'femur L B rear',857,123),((30,1295),'femur R G front',868,127),((531,1314),'femur R H rear',868,127)])
run(73,152,[((38,4),'tibia+fibula L A front',495,87),((566,16),'tibia+fibula L C',495,None),((22,882),'tibia L F front',495,87),((314,882),'tibia L G rear',495,87),((659,897),'tibia L H',495,None)])
run(74,224,[((6,6),'fibula R A',467,34),((315,13),'fibula R B',467,34),((659,5),'fibula R C',467,34)])
