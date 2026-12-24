"""Collect the working figures of my part in figures/ (private references, never published)."""
import numpy as np, io, sys, contextlib, os
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; W=K+'work_fossils/'; F=K+'figures/'
sys.path.insert(0,K+'scripts')
def save(src,name,box=None,maxw=1600):
    im=Image.open(src).convert('RGB'); im=im.crop(box) if box else im
    if im.width>maxw: im=im.resize((maxw,round(im.height*maxw/im.width)),Image.LANCZOS)
    im.save(F+name); print(name,im.size)
save(W+'t138/holo_overview_600.png','holotype_keuppia_levante_photo.png')
save(K+'papers/pharyngula2009/i-b968a0c8d751e5c216402f356d677757-keuppia_lg.jpeg','holotype_keuppia_levante_labelled_drawing_2009fig2B.png',(436,0,878,898))
save(W+'holo/map_comb.png','holotype_keuppia_levante_relief_map.png')
save(W+'t138/holo_gladius_900.png','holotype_keuppia_levante_shell_and_crusts.png')
save(W+'t138/shell_overlay.png','overlay_holotype_keuppia_levante_shell_and_crusts.png')
save(W+'hyp/close_overlay.png','overlay_keuppia_hyperbolaris_CRE045_blades_and_crust_discs.png')
save(W+'hyp/pal.png','palaeoctopus_MNHN_B18834_shell_remnants.png')
save(W+'t138/palaeoctopus_holo_900.png','palaeoctopus_newboldi_C32324_photo_2020.png')
save(W+'prot/vampyronassa.png','vampyronassa_holotype_MNHN_B74247.png')
save(W+'t138/page-46.png','styletoctopus_MSNM_i26323.png',(262,294,982,1906))
save(W+'t73/linz_uv_300_bright.png','keuppia_levante_LI2011_arms_uv.png')
save(K+'papers/gonzalezgomez2018_insularis/peerj-06-6015-g003.jpg','octopus_insularis_beaks.png')
# Proteroctopus fin
im=Image.open(W+'prot/proteroctopus.png').convert('RGB'); d=ImageDraw.Draw(im); print(im.size)
fin=[(200,535),(150,520),(115,510),(85,490),(65,500),(58,530),(65,560),(80,590),(100,620),(110,650),(118,680),(140,710),(180,760)]
d.line(fin,fill=(0,140,255),width=4); d.line([fin[-1],fin[0]],fill=(255,220,0),width=3); im.save(F+'overlay_proteroctopus_MNHN03801_fin.png')
# holotype: warped drawing on the photo, everything in one colour code
with contextlib.redirect_stdout(io.StringIO()):
    from fos_tps import warp
    from fos_drawing import D,A
im=Image.open(W+'t138/holo_overview_600.png').convert('RGB'); d=ImageDraw.Draw(im)
def ln(p,c,w=4,close=False):
    q=[tuple(v) for v in warp(p)]; q=q+q[:1] if close else q; d.line(q,fill=c,width=w)
for n in ('body','imprint_left','imprint_right'): ln(D[n],(255,40,40),5)
for n in ('eye_left','eye_right','buccal_mass','leaked_ink','ink_sac'): ln(D[n],(255,220,0),4,True)
for n in ('blade_left','blade_right'): ln(D[n],(255,120,0),4,True)
for n in ('patch_left','patch_right'): ln(D[n],(0,140,255),5)
for n in ('gill_left','gill_right'): ln(D[n],(0,230,120),4,True)
for k,a in A.items():
    ln(a['outer'],(0,230,230),3); ln(a['inner'],(0,230,230),3)
    if a.get('tip_dotted'): ln(a['tip_dotted'],(0,230,230),2)
im.save(F+'overlay_holotype_keuppia_levante_outline_on_photo.png'); print(im.size)
