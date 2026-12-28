# Outlines of DINO 2560 (Chure & Loewen 2020 Fig. 16A) in skull frame: x forward, z up, origin jaw joint, mm.
import numpy as np, json
from PIL import Image, ImageDraw
from skimage import measure, morphology
from scipy import ndimage as ndi
Image.MAX_IMAGE_PIXELS=None
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
S=np.load(B+'work_head/dig/seg2560.npz'); lw,lo,black,yellow=S['lw'],S['lo'],S['black'],S['yellow']
H,W=lw.shape
out=(lw==1)
MM=100/253.0; X0,Y0=2045.0,1045.0
def tomm(p): # p = array of (x_px,y_px)
    p=np.asarray(p,float); return np.c_[(X0-p[:,0])*MM,(Y0-p[:,1])*MM]
solid=~out
solid[735:1050,2196:2236]=False
solid=solid.copy(); solid[735:1060,2196:2240]=False
# cut skull from jaw
cut=Image.new('L',(W,H),0); d=ImageDraw.Draw(cut)
d.line([(1925,1046),(1946.7,1045),(2010.7,1044),(2036,1060.5),(2089,1045),(2104,1018)],fill=255,width=5)
cutm=np.asarray(cut)>0
sk=solid&~cutm
lab=measure.label(sk,connectivity=1)
R=sorted(measure.regionprops(lab),key=lambda r:-r.area)[:3]
for r in R: print(r.label,r.area,r.bbox)
masks={}
masks['skull_with_teeth']=lab==min(R[:2],key=lambda r:r.bbox[0]).label
masks['jaw_with_teeth']=lab==max(R[:2],key=lambda r:r.bbox[0]).label
masks={k:ndi.binary_fill_holes(v) for k,v in masks.items()}
def contour(m,close=0):
    if close: m=ndi.binary_closing(m,iterations=close)
    m=ndi.binary_fill_holes(m)
    p=np.pad(m,2); c=max(measure.find_contours(ndi.gaussian_filter(p.astype(float),1.0),0.5),key=len)-2
    return c[:,::-1]
op={'naris':([3],[]),'maxillary_fenestra':([5],[]),'antorbital_fenestra':([2],[4412]),'orbit':([4],[1514,5331]),'lateral_temporal_fenestra':([8],[3499,4377]),'mandibular_fenestra':([50],[10360])}
res={}
for k,(a,b) in op.items():
    m=np.isin(lw,a)|np.isin(lo,b); m=ndi.binary_dilation(m,iterations=3); c=contour(m,close=8); res[k]=c
for k in masks: res[k]=contour(masks[k])
def simp(c,tol): return measure.approximate_polygon(c,tol)
J={}
for k,c in res.items():
    s=simp(c,1.2); mm=tomm(s); a=0.5*abs(np.dot(mm[:-1,0],mm[1:,1])-np.dot(mm[1:,0],mm[:-1,1]))
    J[k]=np.round(mm,1).tolist(); print(k,len(s),'x %.0f..%.0f z %.0f..%.0f area cm2 %.1f'%(mm[:,0].min(),mm[:,0].max(),mm[:,1].min(),mm[:,1].max(),a/100))
json.dump(J,open(B+'work_head/dig/out2560.json','w'))
np.savez_compressed(B+'work_head/dig/masks2560.npz',**masks)
im=Image.open(B+'papers/chure_loewen2020_fig/hi/p21-000.png').convert('RGB').crop((0,0,2240,1660)); D=ImageDraw.Draw(im)
cols={'skull_with_teeth':(220,0,0),'jaw_with_teeth':(0,0,220),'naris':(0,140,0),'maxillary_fenestra':(160,0,160),'antorbital_fenestra':(0,140,140),'orbit':(200,80,0),'lateral_temporal_fenestra':(90,90,0),'mandibular_fenestra':(0,120,220)}
for k,c in res.items(): D.line([tuple(p) for p in simp(c,1.2)],fill=cols[k],width=4)
D.ellipse((X0-9,Y0-9,X0+9,Y0+9),outline=(255,0,0),width=4)
im.resize((1680,1245)).save(B+'work_head/dig/ov2560.png')
