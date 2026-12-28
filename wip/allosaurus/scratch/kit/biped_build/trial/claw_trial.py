"""The kit's claws at the size of the next animal: a thumb claw, a claw of the middle toe and a tooth, with skin."""
import sys, time
import numpy as np
from sculptkit import horns, mesh, studio
from sculptkit.claws import Claw
from sculptkit.field import Field
from sculptkit.frames import Frame

HORN, SKIN, TOOTH = (0.10, 0.085, 0.07), (0.42, 0.36, 0.30), (0.72, 0.66, 0.52)
say = lambda *a: print(*a, flush=True)

def skin_at(claw, edge, tilt, wide, flesh, seed, boxes, name, deep=1.6):
    """A finger or toe with the skin that climbs up its claw."""
    f = Field(grain=1.0)
    flesh(f)
    h, cone = Frame((0, 0, 0)).on(f), claw.cone()
    c = {"edge": edge, "tilt": tilt, "saddle": 0, "highest": -90, "uneven": 0.03 * wide, "length": 0.55 * wide,
         "height": 0.055 * wide, "blend": 0.1 * wide, "flare": [[-deep * wide, 0.04 * wide], [-0.5 * deep * wide, 0.10 * wide],
         [-0.2 * deep * wide, 0.08 * wide], [0.0, 0.01 * wide]], "flare_blend": 0.35 * wide,
         "wrinkles": [[0.45 * wide, 0.07 * wide, 0.03 * wide], [0.85 * wide, 0.09 * wide, 0.035 * wide]], "seed": seed}
    horns.collar(h, cone, c, (1,))
    horns.wrinkles(h, cone, c, (1,), inside=0.2 * wide, reach=0.6 * wide)
    start = time.time()
    v, g = mesh.carve(f, boxes, lambda p: np.full(len(p), 3.0), lambda p: np.full(len(p), 0.15), 1.2)
    say(f"{name}: skin {len(g):,} triangles in {time.time() - start:.0f} s")
    # What of the horn comes out of the skin, and where.
    hv, hf, _ = claw.mesh(48, 36)
    at, *_ = cone.find(hv)
    out = f(hv) > 0
    say(f"   the horn comes out of the skin from {at[out].min():.0f} to {at[out].max():.0f} mm of {claw.radius * claw.arc:.0f}")
    lines = np.linspace(0, 2 * np.pi, 24, endpoint=False)
    away = np.abs(np.linalg.norm(cone(0.3 * cone.at[-1], lines) - cone.there("center", 0.3 * cone.at[-1]), axis=1))
    say(f"   half its size at 0.3 of the length {away.min():.1f} to {away.max():.1f} mm")
    return (v, g, SKIN), (hv, hf, HORN)

def thumb():
    # Finger I: 136 mm of bone and then the claw core, 118 mm from the joint to its tip.
    knuckle, joint = np.array([0.0, 0, 0]), np.array([136.0, 0, 0])
    claw = Claw(joint + (14, 0, 0), joint + (100, 0, -70), (0, 0, 1), length=231, arc=150, height=50, width=26, blunt=0.03)
    def flesh(f):
        f.tube([knuckle - (60, 0, 0), knuckle, knuckle + (70, 0, 1), joint, joint + (18, 0, -2)], [34, 36, 29, 33, 25], blend=14,
               flat=np.array([28, 28, 23, 24, 17]), flat_axis=(0, 1, 0))
    return skin_at(claw, 26, 3, 34, flesh, 4, [((-40, -52, -60), (230, 52, 70), 3.0)], "thumb", deep=0.8)

def toe():
    # The end of toe III: a broad blunt claw that lies nearly on the ground.
    joint = np.array([0.0, 0, 34])
    claw = Claw(joint + (10, 0, 0), joint + (70, 0, -22), (0, 0, 1), length=98, arc=62, height=38, width=42, blunt=0.10, keel=0.12)
    def flesh(f):
        f.tube([(-110, 0, 40), (-55, 0, 38), (0, 0, 34), (14, 0, 30)], [38, 33, 28, 21], blend=14, flat=np.array([42, 40, 33, 25]), flat_axis=(0, 1, 0))
        for x, long, half in ((-86, 40, 44), (-18, 36, 38)):
            f.ellipsoid((x, 0, 22), (long, half, 24), blend=10)
        f.floor = 0
    return skin_at(claw, 18, 5, 40, flesh, 9, [((-90, -60, -8), (90, 60, 90), 3.0)], "toe", deep=1.0)

if __name__ == "__main__":
    out = sys.argv[1]
    a, b = thumb(), toe()
    show = {}
    for name, (skin, horn), shift in (("thumb", a, (0, 0, 0)), ("toe", b, (0, 1400, -60))):
        for part, (v, g, color) in (("skin", skin), ("horn", horn)):
            show[f"{name}_{part}"] = (v + shift, g, color)
    # A tooth of the upper jaw: 57 mm out of the bone, 24 mm long at its base, half as wide.
    for i, (keel, groove) in enumerate(((0.30, 0.10), (0.55, 0.0))):
        t = Claw((0, 0, 0), (-8, 0, -57), (1, 0, -0.1), length=62, arc=32, height=25, width=12.5, blunt=0.05, keel=keel, groove=groove)
        v, g, _ = t.mesh(24, 28)
        show[f"tooth_{i}"] = (v + (0 + 45 * i, 800, 40), g, TOOTH)
    views = [((150, 0, -10), 700, -90, 6, 60), ((170, 0, -30), 560, -35, 25, 60),
             ((-5, 1400, -20), 330, 90, 6, 60), ((10, 1400, -20), 430, -30, 35, 60),
             ((20, 800, 10), 260, -90, 0, 60), ((20, 800, 10), 260, -90, -50, 60)]
    studio.clay(out, show, views, size=(800, 560), samples=24, columns=2)
