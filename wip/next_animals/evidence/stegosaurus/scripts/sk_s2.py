"""Dempsey 2025 Fig S2: spine line, joints of the reference pose and plate places, read by eye on the full picture; scale from the right femur (868 mm, Maidment Table 3)."""
import json,numpy as np
from PIL import Image,ImageDraw
E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'; OUT=E+'work_skel/'
im=Image.open(E+'papers/dempsey2025/s002/word/media/image2.png').convert('RGB'); a=np.asarray(im).astype(int)
line=[(2478,690),(2454,688),(2417,688),(2382,686),(2342,684),(2304,682),(2265,682),(2227,683),(2185,681),(2144,679),(2100,679),(2061,681),(2017,681),(1963,671),(1924,656),(1888,630),(1857,605),(1818,583),(1782,574),(1733,566),(1680,558),(1628,555),(1570,556),(1515,558),(1465,558),(1400,556),(1330,556),(1262,562),(1215,566),(1120,567),(1050,567),(900,572),(750,578),(600,583),(450,588),(300,591),(150,595),(15,600)]
fem=(596,983); s=868/(fem[1]-fem[0]); hip=(1331,604)
print('scale %.3f mm per px'%s)
P=np.array([((x-hip[0])*s,(hip[1]-y)*s) for x,y in line])
ax=a.min(2)<236   # skeleton silhouette
top=[]; 
for x in range(20,2600,20):
    c=np.where(ax[:,x])[0]
    top.append((x,c))
d=ImageDraw.Draw(im); d.line(line,fill=(220,0,0),width=4)
for p in line: d.ellipse([p[0]-6,p[1]-6,p[0]+6,p[1]+6],outline=(0,0,220),width=2)
d.line([(hip[0],fem[0]),(hip[0],fem[1])],fill=(0,140,0),width=3); d.text((hip[0]+8,(fem[0]+fem[1])//2),'femur 868 mm',fill=(0,120,0))
im.resize((1758,990),Image.LANCZOS).save(E+'figures/overlay_dempsey2025_figS2_spine_line.png')
# plate boxes: components in the upper band
from skimage import measure
l=measure.label(ax,connectivity=2); pl=[]
for r in measure.regionprops(l):
    if r.area>700 and r.centroid[0]<640 and r.bbox[2]<560+110 and r.bbox[0]<620:
        pl.append([r.bbox[1],r.bbox[0],r.bbox[3],r.bbox[2],r.area])
for q in sorted(pl,key=lambda q:-q[0]): print('box x %d..%d y %d..%d  size %d x %d mm  centre x %.0f mm from the hip'%(q[0],q[2],q[1],q[3],(q[2]-q[0])*s,(q[3]-q[1])*s,((q[0]+q[2])/2-hip[0])*s))
json.dump(dict(scale_mm_per_px=s,hip_px=hip,line=P.round(1).tolist()),open(OUT+'s2_line.json','w'))
L=np.linalg.norm(np.diff(P,axis=0),axis=1).cumsum(); print('neck C1 to C13 %.0f mm, back to hips'%(L[11]))
