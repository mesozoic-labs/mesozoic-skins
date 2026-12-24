import sys
import pymupdf
from PIL import Image
base='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
d=pymupdf.open(base+'papers/fuchs2020_treatise138/paper.pdf')
pg=d[44]
def crop(name, rect, dpi):
    pix=pg.get_pixmap(clip=pymupdf.Rect(*rect), dpi=dpi)
    pix.save(base+'work_fossils/t138/'+name)
    print(name, pix.width, pix.height, 'pt/px', 72/dpi)
crop('holo_overview_600.png',(62.9,292.8,209.0,575),600)
crop('holo_gladius_900.png',(213,292.8,423,401),900)
crop('palaeoctopus_holo_900.png',(62.9,70,209.0,288),900)
crop('palaeoctopus_glad_900.png',(213,70,423,285),900)
