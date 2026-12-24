import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/work_check/c98/'
im=Image.open(B+'i14-000.png').convert('L'); print(im.size)
u=im.rotate(-90,expand=True); print(u.size)   # caption reads upright
u.save(B+'fig5_up.png'); w,h=u.size
u.resize((w//2,h//2),Image.LANCZOS).save(B+'../look/c98_fig5_up.png')
