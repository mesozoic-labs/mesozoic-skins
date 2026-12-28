# copy the fresh check pictures into figures/
from PIL import Image
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'; o=lambda n:Image.open(B+'work_head/'+n).convert('RGB'); f=lambda i,w=1200:i.resize((w,i.height*w//i.width),Image.LANCZOS)
f(o('view_side_full.png').crop((0,150,2320,1800))).save(B+'figures/head_model_side.png'); o('view_back.png').crop((230,300,780,960)).save(B+'figures/head_model_back.png')
g,m=f(o('view_top_G.png')),f(o('view_top_M.png')); t=Image.new('RGB',(1200,g.height+m.height+10),'white'); t.paste(g,(0,0)); t.paste(m,(0,g.height+10)); t.save(B+'figures/head_model_top.png')
o('view_front_photo.png').save(B+'figures/head_model_front_photo.png'); o('render_tables.png').save(B+'figures/head_model_render.png')
o('mount2_left.png').save(B+'figures/skull_2019_mount_USNM4734_left_overlay.png'); o('mount2_right.png').save(B+'figures/skull_2019_mount_USNM4734_right_overlay.png'); print('saved')
