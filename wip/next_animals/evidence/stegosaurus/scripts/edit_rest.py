"""One-time edits of p2, p5, p6, p8, p9 and p10 after the last changes (own code)."""
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/mvj/'
def ed(f,prs):
    s=open(R+f).read()
    for a,b in prs:
        assert s.count(a)==1,(f,s.count(a),a[:120]); s=s.replace(a,b)
    open(R+f,'w').write(s)
ed('p10_recommendation.py',[("skin='plate 13 reaches from x -0.516 to -0.105 over three rig joints but turns only with Cd2 and Cd3: the skin behind its foot has to slide up to 3 cm sideways under it')","skin='a long plate foot reaches over several joints but turns only with its own vertebra. At the full sideways limit the skin slides under the ends of the foot: about 1 cm under the rear end of plate 13 (x -0.516), 3 cm under the rear and 4.5 cm under the front end of plate 14 (0.57 m long). Blend the skin weights over that length and keep the foot 9 to 11 cm deep in the skin')")])
ed('p8_behaviour.py',[
 ("'the rear joints are already bent up 4 to 8 deg each in the standing pose; the plates would touch only after 7 deg more'","'1.67 m is the limit: at 5 and 3 deg plates 7 and 9 touch (1 mm between the bones); the rear joints are already bent up 4 to 8 deg each in the standing pose'"),
 ("6 deg (78) + skull 15: x 2.20, y 0.90;","6 deg (78) + skull 15: x 2.21, y 0.90;"),
 ("'eye 0.72 to 0.84 m beside the midline: view straight back past the hips (Kentrosaurus: 0.4 m)'","'eye 0.71 to 0.83 m beside the midline: view straight back past the hips (Kentrosaurus: 0.4 m)'"),
 ("= 187 deg): x -0.65, y 1.59; upper limit (3, 5, 6, 4 = 219 deg): x -0.23, y 1.30; 6 deg at every joint (270 deg): x 0.19, y 0.96","= 187 deg): x -0.67, y 1.58; upper limit (3, 5, 6, 4 = 219 deg): x -0.25, y 1.29; 6 deg at every joint (270 deg): x 0.17, y 0.96"),
 ("standing 1.53 (tip); 1 deg up at every joint: tip 2.42, spikes 2.38 to 2.57; 2 deg (limit): tip 3.11, spikes 2.93 to 3.13; Cd2-19 1.5 deg only: tip 2.46","standing 1.53 (tip), 1.73 to 1.76 (spike tips); 1 deg up at every joint: tip 2.41, spikes 2.44 to 2.56; 2 deg (limit): tip 3.10, spikes 2.95 to 3.14; Cd2-19 1.5 deg only: tip 2.46"),
 ("left limit to right limit (path 6.35 m)','0.6 s: 18.4; 1.0 s: 11.0; 1.5 s: 7.4'","left limit to right limit (path 6.1 to 6.35 m)','0.6 s: 18; 1.0 s: 11; 1.5 s: 7'"),
 ("lowest point 0.68 m","lowest point 0.67 m"),
])
ed('p9_meta.py',[
 ("('computed_plates_at_found_places.png','recommended plates moved to the vertebrae where the two finds had them','conflict on the plate places')","('sections_trunk_and_tail_gilmore1914_fig62_63.png','cross-sections of trunk and front of the tail with the plates, drawings modified from Lull','how far from the midline the bases may stand; the width of the flesh is not evidence')"),
 ("the plates do not touch each other in this range (scan computation)","the plates do not touch each other in this range once their bases stand 0.5 to 1 cm farther from the midline (scan computation)"),
])
s=open(R+'p9_meta.py').read(); i=s.index("    cf('place of the plates',"); j=s.index("    cf('knee range of Kentrosaurus'")
s=s[:i]+"""    cf('place of the plates','museum mount: plate 8 over D2, 9 D4 to D5, 10 D7 to D8, 11 D11, 12 D14 to S1, 13 Cd4, 14 Cd9, 16 Cd19, 17 Cd24, 18 Cd29 to Cd30','quarry map of the same individual and the holotype USNM 4934, both found lying in order: plate 8 over C10, 9 C13, 10 D4, 11 D7, 12 D11 (to the sacrum on the map), 13 Cd2, 14 Cd8, 16 Cd21, 17 Cd26, 18 Cd31','skeleton.json of the bone researcher, which follows the finds within 0 to 2 vertebrae: 8 C11, 9 D1, 10 D5, 11 D9, 12 D13, 13 Cd3, 14 Cd10, 15 Cd16, 16 Cd22, 17 Cd27, 18 Cd31','the two finds agree within one or two vertebrae and the plates of both match in size number by number (17 % scatter against 32 to 39 % when shifted by one). Exactly over the found vertebrae plates 5 to 8 would run into each other in the bent-up neck base, so the places are evened out')
    cf('how far from the midline the plate bases stand','skeleton.json: base middle 7 to 14 mm from the midline, after Gilmore 1914 p. 98 (bases on the neck and the front of the back reached or crossed the midline)','the motion: 5-6, 13-14 and 17-18 then meet at 3 to 5 deg per joint; Gilmore Fig. 63 draws the bases of the tail apart, beside the forked spine top','5 mm farther out on the neck (plates 1 to 8), 10 mm on the tail (13 to 19)','smallest move that frees all recommended limits; the evidence does not settle single millimetres')
"""+s[j:]
open(R+'p9_meta.py','w').write(s)
ed('p6_gait.py',[
 ("'shoulder 0.76 m high: 0.39 / 0.465; 0.78: 0.37 / 0.43; 0.80: 0.35 / 0.395; 0.82: 0.32 / 0.355; 0.84: 0.29 / 0.305; 0.86: 0.25 / 0.25 (upper arm up to 10 deg ahead of vertical); with the upper arm never ahead of vertical 0.80: 0.295 / 0.395; 0.84: 0.24 / 0.305'","'shoulder 0.775 m high: 0.39 / 0.465; 0.795: 0.37 / 0.43; 0.815: 0.35 / 0.395; 0.835: 0.32 / 0.355; 0.855: 0.29 / 0.305; 0.875: 0.25 / 0.25 (upper arm up to 10 deg ahead of vertical); with the upper arm never ahead of vertical 0.815: 0.295 / 0.395; 0.855: 0.24 / 0.305'"),
 ("wrist 0.115 m above the finger joint, joint 0.045 m above ground","wrist 0.115 m above the finger joint, joint 0.060 m above ground"),
 ("'stride 1.05 m, duty 0.70: 0.795 or more; 1.10 m, 0.70: 0.795; 1.15 m, 0.70: 0.775; 1.20 m, 0.70: 0.755; 1.20 m, 0.66: 0.785; 1.25 m, 0.68: 0.755'","'stride 1.05 m, duty 0.70: 0.81 or more; 1.10 m, 0.70: 0.81; 1.15 m, 0.70: 0.79; 1.20 m, 0.70: 0.77; 1.20 m, 0.66: 0.80; 1.25 m, 0.68: 0.77'"),
 ("from a joint only 0.78 m high","from a joint only 0.79 m high"),("the shoulders ride about 6 cm lower than in standing","the shoulders ride about 5 cm lower than in standing"),
])
