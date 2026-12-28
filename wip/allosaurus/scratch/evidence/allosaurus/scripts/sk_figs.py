# collects the figures of the skeleton part under clear names in figures/ and writes work_skel/figures.json
import json, os
from PIL import Image, ImageDraw
Image.MAX_IMAGE_PIXELS=None
EV='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/'; W=EV+'work_skel/'; F=EV+'figures/'; out=[]
def put(src,name,shows,use,box=None,maxw=2400):
    im=Image.open(src if src.startswith('/') else W+src).convert('RGB')
    if box: im=im.crop(box)
    if im.width>maxw: im=im.resize((maxw,round(im.height*maxw/im.width)),Image.LANCZOS)
    im.save(F+name,optimize=True); out.append(dict(path=F+name,shows=shows,use=use)); print(name,im.size,os.path.getsize(F+name)//1024,'kB')
# neck line on Gilmore fig. 18
im=Image.open(EV+'papers/gilmore1920_hires/pages/osteologyofcarni00gilm_0052.jp2').convert('RGB').crop((540,1380,2480,2620)); d=ImageDraw.Draw(im); q=[(728,2375),(965,2285),(1150,2145),(1335,1975),(1550,1880),(1760,1825),(1925,1840),(2110,1900),(2340,2020)]; q=[(a-540,b-1380) for a,b in q]; d.line(q,fill=(220,0,0),width=6)
for a,b in q: d.ellipse([a-10,b-10,a+10,b+10],outline=(0,60,220),width=5)
im.save(W+'g1920/fig18_line.png')
put('g1920/fig18_line.png','neck_side_USNM8367_gilmore1920_fig18_line.png','neck of USNM 8367 joined by hand, right side, head to the right; line through the middles of the rear faces of the vertebrae','shape of the neck, neck ribs, overlap of the vertebrae')
put('cl2020/ov_mor693.png','skeleton_side_MOR693_outline_chure_loewen2020_fig3E.png','skeleton drawing of MOR 693 (A. jimmadseni) facing right, red: digitised flesh outline without legs, blue: line of the vertebrae','body outline, spine, pelvis, chest; grey bones are restored',maxw=3240)
put('cl2020/D_mirror.png','skeleton_side_DINO11541_chure_loewen2020_fig3D.png','skeleton drawing of DINO 11541 (holotype of A. jimmadseni, not fully grown) facing right','second opinion for the outline',maxw=2600)
put('cl2020/g_pelvis.png','pelvis_side_MOR693_grid_chure_loewen2020_fig3E.png','hip region of the same drawing with a pixel grid (480.5 px = 1 m, hip joint at 1857, 288)','angles of pubis and ischium')
put('cl2020/g_ribs.png','ribs_side_MOR693_grid_chure_loewen2020_fig3E.png','chest of the same drawing with a pixel grid','lower ends and slope of the ribs, shoulder girdle')
put('bates/ov_bates.png','volume_model_MOR693_outlines_bates2009.png','volume model of the mounted cast, side, top and front, with digitised outlines','body outline from above and in front; chest too wide')
put('ov_ilium_left_USNM4734.png','pelvis_left_USNM4734_gilmore1920_pl10_outline.png','sacrum and left hip blade of USNM 4734, turned to face right, outline of the blade','places on the pelvis from the hip joint')
put('g1920/pl8_front_right.png','pelvis_USNM4734_gilmore1920_pl8.png','sacrum of USNM 4734 from the side with the far hip blade behind it (mirrored, front right)','how the hip vertebrae lie against the blade')
put('g1920/pl_0181.jpg','pelvis_rear_below_USNM4734_gilmore1920_pl9.png','sacrum with both hip blades from behind (fig. 1) and from below (fig. 2)','width of the pelvis, distance of the hip sockets')
put('g1920/pl_0182.jpg','pelvis_front_side_USNM4734_gilmore1920_pl10.png','plate 10 as printed: fig. 1 pelvis from the front, fig. 2 left side','width over the sockets')
put('g1920/p185.jpg','pelvis_and_legs_USNM4734_gilmore1920_pl13.png','pelvis and both hind legs of USNM 4734 as mounted in 1920 (about 1/13)','length of the thigh bone; pelvis is tilted 30-37 degrees too steeply, right foot and claws partly plaster')
put('g1920/fig52_grid.png','foot_left_USNM4734_gilmore1920_fig52_grid.png','left foot of USNM 4734 after Marsh, restored (1/8)','look of the foot; toe bones drawn 1.15-1.2 x too long',(680,440,1200,1160))
put('g1920/pp7172.png','wishbone_and_belly_ribs_gilmore1920_fig37_38.png','Fig. 37: the wishbone of USNM 4734, named a double abdominal rib by Gilmore; Fig. 38 pieces of belly ribs of USNM 8367','wishbone, belly ribs')
put('g1920/pp73c.png','belly_basket_gilmore1920_fig39.png','Gilmore\'s tentative cross section of the belly basket','do not use its width')
put('g1920/pl_0187.jpg','belly_ribs_USNM4734_gilmore1920_pl15.png','belly ribs of USNM 4734 as found','number and lie of the belly ribs')
put('g1920/pp_0070.jpg','ribs_USNM8367_gilmore1920_fig36.png','ribs of USNM 8367 from the front (1/4)','bow of the ribs')
put('ov_wishbone_front_USNM4734.png','wishbone_USNM4734_photo_outline.png','museum photograph (CC0) with digitised outline','wishbone')
for p,n,s in((141,'ribs_1_3_5_7_madsen1976_pl39','ribs'),(143,'ribs_9_11_13_14_madsen1976_pl40','ribs'),(145,'shoulder_blade_coracoid_madsen1976_pl41','left shoulder blade and coracoid'),(147,'arm_bones_madsen1976_pl42','left upper arm bone, radius, ulna'),(151,'hand_side_madsen1976_pl44','left hand from the side, single bones'),(155,'ilium_side_below_madsen1976_pl46','left hip blade'),(157,'ilium_above_inner_madsen1976_pl47','left hip blade'),(159,'pubis_ischium_madsen1976_pl48','left pubis and ischium'),(163,'femur_madsen1976_pl50','left thigh bone from four sides'),(165,'tibia_madsen1976_pl51','left shin bone'),(167,'tibia_fibula_ankle_madsen1976_pl52','shin, fibula and ankle'),(171,'foot_side_madsen1976_pl54','left foot from the side, single bones')): put('madsen/ov-%03d.png'%p,n+'_outlines.png',s+', red: digitised outlines, scale bar 10 cm','shape of the bones',maxw=1700)
put('madsen/m-169.jpg','foot_above_madsen1976_pl53.png','left foot from above, single bones, 10 cm bar','widths of the foot bones',maxw=1500)
for f,n,s in(('cs_pre1.jpg','neck_and_front_back_vertebrae_madsen1976.png','neck and first back vertebrae of Madsen side by side'),('cs_pre2.jpg','back_vertebrae_madsen1976.png','back vertebrae of Madsen side by side'),('madsen/cs_caud.jpg','tail_vertebrae_madsen1976.png','tail vertebrae of Madsen side by side')):
    if os.path.exists(W+f): put(f,n,s,'height and width of the spine')
put('mount1981.png','mount_1981_USNM4734_two_photos.png','the mount of 1981 in Washington from the right and from the left (museum photographs, private reference)','pose is not evidence; skull and part of the bones are casts')
put('g1920/t_0177.jpg','shoulder_blades_USNM4734_gilmore1920_pl5.png','plate 5: both shoulder blades of USNM 4734 (about 1/3.85, caption says about one-third); the left one broken and healed','shape of the blade and coracoid, the healed left blade')
put('ov_scapula_USNM4734.png','shoulder_blade_right_USNM4734_outline.png','right shoulder blade with coracoid, outer view, with digitised outline','shoulder girdle of this animal itself')
put('ov_fig46.png','pelvis_USNM4734_marsh_fig46_outline.png','pelvis of USNM 4734 after Marsh (Gilmore Fig. 46, 1/12), left side, animal faces left; red pubis, blue ischium, green hip blade (front border wrongly restored), ring = middle of the socket','pubis and ischium of this animal itself')
put('g1920/t_0179.jpg','hand_right_USNM4734_foot_AMNH324_gilmore1920_pl7.png','plate 7: foot of AMNH 324 (figs 1, 2) and right hand and forearm of USNM 4734 as found (fig. 3)','proportions of the hand, first toe')
for v in('side','top','front'): out.append(dict(path=F+'own_recommended_USNM4734_%s.png'%v,shows='own drawing of the recommended animal, %s view, made only from the tables of this file'%v,use='check of the numbers; start of the sculpture'))
json.dump(out,open(W+'figures.json','w'),indent=1); print(len(out))
