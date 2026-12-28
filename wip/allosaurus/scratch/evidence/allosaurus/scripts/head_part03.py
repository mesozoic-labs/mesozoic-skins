# Part 03: outlines (DINO 2560 side view, USNM 4734 side and top view, Madsen composite top view) + figures
import json, numpy as np
from PIL import Image, ImageDraw
from skimage import measure
from scipy import ndimage as ndi
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
O={}; F=[]; M=[]
def out(name,pts,source,figure,scale,status,note): O[name]=dict(source=source,figure=figure,scale=scale,points=[[round(float(a),1),round(float(b),1)] for a,b in pts],status=status,note=note)
# --- DINO 2560, side view
d=json.load(open(B+'work_head/dig/closed2560.json')); op=json.load(open(B+'work_head/dig/out2560.json'))
fig='Chure and Loewen 2020 Fig. 16A (line drawing, left side; the specimen is one real articulated skull)'; sc='scale bar 253 px = 100 mm; checked: tooth row of the maxilla 357 mm in the drawing, 357 and 358 mm in Madsen 1976 table 2'
nm={'skull_with_teeth':'skull with teeth','naris':'bony nostril','maxillary_fenestra':'maxillary opening','antorbital_fenestra':'antorbital opening','orbit':'orbit','lateral_temporal_fenestra':'lower temporal opening'}
for k,w in nm.items(): out('side_DINO2560_'+k,d[k],'chure_loewen2020',fig,sc,'measured',w+'; automatic outline, overlay figures/skull_lateral_DINO2560_outline.png; for USNM 4734 multiply x by 0.81 and z by 0.82 (snout) to 0.92 (back)')
out('side_DINO2560_jaw_shut',d['jaw_with_teeth'],'chure_loewen2020',fig,sc,'estimated','lower jaw with teeth, turned shut about the jaw joint by 17.5 degrees from the drawn open position (tips of the lower teeth then reach the edge of the upper jaw, as Chure and Loewen describe for shut skulls)')
out('side_DINO2560_mandibular_fenestra_shut',d['mandibular_fenestra'],'chure_loewen2020',fig,sc,'estimated','outer opening of the lower jaw, turned with the jaw')
out('side_DINO2560_jaw_as_drawn',op['jaw_with_teeth'],'chure_loewen2020',fig,sc,'measured','lower jaw as drawn, open 17.5 degrees')
out('side_DINO2560_upper_tooth_edge',d['upper_tooth_edge'],'chure_loewen2020',fig,sc,'measured','edge of the bone along the upper tooth row')
out('side_DINO2560_dentary_tooth_edge_shut',d['dentary_tooth_edge'],'chure_loewen2020',fig,sc,'estimated','edge of the bone along the lower tooth row, jaw shut')
# --- USNM 4734, side view
u=json.load(open(B+'work_head/usnm_outline.json'))
for k,p in u.items(): out('side_USNM4734_'+k,p,'gilmore1920','Figs 8B, 9A, 10A, 12 and rear half of Plate 4 fig. 2, laid together','each bone scaled by a length in the text (premaxilla 105, maxilla 360, nasal 360, lacrimal 194, rear block by premaxilla-quadrate 640 mm)','estimated','outline of the real bones laid together again; overlay figures/skull_lateral_USNM4734_rearticulated_bones.png'+('; inner view: the outer opening is larger' if k=='maxillary_fenestra' else ''))
# --- Madsen composite, top view
z=np.load(B+'work_head/m76/pl2A_mask.npz'); m=z['m']; s=100/352.8
c=max(measure.find_contours(np.pad(ndi.gaussian_filter(m.astype(float),2),2),.5),key=len)-2; ys,xs=c[:,0],c[:,1]
tip=xs.min(); mid=float(np.mean([np.where(m[:,int(tip)+q])[0].mean() for q in (12,20,30)])); L=(xs.max()-tip)*s
jj=27.0
P=np.c_[(L-jj)-(xs-tip)*s,(mid-ys)*s*-1]   # snout left in the figure: image top = animal's right side when seen from above
P=measure.approximate_polygon(P,.8); out('top_Madsen_composite',P,'madsen1976','Plate 2A (top view, average animal "No. 33", femur 838 mm)','scale bar 352.8 px = 100 mm','measured',f'length tip to rear end of the quadrate {L:.0f} mm; x = 0 at the jaw joint (27 mm in front of the rear end of the quadrate); scaled up to DINO 2560 (x 1.134) it agrees with the widths read off the front photograph of that real skull within 2 to 6 mm')
print('Madsen top length',L,'mid',mid)
# --- USNM 4734, top view as drawn by Gilmore (distance from the snout tip along the roof)
G=dict(cheek_right=[(0,0),(8,-30),(27,-55),(42,-68),(71,-80),(110,-91),(165,-101),(200,-107),(270,-108),(300,-111),(330,-111),(370,-116),(400,-120),(430,-133),(460,-140),(500,-146),(522,-147),(528,-153),(538,-152)],
 cheek_left=[(0,0),(10,25),(27,45),(42,56),(70,69),(85,73),(110,80),(140,85),(170,88),(200,92),(240,93),(280,94),(300,103),(350,116),(420,136),(480,148),(520,150),(530,155),(540,143)],
 roof_right=[(60,-11),(90,-15),(110,-18),(130,-20),(150,-21),(175,-30),(200,-47),(220,-58),(250,-64),(265,-58),(300,-73),(320,-86),(345,-98),(380,-106),(420,-106),(432,-95),(438,-80)],
 roof_left=[(60,10),(90,18),(110,30),(160,34),(180,33),(210,44),(265,60),(300,75),(345,100),(360,105),(420,105),(432,88),(437,68)],
 crest_inner_right=[(265,-57),(300,-51),(340,-52),(380,-56),(410,-57),(425,-62),(438,-80)],
 temporal_right=[(448,-95),(460,-108),(480,-125),(500,-138),(540,-140),(575,-130),(590,-122)],
 temporal_left=[(434,100),(448,112),(470,130),(500,136),(535,140),(570,120),(585,105),(575,85)])
