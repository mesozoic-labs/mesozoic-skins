# openings of Sophie's scanned head: outline of orbit and nostril from the outer shell of each side; origin moved to the beak tip
import numpy as np, json, sys
from scipy import ndimage as nd
from skimage import measure
from PIL import Image, ImageDraw
W='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_surface/'
P=np.load(W+'skull_cloud.npy'); tip=P[np.argsort(-P[:,0])[:25]].mean(0); print('tip',tip.round(1)); X0=P[:,0].max(); Z0=tip[2]
res=2.0; box=(-165,225,-95,75); H=int((box[3]-box[2])*res); L=int((box[1]-box[0])*res)
def shell(sgn,depth):
    s=P[:,1]*sgn; g=np.full((40,22),-99.); i=((P[:,0]+165)/10).astype(int).clip(0,39); j=((P[:,2]+95)/8).astype(int).clip(0,21); np.maximum.at(g,(i,j),s); g=nd.maximum_filter(g,(3,3)); return s>g[i,j]-depth
out={}
for nm,sgn,dep in(('right',-1,22),('left',1,22)):
    Q=P[shell(sgn,dep)&(P[:,1]*sgn>4)]; m=np.zeros((H,L),bool); m[((box[3]-Q[:,2])*res).astype(int).clip(0,H-1),((Q[:,0]-box[0])*res).astype(int).clip(0,L-1)]=True
    m=nd.binary_closing(m,nd.generate_binary_structure(2,1),iterations=6)
    lab,n=nd.label(~m)
    for part,(sx,sz) in dict(orbit=(0,8),nostril=(162,2)).items():
        k=lab[int((box[3]-sz)*res),int((sx-box[0])*res)]
        if k==0 or k==lab[0,0]: print(nm,part,'not closed'); continue
        h=lab==k; c=max(measure.find_contours(np.pad(h,1).astype(float),.5),key=len)-1; x=c[:,1]/res+box[0]; z=box[3]-c[:,0]/res; a=h.sum()/res**2
        r=measure.regionprops(h.astype(int))[0]
        D=np.hypot(x[:,None]-x[None],z[:,None]-z[None]).max()
        print(nm,part,'x %.0f..%.0f (from tip %.0f..%.0f) z %.0f..%.0f (from tip %.0f..%.0f) area %.0f mm2 long axis %.0f longest line %.0f short axis %.0f centre from tip %.0f, %.0f'%(x.min(),x.max(),x.min()-X0,x.max()-X0,z.min(),z.max(),z.min()-Z0,z.max()-Z0,a,r.major_axis_length/res,D,r.minor_axis_length/res,r.centroid[1]/res+box[0]-X0,box[3]-r.centroid[0]/res-Z0))
        q=np.linspace(0,len(x)-1,60).astype(int)[:-1]; out[part+'_'+nm]=[[round(float(x[i]-X0),1),round(float(z[i]-Z0),1)] for i in q]
# profile of the head: upper and lower edge, half widths
b=np.arange(P[:,0].min(),X0+.1,5.); prof=[]
for u in b:
    k=abs(P[:,0]-u)<3
    if k.sum()>8: q=P[k]; prof.append([round(u-X0,1),round(np.percentile(q[:,2],99.5)-Z0,1),round(np.percentile(q[:,2],.5)-Z0,1),round(np.percentile(q[:,1],99.5),1),round(np.percentile(q[:,1],.5),1)])
out['profile_x_top_bottom_left_right']=prof
for p in prof[::4]: print(p)
json.dump(out,open(W+'sophie_head.json','w'))
