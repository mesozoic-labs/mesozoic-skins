import json,datetime
SK=json.load(open("/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/skeleton.json"))["recommendation"]; M=SK["main_numbers"]; W=SK["weight"]
d={
 "state":"FINAL VERSION of the skeleton part. CHANGED since the first version: skull length 677 instead of 640 mm (finding of head.json), total length, hip height, weight. Unchanged: the individual, femur 770, tibia 690, metatarsal III 327 mm",
 "use":"USNM 4734",
 "full_name":"USNM 4734 (Smithsonian, Washington), Marsh's 'Skeleton 7', Felch Quarry 1, Garden Park, Fremont County, Colorado; Morrison Formation, Upper Jurassic; dug by M. P. Felch 1883-84",
 "species":"Allosaurus fragilis Marsh 1877. Neotype by ICZN Opinion 2486 (Case 3506), Bulletin of Zoological Nomenclature 80: 65-68, December 2023, doi 10.21805/bzn.v80.a015 (checked on the ICZN's own case page). So this skeleton IS the reference specimen of the species.",
 "why":[
  "it is the name-bearing specimen of the species since 2023",
  "one single animal (shown bone by bone by Loewen and Chure 2010 and Carrano, Loewen and Evers 2018) with skull, the 23 vertebrae in front of the sacrum (9 neck and 14 back), the sacrum of 5, 33 loose tail vertebrae, ribs, belly ribs, both shoulder blades, arm and hand, complete pelvis, both hind legs",
  "Gilmore 1920 measured nearly every bone in one table system, drew most of them at a stated share of natural size and photographed pelvis and legs in place (plate 13), so the tables can be tested",
  "the Smithsonian has open (CC0) photographs of the bones and of the 1981 mount",
 ],
 "why_not_DINO_2560":"DINO 2560 (= UUVP 6000, Carnegie Quarry, Utah; femur 865 to 880 mm) has the better skull and the better feet, but its vertebrae and ribs have never been measured in print; use it as donor for shapes (head, hand, foot)",
 "leg_length_warning":{
  "femur_mm":770,"range_mm":[750,795],"status":"estimated",
  "why":"Gilmore 1920 prints 850 mm (table p. 69, checked on the page image). That number is WRONG for this animal: on his own photograph of the mounted leg (plate 13) the femur is 1.11 x the length of the right ilium (720 mm in his table, as restored) and 1.13 x tibia plus ankle bone, that is 768 to 800 mm depending on how far the bone stood from the camera. Persons and Currie 2016 (Table 2) measured 753 mm on the same bone. A forum post quotes 770 mm from Chure's dissertation of 2000; that work was not opened, so the quotation carries no weight here. With 770 the leg has the normal shares of the species (tibia 0.90, metatarsal III 0.42).",
  "tibia_mm":690,"tibia_status":"measured (Gilmore 1920 p. 71; Fig. 48 agrees at 1/5 natural size, its caption '1/4' is wrong)",
  "metatarsal_III_mm":327,"metatarsal_status":"measured (Gilmore 1920 p. 75; Persons and Currie 2016: 320)"},
 "skull_length_mm":{"premaxilla_to_quadrate":677,"range":[650,700],"joint_ball_to_snout":637,"status":"estimated (head.json: the real bones laid together again at the sizes of Gilmore's text)","printed":{"premaxilla_to_quadrate":640,"premaxilla_to_occipital_condyle":605},"note":"Gilmore's printed 640 and 605 mm are those of the assembly of about 1915 with plaster parts: too short"},
 "total_length_m":{"value":M["length_along_the_spine_m"],"measured_along":"the curve of the spine, snout to tail tip","horizontal_in_the_standing_pose":M["length_horizontal_m"],"range":[6.9,8.2],"status":"estimated","parts":{"skull_from_joint_ball":0.637,"neck":M["neck_m"],"back":M["back_m"],"hip_block":M["hip_block_m"],"tail":M["tail_m"]},"note":"neck, back and hips are measured bones; the tail is rebuilt and makes nearly the whole range (3.7 to 4.85 m). Others give 7.4 and 7.7 m, seen only at second hand"},
 "hip_height_m":{"value":M["hip_height_m"],"range":M["hip_height_range_m"],"status":"estimated","note":"joint distances of skeleton.json and standing angles of movement.json"},
 "weight_kg":{"value":W["value_kg"],"range":W["range_kg"],"status":"estimated","note":"volume of the body in skeleton.json; the girth of the thigh bone gives 1036 (771-1302)"},
 "age":"no bone section of this animal is published as far as found. Neural arches and sacrum see skeleton.json. Femur 770 mm is about 0.78 of the largest common femora (985 mm AMNH 290): nearly grown animal, not a giant",
 "missing_and_donors":{
  "skull":"left premaxilla, right maxilla, right prefrontal, left jugal, quadrate and quadratojugal, left pterygoid, front of palate, front half of the lower jaw: mirror from the other side; dentary from USNM 8335 in the old mount; shapes from DINO 2560 and Madsen 1976",
  "tail":"end of the tail missing: from Madsen 1976 and MOR 693 (A. jimmadseni), scaled",
  "feet_and_hands":"some claws and small toe bones: from USNM 8423 and Madsen 1976, scaled",
  "scale_factors":"multiply a length of another animal by 770/femur of that animal; MOR 693: femur 742 (Benson et al. 2014 data), DINO 2560/UUVP 6000: 865"},
 "written":datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
}
json.dump(d,open('/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/individual.json','w'),indent=1,ensure_ascii=False); print(len(json.dumps(d)))