for k,p in G.items(): out('top_USNM4734_'+k,[(-a,b) for a,b in p],'gilmore1920','Plate 4 fig. 1','0.2901 mm per pixel of the scan (from premaxilla-quadrate 640 mm in fig. 2 of the same plate; the roof width 175 mm over the orbits agrees)','measured','x = minus the distance behind the snout tip along the skull roof AS ASSEMBLED about 1915 (the drawing looks square on to the sloping roof, so the quadrates appear 68 mm in front of the occiput); y left positive. Real bone: right premaxilla, left maxilla, both nasals, right lacrimal, frontals, parietals, both postorbitals and squamosals, right jugal and quadratojugal. Plaster: left premaxilla, right maxilla, left jugal and quadratojugal')
json.dump(G,open(B+'work_head/g20/top_points.json','w'))
im=Image.open(B+'work_head/g20/pl_176.png').convert('RGB').crop((380,200,2720,1500)); D=ImageDraw.Draw(im); s2=.2901
col=dict(cheek_right=(255,0,0),cheek_left=(255,0,0),roof_right=(0,0,255),roof_left=(0,0,255),crest_inner_right=(0,150,0),temporal_right=(200,0,200),temporal_left=(200,0,200))
for k,p in G.items(): D.line([((2551-a/s2)-380,(838-b/s2)-200) for a,b in p],fill=col[k],width=6)
im.resize((1400,int(1300*1400/2340))).save(B+'figures/skull_dorsal_USNM4734_gilmore_outline.png')
Image.open(B+'work_head/dig/ov2560.png').save(B+'figures/skull_lateral_DINO2560_outline.png'); Image.open(B+'work_head/dig/closed2560.png').save(B+'figures/skull_lateral_DINO2560_mouth_shut.png'); Image.open(B+'work_head/m76/pl2A_ov.png').save(B+'figures/skull_dorsal_madsen_composite_outline.png')
for f,a,b in [('skull_lateral_DINO2560_outline.png','DINO 2560, left side, with my outlines of skull, jaw and openings','side shape and openings of a real A. fragilis skull'),('skull_lateral_DINO2560_mouth_shut.png','DINO 2560 with the jaw turned shut, mm frame 1.3 px per mm','how skull and jaw fit when shut'),('skull_dorsal_madsen_composite_outline.png','Madsen composite from above with automatic outline','outline from above; also the best picture of the rough beaded nasal ridges and the crest'),('skull_dorsal_USNM4734_gilmore_outline.png','USNM 4734 from above (Gilmore Plate 4 fig. 1) with my outlines: red cheek line, blue roof edge and crest, green inner edge of the crest, purple temporal region','widths of the real animal')]: F.append(dict(path=B+'figures/'+f,shows=a,use=b))
json.dump(dict(outlines=O,figures=F,measurements=M),open(B+'scripts/head_parts/03_outlines.json','w'),indent=1,ensure_ascii=False)
print({k:len(v['points']) for k,v in O.items()})
