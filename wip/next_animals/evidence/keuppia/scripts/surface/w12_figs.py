import sys, json, shutil; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from db import *
d=load(); K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; F=K+'figures/surface/'
cp=lambda a,b: shutil.copyfile(K+'work_surface/'+a,F+b)
cp('f21/fig1i.png','fresh_suckers_octopus_conispadiceus_fuchs2021_fig1i.png'); cp('allen/c11A.png','living_patch_and_groove_octopus_bimaculoides_allen2014_fig9A.png')
FIG(d,F+'fresh_suckers_octopus_conispadiceus_fuchs2021_fig1i.png','fresh suckers in colour: white dish with fine radial grooves, wide hole with the boss inside, red-brown dotted rim band, skin of the arm with dots, wet highlights','THE reference for the look of a sucker (rim, dish, hole, dots); CC BY, private working copy')
FIG(d,F+'living_patch_and_groove_octopus_bimaculoides_allen2014_fig9A.png','living reef octopus: cobbled patches, eye with level slit and silver lower lid, tan funnel, dark web','reference for the reef look (A), for the eye and the funnel; not the recommended skin')
FIG(d,F+'fin_sections_sepia_officinalis_kier1989_plate2_measured.png','two sections through the fin of a cuttlefish with my marks: muscle 3.6 mm and 3.0 to 3.4 mm thick, bars 1 mm','thickness of a muscular fin')
FIG(d,K+'figures/holotype_keuppia_levante_labelled_drawing_2009fig2B.png','labelled sketch of the holotype (figure 2B of the original description, copy of the fossil team): eye capsules, buccal mass, ink sac, leaked ink, rows of suckers','eye, mouth, ink and sucker rows')
for f in d['figures']:
    if f['path'].endswith('recommended_colours_and_dots.png'): f.update(shows='all recommended colours; six skin patches of 12 x 12 mm with the recommended dots on the base colours; the same patches seen from farther away',use='target for the painter: the average of each patch equals the recommended colour')
    if f['path'].endswith('recommended_sucker_layout.png'): f.update(shows='sucker side of a 188 mm arm drawn from the recommended table: 117 suckers per row, rows shifted by 0.25 of the spacing, leaning 12 deg outward; no two rims touch',use='check of size, spacing and rows')
save(d)
