# outline of Gilmore 1920 Fig. 4 (skull of USNM 4734 from behind); scale by the paroccipital width 233 mm (text)
import numpy as np, json
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from skimage import measure
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'
im=Image.open(B+'work_head/g20/p29s.png').convert('L'); a=np.asarray(im).astype(float); s=.532; mx,cy=875,684
x0,x1,y0,y1=600,1150,400,905
c=a[y0:y1,x0:x1]; bg=ndi.gaussian_filter(ndi.maximum_filter(c,41),20); ink=c<bg-38
lab=np.zeros_like(ink)
# blank the printed labels (read off the page)
L,n=ndi.label(ndi.binary_dilation(ink,iterations=2)); sz=ndi.sum(ink,L,range(1,n+1)); big=L==(1+int(np.argmax(sz)))
m=ndi.binary_closing(big&ink|False,iterations=5); m=ndi.binary_fill_holes(m); m=ndi.binary_opening(m,iterations=3)
L,n=ndi.label(m); sz=ndi.sum(m,L,range(1,n+1)); m=L==(1+int(np.argmax(sz)))
con=max(measure.find_contours(np.pad(ndi.gaussian_filter(m.astype(float),1.5),2),.5),key=len)-2
P=measure.approximate_polygon(con,1.2)
pts=[(-( (x+x0)-mx)*s, -((y+y0)-cy)*s) for y,x in P]     # y to the animal's left (image left = animal's left in a view from behind), z above the condyle center
json.dump([[round(a,1),round(b,1)] for a,b in pts],open(B+'work_head/dig/back4734.json','w'))
rgb=im.convert('RGB').crop((x0-60,y0-60,x1+60,y1+60)); D=ImageDraw.Draw(rgb); D.line([(x+60,y+60) for y,x in P]+[(P[0][1]+60,P[0][0]+60)],fill=(255,0,0),width=2)
D.line([(mx-x0+60-15,cy-y0+60),(mx-x0+60+15,cy-y0+60)],fill=(0,0,255),width=3); D.line([(mx-x0+60,cy-y0+45),(mx-x0+60,cy-y0+75)],fill=(0,0,255),width=3)
rgb=rgb.resize((rgb.width*2-200,(rgb.height*2)-200)) if False else rgb.resize((1000,int(rgb.height*1000/rgb.width))); rgb.save(B+'figures/skull_back_USNM4734_gilmore_outline.png')
q=np.array(pts); print(len(P),q.min(0),q.max(0),rgb.size)
