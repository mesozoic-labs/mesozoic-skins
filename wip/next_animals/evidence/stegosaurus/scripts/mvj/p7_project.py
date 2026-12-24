from base import *
def add():
    P="main project's training model stegosaurus_stenops (build.py, axial.py, limbs.py, walk.py, validate.py)"; S='project_model'
    def q(id,what,v,u,where,note=''): m(id,what,v,u,P,S,where,'measured','read from the code or computed from its positions',note)
    q('proj_joints','joint positions, world: hips; shoulders; wheelbase; straight hip-shoulder distance; slope','(-0.62, +-0.30, 1.49); (0.80, +-0.255, 0.95); 1.42; 1.519; 20.8 deg','m, deg','build.py, limbs.py')
    q('proj_links','joint spacings used: hip-knee; knee-ankle; foot height; shoulder-elbow; elbow-wrist; hand height','0.868; 0.498; 0.228; 0.450; 0.312; 0.216','m','limbs.py','these are whole BONE lengths')
    q('proj_rest_angles','rest pose inside angles: knee; elbow','133; 148','deg','limbs.py')
    q('proj_limits','joint limits','leg roll +-31.5; leg pitch +-54.4; elbow -86 / +29 from rest; knee -29 / +92; ankle and wrist +-68.8; neck pitch +-12, yaw +-16.6 (one joint); tail yaw 4 x +-12 = +-48; tail pitch +-8 at two links; no joint for skull, jaw, shoulder blade','deg','build.py, axial.py')
    q('proj_masses','masses: pelvis 395, ribs 490, chest 208, trunk armour 30, neck 29, skull 19, tail 185, each fore limb 25, each hind limb 77; total',1560,'kg','axial.py, limbs.py')
    q('proj_walk','walk: stride; stride time; speed; duty; footfall; same-side fore after hind','0.46 m; 1.85 s; 0.249 m/s; 0.76; right hind, right fore, left hind, left fore; 0.227 to 0.232','','walk.py, validate.py','stride 0.31 x hip height, Froude number 0.0042')
    q('proj_body_motion','body motion in the walk: up/down; sideways; pitch; roll; yaw','5.7 mm; 22.3 cm in all; 0.17; 0.66; 0.45 deg','','validate.py')
    q('proj_track','track width hands; feet','0.51 (0.502 in the walk); 0.60 (0.568)','m','limbs.py, validate.py')
    q('proj_load','share of the weight on the hind legs: standing; walking','80.5; 78.2','%','validate.py')
    q('proj_heights','snout height; tail tip height; foot clearance','0.62 to 0.68; 1.11 or more (1.275 at rest); 0.072 to 0.079','m','axial.py, validate.py')
    q('proj_balance','centre of mass outside the support area','47.8 % of the samples, by up to 8.8 cm','','validate.py')
    C=[('joint spacing','Whole bone lengths are used as joint distances (femur 0.868, humerus 0.450).','Joint centres: hip-knee 0.767, knee-ankle 0.520, shoulder-elbow 0.355, elbow-wrist 0.3845 m (scan of the same animal).'),
       ('shoulder height','Shoulder joints at 0.95 m.','A fully straight fore leg reaches only 0.88 to 0.90 m; the museum mount has 0.72 to 0.76, the posed skeleton 0.842 m.'),
       ('hand height','Hand 0.216 m high.','Carpus 0.040 + metacarpals 0.075 to 0.080 m + fingers and pad = 0.155 to 0.175 m.'),
       ('hip to shoulder','Straight distance hip-shoulder 1.519 m.','Dempsey et al. 1.382, mount 1.417, posed skeleton 1.484 m.'),
       ('knee','Knee inside angle 133 deg at rest, 116 to 135 in the walk.','Columnar hind leg: 165 deg standing in the posed skeleton, 180 possible (Kentrosaurus); in the recommended walk 128 to 166 deg, 145 to 157 while it carries.'),
       ('stride and speed','Stride 0.46 m = 0.31 of the hip height, 0.25 m/s.','Real stegosaur trackways: stride 0.74 to 1.17 of the hip height, speeds 0.40 to 0.89 m/s; recommended 1.15 m, 0.575 m/s.'),
       ('width of the tracks','Feet (0.60 m) wider apart than hands (0.51 m).','Trackway 1CA: hands 0.71 m, feet 0.51 m; hands stand 1.38 times as far out as the feet.'),
       ('tail','Sideways +-48 deg over four joints; up +-8 deg at two links.','Kentrosaurus 5 to 15 deg per joint, 180 deg with less than 6 deg per joint; the museum mount alone bends it 85 to 90 deg; recommended sum 187 deg.'),
       ('neck','One joint, +-16.6 deg sideways, +-12 deg up and down.','Kentrosaurus 110 deg sideways (cautious limit); recommended 78 deg + skull 15 to 20 deg; down 70 deg + skull 25.'),
       ('missing joints','No joint for skull on neck, jaw or shoulder blade.','Recommended: skull -25 to +15 deg, jaw 20 deg, shoulder blade +-5 deg.'),
       ('masses','Head 19, neck 29, tail 185, fore limb 25, hind limb 77 kg.','Dempsey et al. 2025, same individual: head 6.5, neck 50.7, tail 249, fore limb 40.4, hind limb 117.6 kg.'),
       ('weight on the hind legs','80 % standing.','61 to 70 % from the published centre of mass of this individual (30 to 39 % of the way from hip to shoulder); 80 to 96 % come from older or coarser models.'),
       ('head height','Snout at 0.62 to 0.68 m.','Beak 1.09 m in the posed skeleton; 0.56 to 0.83 m in the mount, whose fore limbs are strongly bent.'),
       ('body motion','Up and down 5.7 mm, roll 0.66, yaw 0.45 deg.','Elephants: hips 4 to 5 % of the hip height (here 54 mm for one hip), yaw about 2 deg; recommended roll +-2.2, yaw +-2.5 deg.')]
    for t,a,b in C: cf('project model: '+t,a+' (main project)',b,'the second','the numbers of the skeleton and of the trackways are measured, the first are left over from bone lengths, earlier mass estimates or stability needs of the simulation')
    st('project model agrees','Lateral sequence with the same-side hand 0.23 of a stride after the foot (trackway 0.19 to 0.32), duty factor 0.76 (recommended 0.70 to 0.74), upright fore limb with the elbow pointing back, sideways sway of the body about 0.2 m in all (recommended 0.18 m).','comparison of the walk script with the evidence',S,'measured')
    src('project_model','Main project, stegosaurus_stenops training model: README.md, build.py, axial.py, limbs.py, walk.py, validate.py','','/home/user/mesozoic-labs/proportions/examples/stegosaurus_stenops/','full text','/home/user/mesozoic-labs/proportions/examples/stegosaurus_stenops/','project files')
