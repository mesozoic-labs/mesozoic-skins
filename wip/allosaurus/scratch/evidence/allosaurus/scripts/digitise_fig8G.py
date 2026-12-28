# Digitise every scale of the authors' drawing (Hendrickx et al. 2022, Fig. 8G) as a polygon in mm.
import sys, json, numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import measure, segmentation, morphology, feature
src, outjson, outpng = sys.argv[1:4]
im = Image.open(src).convert('L'); C=(1585,1010,1885,1230)
S=6; g = np.asarray(im.crop(C).resize(((C[2]-C[0])*S,(C[3]-C[1])*S), Image.BICUBIC)).astype(float)/255
# scale bar: outer black rectangle at right; measure its outer height
bar = g[:int(100*S), int(265*S):int(292*S)] < 0.5
rows = np.where(bar.sum(1) > 0.5*bar.shape[1]*0.6)[0]; top, bot = rows.min(), rows.max()
pxmm = (bot-top+1)/10.0
# middle of the bar's line as an alternative
print('bar px', bot-top+1, 'px per mm', pxmm)
w = g.copy(); w[:int(96*S), int(262*S):]=1; w[:, int(288*S):]=1; w[:int(60*S), :int(15*S)]=1; w[:, :int(6*S)] = 1  # hide bar and bracket
s = ndi.gaussian_filter(w, 0.55*S)
# the drawn field: closing of the dark pixels
dark = ndi.gaussian_filter((w<0.75).astype(float), 0.5*S) > 0.12
field = morphology.closing(dark, morphology.disk(int(2.6*S)))
field = morphology.remove_small_objects(field, 4000); field = ndi.binary_fill_holes(field)
# cell interiors = bright regions; markers from the smoothed brightness distance
bright = s > 0.80
dt = ndi.distance_transform_edt(bright & field)
dts = ndi.gaussian_filter(dt, 0.5*S)
pk = feature.peak_local_max(dts, min_distance=int(3.2*S), threshold_abs=1.0*S*0.55, labels=field.astype(int), exclude_border=False)
mk = np.zeros(g.shape, int)
for i,(r,c) in enumerate(pk,1): mk[r,c]=i
mk = morphology.dilation(mk, morphology.disk(2))
lab = segmentation.watershed(1-s - 0.004*np.minimum(dts,30), mk, mask=field)
props = measure.regionprops(lab)
print('cells', len(props))
np.savez_compressed(outjson.replace('.json','.npz'), lab=lab.astype(np.int16), g=g.astype(np.float32), pxmm=pxmm, S=S)
ov = Image.fromarray((np.clip(g,0,1)*255).astype(np.uint8)).convert('RGB'); d = ImageDraw.Draw(ov)
cells=[]
for p in props:
    m = np.pad(lab[p.slice]==p.label, 2); ct = max(measure.find_contours(m.astype(float),0.5), key=len)
    ct = ct - 2 + [p.slice[0].start, p.slice[1].start]
    ct = measure.approximate_polygon(ct, 0.6*S/2)
    pts = [(float(c)/pxmm, -float(r)/pxmm) for r,c in ct[:-1]]
    a = p.area/pxmm**2
    cells.append(dict(id=p.label, area_mm2=round(a,2), eqd=round(2*np.sqrt(a/np.pi),2), major=round(p.major_axis_length/pxmm,2), minor=round(p.minor_axis_length/pxmm,2), cx=p.centroid[1]/pxmm, cy=-p.centroid[0]/pxmm, pts=pts))
    d.line([(c,r) for r,c in ct], fill=(255,0,0), width=2)
    d.text((p.centroid[1]-8,p.centroid[0]-6), str(p.label), fill=(0,0,255))
ov.save(outpng); print(ov.size)
json.dump(dict(px_per_mm=pxmm, cells=cells), open(outjson,'w'))
e=np.array([c['eqd'] for c in cells]); print('eqd', np.percentile(e,[5,25,50,75,95]).round(2), e.min(), e.max())
