import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts')
import io,contextlib
from PIL import Image,ImageOps
with contextlib.redirect_stdout(io.StringIO()):
    from fos_holo_mm import O,MM
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
im=Image.open(K+'work_fossils/t138/holo_overview_600.png').convert('RGB')
def crop(x0,x1,y0,y1,s):
    b=[int(O[0]-y1/MM),int(O[1]-x1/MM),int(O[0]-y0/MM),int(O[1]-x0/MM)]; c=im.crop(b); return ImageOps.autocontrast(c.resize((c.size[0]*s,c.size[1]*s),Image.BICUBIC),cutoff=0.5)
a=crop(-126,-92,-54,-22,5); b=crop(-126,-92,22,54,5); w=Image.new('RGB',(a.size[0]+b.size[0]+20,max(a.size[1],b.size[1])),'white'); w.paste(b,(0,0)); w.paste(a,(b.size[0]+20,0)); w.save(K+'work_fossils/holo/patch_look.png'); print(w.size)
