from pathlib import Path
p = Path("/tmp/claude-0/s/175075497205/scratchpad/maps/stegosaurus/MAP.md")
s = p.read_text()
def fix(old, new):
    global s
    assert s.count(old) == 1, (s.count(old), old[:80])
    s = s.replace(old, new)

fix("plates 1 to 8 are far larger than Table 4 of the same paper (section 1.9)", "plates 1 to 8 are 1.4 to 3.7 times as long as in Table 4 of the same paper (section 1.9)")
fix("Lowest belly 0.580 at x 0.39.", "Lowest belly 0.580 at x 0.39; the lowest part beside the feet is the lower end of the shin (contact capsule at z 0.187).")
fix("- Mass and body contact: ten invisible ellipsoids and capsules in geom group 3 (`axial_collision_*`), the massless leg capsules `*_guard`, explicit leg inertials, the sole ellipsoids. `trunk_armour_inertia` (30 kg) has mass and no contact.",
    "- Physical, in geom group 3 and so invisible: nine ellipsoids `axial_collision_*` (mass and contact), `trunk_armour_inertia` (30 kg, no contact), eight massless leg capsules `*_guard`, fourteen massless sole ellipsoids. The legs carry explicit inertials.")
fix("- **Textures and meshes** are inline: procedural PNG-free materials and `<mesh vertex= face=>`; there is no asset folder.",
    "- **Meshes, skins and textures are inline.** MuJoCo makes the textures at load time (`_materials`, `axial.py:101-149`: gradients with random marks). There is no asset folder and no picture file.")
fix("| `lf`", "| `lf`") if s.count("| `lf`") == 1 else None
fix("| f_roll, h_roll | +-0.55", "| `lf_roll`, `rf_roll`; `lh_roll`, `rh_roll` | +-0.55")
fix("| f_pitch, h_pitch | +-0.95", "| `*_pitch` | +-0.95")
fix("| f_flex (elbow) |", "| `lf_flex`, `rf_flex` (elbow) |")
fix("| h_flex (knee) |", "| `lh_flex`, `rh_flex` (knee) |")
fix("| f_ankle, h_ankle | +-1.20", "| `*_ankle` (wrist, ankle) | +-1.20")
fix("8. Trunk tables are absolute. After moving hip or shoulder, look at the picture: at 0.40 to 0.41 of the section the hips are well inside the trunk, the shoulders stand at 0.60 (0.72 if lowered to 0.86 m) and the top of the foreleg hide leaves the trunk outline.",
    "8. Trunk tables are absolute, so after moving a hip or shoulder look at the picture. The hips lie well inside the trunk's section (0.41, where 1 is the surface), the shoulders nearer to the surface (0.60; 0.72 if lowered to 0.86 m). The top of the foreleg hide already stands out of the trunk (up to 1.21) and more so when lowered (1.35).")
fix("10. `trunk_armour_inertia` stands at world z 2.08, above the back (2.01), although its comment says \"below the tall pelvic plate bases\". The 30 kg are therefore as high as the plates' lower thirds.",
    "10. `trunk_armour_inertia` is centered at world z 2.08: above the back (2.01) and 0.14 m above the root line of plate 13 (1.944). Its comment says \"centered below the tall pelvic plate bases\".")
fix("From about 1,790 kg the hip-roll motors saturate and from 1,900 kg the animal falls, with the present legs.",
    "With the present legs the motors saturate in 5.9% of the samples at 1,794 kg, and at 1,900 kg the animal falls (inferred: the hip roll, which has the highest demand now).")
fix("(c) the share of weight on the hindfeet: works from 0.585 to 0.855, fails from 0.858 (hip forward) or 0.90 (mass back).",
    "(c) the share of weight on the hindfeet: 0.585 to 0.854 passed in every trial, 0.878 passed once (mass moved back), 0.858 (hip moved forward) and 0.902 failed.")
fix("| **x0.90, hip kept** | 1.490 | straight, foot 42 mm out of reach |", "| **x0.90, hip kept** | 1.490 | straight; the foot is out of reach by 33 mm at rest, 42 mm in the steady walk, 79 mm in the first steps |")
fix("x0.95 with the shoulder kept 9 fail, x0.90 6 fail (out of reach by 10 and 50 mm at rest). x0.95 and x0.90 at the same angles: one check fails, the left elbow passes its stop by 2.6 and 3.7 deg at t 1.9 s. It passes with any one of: STRIDE in proportion, elbow 140 deg, settle 0.03.",
    "x0.95 with the shoulder kept fails 9 checks, x0.90 fails 6 (out of reach by 10 and 48 mm at rest). x0.95 and x0.90 at the same angles fail one: the left elbow runs 2.6 and 3.7 deg past its stop at t 1.9 s. Each of these alone cures it: STRIDE in proportion, elbow 140 deg (tried at x0.90), settle 0.03 (tried at x0.95).")
fix("150 deg passes the knee stop by 1.6 deg; 165 deg fails sequence and duty.", "150 deg fails (1.6 deg past the knee stop); 165 deg fails sequence and duty.")
fix("| with today's `walk.py` | knee stop +2.4 deg | not run |", "| with today's `walk.py` | 1 fails: 2.4 deg past the knee stop | not run |")
fix("| what makes it good | settle 0.03 | settle 0.05, stride 0.40; track x0.8 with sway 0.08 |", "| changed constants of the runs below | settle 0.03 | settle 0.05, stride 0.40, sway 0.08, track x0.8 |")
fix("Belly clearance has 17 cm of room |", "The belly is 0.58 m up; the clearance check (0.182 m, limit 0.01) is set by the shins |")
fix("| No tuning within 1,082-1,716 kg and hind load 0.585-0.855 (measured).", "| No tuning needed within 1,082-1,716 kg and a hind load of 0.585-0.854 (measured).")
p.write_text(s)
print(len(s), s.count("\n"))
