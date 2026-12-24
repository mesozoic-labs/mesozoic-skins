# executed inside build_pack.py: the figure list
import shutil
FG=P+'figures/'; W=P+'work_check/'
NEW=[('t138img/i-005.png','holotype_keuppia_levante_uncropped_with_mm_ruler.png','K. levante holotype, the uncropped photograph from Treatise 138 with a millimetre ruler beside the fossil','the scale of everything; use this one to judge size'),
 ('t138img/i-007.png','holotype_keuppia_levante_shell_closeup_with_mm_ruler.png','close-up of the two shell blades and crusts with the millimetre ruler in the picture','size and shape of blades and crusts'),
 ('t83img/i-009.png','keuppia_hyperbolaris_CRE045_with_mm_ruler.png','K. hyperbolaris holotype, uncropped photograph with a millimetre ruler','shows that this animal is small: mantle 68.9 x 37.2 mm'),
 ('t138img/i-004.png','palaeoctopus_newboldi_C32324_with_cm_ruler.png','Palaeoctopus newboldi holotype, uncropped photograph with a centimetre ruler','size of the nearest relative with fins'),
 ('t138img/p46-001.png','styletoctopus_MSNM_i26323_with_mm_ruler.png','Styletoctopus annae holotype with a millimetre ruler','small finless octopod from the same sea'),
 ('shell_on_T.png','overlay_holotype_shell_blades_corrected_scale.png','the shell outlines at the corrected scale on the overview photograph of the holotype','check of the corrected shell size and place'),
 ('ground_poses.png','poses_recommended_3_rest_and_crawl_corrected.png','rest_awake, crawl and rest_asleep with one connected body line, eyes, arms and ground','the three ground poses; replaces poses_recommended_3_rest_and_crawl.png'),
 ('launch/sheet.png','swim_launch_wild_octopus_vulgaris_9.4_to_12.5s_bluecrab2025.png','wild octopus from the resting rosette to trailing arms, a picture every 0.2 s','if a launch from the ground is wanted')]
E['figures']=[]
for a,b,s,u in NEW:
    if not os.path.exists(FG+b) or os.path.getmtime(W+a)>os.path.getmtime(FG+b): shutil.copyfile(W+a,FG+b)
    E['figures'].append(dict(path=FG+b,shows=s,use=u,part='added by the checker',check=C))
for b,s,u in (('recommended_three_views_over_the_fossil.png','the recommended body, arms, eyes, web, fins and shell drawn from evidence.json alone over the photograph of the holotype, with side and front view','the first picture to look at for the proportions'),
 ('main_model_against_the_evidence.png','body and one arm of the main project\'s model (blue) over the recommended body (red) and the outline on the slab (grey), from above and from the side','what to change in the training model'),
 ('recommended_sucker_layout_checked.png','sucker side of one arm drawn from recommendation.suckers.positions, whole arm and three enlarged pieces','size, spacing and zigzag of the suckers')):
    E['figures'].append(dict(path=FG+b,shows=s,use=u,part='added by the checker',check=C))
OLD={'holotype_keuppia_levante_photo.png':'K. levante holotype MSNM i26320a, whole animal from the back, arms up (crop). The printed bar is 4 to 5.5 % too long: use the uncropped picture with the ruler for sizes',
 'holotype_keuppia_levante_shell_and_crusts.png':'close-up of the two shell blades with growth lines and the radiating crusts (crop). The printed bar is right'}
SUP={'poses_recommended_3_rest_and_crawl.png':'poses_recommended_3_rest_and_crawl_corrected.png','surface/recommended_sucker_layout.png':'recommended_sucker_layout_checked.png','recommended_body_top_and_side.png':'recommended_three_views_over_the_fossil.png'}
done=set()
for name,d in PARTS:
    for f in d['figures']:
        f=copy.deepcopy(f); short=f['path'].replace(FG,'')
        if f['path'] in done: continue
        done.add(f['path']); f['part']=PART[name]; f['check']=C if os.path.exists(f['path']) else N; f['shows']=OLD.get(short,f['shows'])
        if short=='holotype_keuppia_levante_rear_end_fin_search.png': f['shows']+='. The orange blades are drawn 15 % too large (old scale)'; f['check']=K
        if short in SUP: f['superseded_by']=FG+SUP[short]; f['check']=K; f['use']='DO NOT USE: replaced by '+SUP[short]; f['shows']='OUT OF DATE, first version: '+f['shows']
        E['figures'].append(f)
