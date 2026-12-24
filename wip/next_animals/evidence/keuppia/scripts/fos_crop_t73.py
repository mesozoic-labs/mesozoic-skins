import pymupdf
from PIL import Image, ImageOps
import numpy as np
base='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
d=pymupdf.open(base+'papers/donovan_fuchs2016_treatise73/paper.pdf')
pg=d[16]
for i in pg.get_image_info(xrefs=True): print(i['xref'], i['width'], i['height'], [round(v,2) for v in i['bbox']])
s=72/200
pix=pg.get_pixmap(clip=pymupdf.Rect(175*s,794*s,1175*s,1678*s),dpi=300); pix.save(base+'work_fossils/t73/linz_uv_300.png'); print(pix.width,pix.height)
pg=d[22]
for i in pg.get_image_info(xrefs=True): print(i['xref'], i['width'], i['height'], [round(v,2) for v in i['bbox']])
pix=pg.get_pixmap(clip=pymupdf.Rect(175*s,769*s,1175*s,1330*s),dpi=300); pix.save(base+'work_fossils/t73/holo_gladius_300.png'); print(pix.width,pix.height)
im=Image.open(base+'work_fossils/t73/linz_uv_300.png').convert('RGB')
a=np.asarray(im).astype(float)/255
g=np.clip(a**0.45,0,1)
Image.fromarray((g*255).astype('uint8')).save(base+'work_fossils/t73/linz_uv_300_bright.png')
