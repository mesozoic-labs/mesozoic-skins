"""Check the file:line references of next/allosaurus_main_map.md: each cited range must contain the named text."""
import re
from pathlib import Path
R, WEB = Path("/home/user/mesozoic-labs/proportions"), Path("/home/user/website")
A, C, E, T, D = ("environments/allosaurus_fragilis/", "configs/allosaurus_fragilis/anatomical/", "environments/shared/", "environments/shared/tests/", "docs/")
CHECKS = {
 A + "scripts/build_anatomy.py": """19-20 Medial offsets|21-21 FEMUR = \\(0\\.30|22-22 TIBIA|23-23 METATARSUS = \\(0\\.115|24-24 HIP_Z = 1\\.8995|25-29 0\\.17|26-29 1482 kg|30-30 = 0\\.1
   |54-61 139, mirror|55-55 0\\.25 \\* sign|61-61 5\\.6|64-66 107\\.4|68-72 6390|68-72 964|72-72 mtp|90-90 SERVO_SATURATION|95-115 thigh_collision|95-115 mt_collision|119-127 _pad|124-125 \\.082 \\.072 \\.043
   |129-131 0\\.221, -0\\.141|131-131 0\\.204|133-133 -0\\.045|147-147 -0\\.045|152-152 -0\\.05, -0\\.10|154-163 \\.236 \\.18 \\.085|158-158 0445|171-171 timestep|172-172 statistic|182-182 azimuth|174-174 geom|239-240 floor
   |243-244 reconstruction choices|245-245 621|246-247 thorax_collision|248-248 pelvic_collision|250-250 104|251-251 61|252-252 head_collision|253-253 head_tip|254-254 233|265-265 88|254-264 9600|265-275 2500|276-278 tail_tip
   |278-278 tail_tip|286-287 inverse dynamics|288-288 left_hold|291-291 limits|292-292 left_target|298-298 HIP_Z""",
 A + "scripts/surface.py": """29-59 def |80-80 hide|83-101 rgba|121-121 2\\.65|121-121 1\\.8|196-196 2\\.65|198-198 1\\.26|200-200 .|179-179 1\\.92|182-182 2\\.02|183-183 0?\\.133|238-295 -4\\.40?|239-239 -?\\d|294-294 2\\.874|295-295 .
   |297-297 -0\\.52|305-306 -2\\.05|329-331 eye|332-332 naris|333-333 ear|334-352 gape|380-420 tb|423-446 hallux|442-442 .|447-447 0\\.082|448-448 0\\.221|479-548 brachium|545-548 claw""",
 A + "base_env.py": """35-39 0\\.\\d|65-65 COURSE_LENGTH_M|66-66 0\\.35|111-113 10\\.2|126-126 1\\.25, 2\\.35|127-127 0?\\.65|128-128 0\\.005|138-138 5800|140-142 0\\.10?|147-147 1\\.4|261-261 .|263-263 0?\\.04|301-302 0\\.30?|314-314 0?\\.25""",
 A + "anatomical/env.py": "1-21 REWARD_PROBE",
 A + "scripts/reference_walk.py": """18-24 PERIOD|18-24 START|88-89 2\\.5|93-93 0?\\.2|108-108 1\\.5|111-111 0?\\.9|128-128 1[25]|155-157 0?\\.012|168-172 \\d|192-199 \\d|208-208 0?\\.045|210-210 0?\\.65|226-226 .""",
 A + "scripts/walk_stop_walk.py": "7-7 0?\\.345|38-38 0?\\.345|21-21 6\\.15|39-39 57241",
 A + "scripts/review_walk.py": "51-51 0?\\.345",
 A + "scripts/review_stand.py": "29-37 .|45-45 .|75-75 .",
 A + "scripts/audit_hold.py": "51-51 0\\.49|52-52 0\\.08|71-71 0\\.475",
 C + "hold.toml": """9-9 reset_noise_scale = 0\\.005|10-20 2995\\.3|10-20 2896\\.3|14-14 5800|22-27 0\\.15|35-35 log_std_init|45-51 min_avg_reward|45-51 0\\.60|62-62 0\\.98|62-74 .|75-76 r3|77-77 max_window_displacement_m|78-78 max_settle_stance_width_change_m
   |79-79 1\\.5|82-84 10|87-87 1347\\.9|90-95 2995\\.3|90-95 240|96-96 statue_constants_physics_revision = 3""",
 C + "locomote.toml": """31-31 3000|38-38 cruise_speed = 0\\.35|39-40 speed_scale = 0\\.5|41-41 0\\.6|43-43 0\\.175, 0\\.35|45-45 0\\.26|50-50 0\\.3|54-65 0\\.345|54-65 1\\.86|54-65 0\\.004|66-66 1\\.31|108-108 82|108-116 0\\.12|114-114 0\\.08|115-115 0\\.97|116-116 0\\.07
   |123-123 1\\.61|123-123 1\\.72|126-131 0\\.007|126-131 1\\.84|132-132 0\\.05|134-143 6784\\.91""",
 C + "recover.toml": "8-8 0\\.75",
 C + "follow_direction.toml": "9-9 2500|9-20 30",
 A + "tests/test_anatomy.py": "20-28 0\\.88|20-28 0\\.375|22-22 UUVP|28-28 0\\.05|40-40 0\\.08|43-43 supports|56-56 0\\.08|58-58 0\\.01|62-62 0\\.001|65-75 rebuil",
 A + "tests/test_reference_walk.py": "29-29 1\\.8|31-31 0\\.20|33-33 0\\.03|36-36 .|38-38 0\\.25|39-39 0\\.12|40-40 == 0|45-45 0\\.035|46-46 9|47-47 0\\.03|48-48 0\\.025|50-50 0\\.02|51-51 0\\.48|68-69 0\\.10|68-69 0\\.60|74-77 0\\.025",
 A + "tests/test_hold_audit.py": "43-43 2973\\.3|44-44 2900|44-44 2600|54-54 0\\.30?",
 A + "tests/test_hold_review.py": "57-58 2300|62-63 0\\.8|62-63 1\\.99|71-72 1800|79-111 1200|114-129 .",
 A + "tests/test_locomotion_walk.py": "3-24 r3|51-51 0\\.345|149-160 1\\.31|149-160 131|163-184 0\\.95|163-184 0\\.78|163-184 0\\.16|187-200 0\\.01",
 A + "tests/test_walk_review.py": "52-52 2\\.31|56-56 2\\.6|57-57 3\\.3|58-58 3\\.4|61-62 131|71-71 7\\.65",
 A + "tests/test_stand_review.py": "41-41 51000|41-41 61008|46-54 0\\.11|46-54 29",
 A + "tests/test_command_incentives.py": "21-21 131|24-31 0\\.04375|24-31 0\\.35|45-46 .|66-66 0?\\.345|78-78 0?\\.345|84-86 0\\.02|84-86 0\\.97|84-86 0\\.20",
 A + "tests/test_reward_accounting.py": "43-43 0?\\.35|101-101 .|126-126 15000|127-127 0\\.175",
 A + "tests/test_environment.py": "79-79 12 \\+ 12|199-199 7\\.65|211-211 8\\.0",
 T + "test_plant_saturation_pins.py": "68-82 0\\.8750?|68-82 0\\.0227|68-82 0\\.528",
 T + "test_species_catalog.py": "117-117 1482\\.2|210-210 4, 3, 2|369-371 1800",
 T + "test_mjcf_assets.py": "29-29 1482\\.2",
 T + "test_gait_morphology.py": "57-57 14540\\.38",
 T + "test_tracking_window.py": "56-56 1\\.31, 131",
 T + "test_behavior_env.py": "57-57 0\\.35|115-117 5\\.5",
 T + "test_command_tracking_gait.py": "1224-1224 8\\.0",
 T + "test_plant_contract_digest_snapshot.py": "85-92 _POSE_REASONS|376-400 .|485-504 1e-3|485-504 .",
 T + "test_walk_command_mechanism.py": "475-531 .|883-887 .|1461-1474 .",
 T + "test_zero_action_baseline.py": "352-357 0\\.3",
 T + "test_eval_diagnostics.py": "1783-1785 36",
 T + "test_base_env.py": "1326-1326 80",
 T + "test_curriculum_early_stopping.py": "492-507 llosaur|1036-1036 llosaur",
 T + "stance_v1_helpers.py": "10-10 1200",
 T + "test_heading_free_observation.py": "86-86 llosaur|103-103 .",
 T + "test_walk_stand_block.py": "108-110 .",
 T + "test_biped_hold_gates.py": "31-31 llosaur",
 T + "none_stage_rollout_golden.py": "113-119 --allosaurus|206-206 llosaur|213-216 ALLOSAURUS|219-219 ALLOSAURUS|222-222 ALLOSAURUS|245-245 ALLOSAURUS|263-263 recover|368-368 llosaur|714-714 --allosaurus|737-738 ALLOSAURUS",
 T + "test_none_stage_rollout_golden.py": "67-68 ALLOSAURUS|95-152 ALLOSAURUS_SOURCE|442-458 llosaur",
 T + "pilot_rollout_golden.py": "347-349 llosaur|156-163 SUPERSEDED_PILOTS|536-536 --allosaurus",
 T + "test_phase_d_command_plumbing.py": "468-472 RECAPTURED|456-467 VELOCIRAPTOR_MONGOLIENSIS_R7",
 T + "test_media_tools.py": "16-27 velociraptor|20-20 velociraptor",
 T + "test_stage_manifest.py": "1111-1117 audit_hold|1111-1117 render_review",
 T + "test_assemble_recovery_profile.py": "33-33 EDITED_SINCE_MEASUREMENT",
 E + "perturbation.py": "255-256 support_radius|255-256 outside the support hull",
 E + "curriculum/command_tracking_gate.py": "575-575 1\\.61|586-586 0\\.007",
 E + "gait/locomotion_metrics.py": "165-165 0\\.09",
 "configs/plant_versions.toml": "208-208 llosaur|234-234 llosaur|252-252 llosaur|264-264 llosaur|292-292 llosaur|301-301 llosaur|323-323 llosaur|1350-1350 28\\.|1390-1394 allosaurus_fragilis|1390-1394 physics_revision = 3|1443-1443 32\\.|652-652 31\\.",
 "configs/species_manifest.toml": "412-412 allosaurus|419-419 eight-metre|430-430 7\\.65|444-444 7\\.65",
 "configs/velociraptor_mongoliensis/anatomical/recover.toml": "1-12 1\\.2",
 D + "SPECIES_CATALOG.md": "216-247 llosaur",
 "README.md": "130-130 llosaur",
 "CHANGELOG.md": "8-8 Unreleased|12-55 proportions",
 "CONTRIBUTING.md": "277-277 COURSE_LENGTH_M|496-536 .|143-165 ebsite",
 "notebooks/sb3_training.ipynb": "174-174 llosaur",
 "pyproject.toml": "92-92 png|98-98 json\\.gz",
 D + "README.md": "147-147 LLOSAURUS|164-164 LLOSAURUS|185-185 .|189-243 dated",
 D + "PLANT_CONTRACT.md": "55-116 revision",
 D + "BEHAVIOR_RECIPES_PLAN.md": "1054-1054 llosaur|1067-1067 llosaur|1083-1083 1\\.31|1088-1088 llosaur|1543-1554 D-D90|1642-1642 D-D86|1646-1646 D-D90",
 D + "NEXT_STEPS.md": "1012-1020 llosaur|341-341 llosaur|645-645 llosaur|1959-1959 llosaur|1012-1012 r3",
 D + "KNOWN_ISSUES.md": """80-86 2\\.70|1241-1258 llosaur|1880-1891 llosaur|1945-1970 push|2230-2235 llosaur|2749-2752 llosaur|2811-2831 llosaur|2835-2879 base_env\\.py|2917-2958 llosaur|3746-3747 llosaur|3956-3967 hold\\.toml""",
 D + "ROADMAP.md": "100-100 heading_settle",
 D + "reviews/THEROPOD_HOLD_LOCOMOTE.md": "16-16 1\\.31|50-51 physics r3|19-19 T\\. ?rex|23-23 .",
 D + "reviews/ALLOSAURUS_ANATOMICAL_REFERENCE.md": "5-5 anatomical_review|33-33 footfalls",
 D + "investigations/ALLOSAURUS_HOLD_SERVOS_2026_12.md": "283-304 basin",
 D + "reviews/VELOCIRAPTOR_ADULT_PROPORTIONS_2026_12.md": "64-64 15\\.0 kg|88-88 0\\.100 m|115-115 centered|127-138 Center of mass",
 A + "README.md": """26-29 6000|26-29 2 ?%|30-31 .|38-40 .|64-66 0\\.344|64-66 0\\.049|84-86 .|122-125 .|136-136 0\\.175|140-142 7\\.65|150-156 0\\.345|150-156 2\\.31|180-180 .|197-199 .|203-203 .""",
 "tools/render_turntables.py": "306-306 wide",
 E + "../velociraptor_mongoliensis/scripts/solve_preloads.py": "1-171 def ",
}
WEBC = {
 "docs/models/allosaurus_fragilis/anatomical.mdx": "16-16 .|18-18 thigh, shin and central metatarsal|22-22 mp4|24-24 17\\.5 cm|24-24 4\\.9 cm|26-26 1\\.2 body weights|28-28 9 cm|32-32 hold stage|34-34 0\\.175|34-34 1\\.31|34-34 2026-12-14|38-38 .|44-51 .",
 "docs/fossil-record/allosaurus_fragilis.md": "10-10 880, 730|10-10 888, 743|16-17 6000",
 "docs/training/hyperparameters.md": "139-139 llosaur|283-284 llosaur|381-382 llosaur",
 "docs/training/recipes.md": "80-80 llosaur",
 "docs/training/mirror-symmetry.md": "51-51 llosaur",
 "docs/api/overview.md": "31-31 llosaur|226-226 heading|229-229 llosaur",
 "docs/intro.md": "21-21 llosaur|42-42 llosaur",
 "src/components/AnimalPage/interpretation.ts": "48-66 allosaurus",
 "src/data/animals.ts": "15-18 allosaurus",
 "src/data/modelDimensions.generated.json": "2-6 7\\.274",
 "static/img/animals/SOURCES.md": "5-5 llosaur",
 "README.md": "25-37 .|41-55 .",
 "scripts/pull-labs-data.mjs": "26-26 footfalls",
 "tests/specimen_models.test.mjs": "55-55 7\\.27",
 "tests/animal_interpretation.test.mjs": "22-22 llosaur|60-76 llosaur",
 "tests/data_scripts.test.mjs": "63-63 footfalls",
 "tests/built/linked_from_labs.test.mjs": "8-8 allosaurus",
}
n = bad = 0
for root, table in ((R, CHECKS), (WEB, WEBC)):
    for f, spec in table.items():
        lines = (root / f).read_text().split("\n")
        for item in spec.replace("\n", "").split("|"):
            item = item.strip()
            span, want = item.split(" ", 1)
            a, b = map(int, span.split("-"))
            text = " ".join(lines[a - 1:b])
            n += 1
            if b > len(lines) or not re.search(want, text):
                bad += 1
                where = [i + 1 for i, l in enumerate(lines) if re.search(want, l)][:8]
                print(f"{f} L{span}: no '{want}' (found at {where}) | {text[:150]}")
print(f"{n} references checked, {bad} without the text")
