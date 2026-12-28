"""The claws of the evidence: three fingers and the middle toe with the kit's Claw, and the fold of skin on each."""
import sys, time
import numpy as np
from sculptkit import horns, mesh, studio
from sculptkit.claws import Claw
from sculptkit.field import Field
from sculptkit.frames import Frame

HORN, SKIN = (0.10, 0.085, 0.07), (0.42, 0.36, 0.30)
say = lambda *a: print(*a, flush=True)
#: outer curve, joint to tip, depth at the root and in the middle, width in the middle, knuckle, middle of the finger bone
FINGERS = {"I": (231, 149, 70, 36, 17, 48, 40), "II": (185, 117, 57, 29, 14, 58, 36), "III": (119, 82, 36, 19, 10, 35, 24)}

def finger(name, seed):
    curve, straight, root, mid, wide_mid, knuckle, slim = FINGERS[name]
    blunt = 0.03
    high = mid / (blunt + (1 - blunt) * 0.5**0.86)          # From the depth in the middle.
    wide = wide_mid / (1.25 * blunt + (1 - 1.25 * blunt) * 0.5**0.72)
    arc = 154                                                # 231 mm on a radius of 86 mm, 6 mm of horn over the bone's 80.
    joint, down = np.zeros(3), np.deg2rad(-38)
    way = np.array((np.cos(down), 0, np.sin(down)))
    # Slide the root ahead until the tip is as far from the joint as in the evidence.
    for ahead in np.linspace(0, 0.3 * curve, 200):
        claw = Claw(joint + ahead * way, joint + (ahead + 50) * way, (0, 0, 1), curve, arc, high, wide, blunt)
        if np.linalg.norm(claw.middle(1.0) - joint) >= straight:
            break
    say(f"{name}: high {high:.0f}, wide {wide:.0f}, radius {claw.radius:.0f}, root {ahead:.0f} mm ahead of the joint, "
        f"tip {np.linalg.norm(claw.middle(1.0) - joint):.0f} mm from it, in the middle {claw.size(0.5)[0]:.0f} x {claw.size(0.5)[1]:.0f}")
    f, s = Field(grain=1.0), knuckle / 48
    half = high / 2
    # The finger: its last bone, the joint, and the knob for the tendon below the root of the claw.
    f.tube([(-110 * s, 0, 2), (-55 * s, 0, 0), (0, 0, 0), claw.middle(0.0)], [half + 1, half - 5 * s, half + 3 * s, half - 2 * s], blend=12 * s,
           flat=np.array([slim / 2 + 2, slim / 2, knuckle / 2, wide / 2 + 3]), flat_axis=(0, 1, 0))
    knob = claw.middle(0.0) - 0.45 * high * claw.up - 0.10 * high * claw.along
    f.ellipsoid(knob, (0.42 * high, 0.40 * knuckle, 0.26 * high), blend=12 * s)
    h, cone = Frame((0, 0, 0)).on(f), claw.cone()
    edge = 0.10 * curve
    c = {"edge": edge, "tilt": 0.10 * high, "saddle": 0, "highest": -90, "uneven": 1.2 * s, "length": 20 * s, "height": 5 * s, "blend": 5 * s,
         "flare": [[-0.45 * high, 5 * s], [-0.25 * high, 6 * s], [-0.1 * high, 4 * s], [0, 1.0 * s]], "flare_blend": 10 * s,
         "wrinkles": [[16 * s, 2.6 * s, 1.2 * s], [28 * s, 3.2 * s, 1.4 * s]], "seed": seed}
    horns.collar(h, cone, c, (1,))
    horns.wrinkles(h, cone, c, (1,), inside=0.2 * wide, reach=0.5 * high)
    low, top = np.array((-75 * s, -0.75 * knuckle, -1.25 * high)), np.array((0.75 * high + edge, 0.75 * knuckle, 0.95 * high))
    start = time.time()
    v, g = mesh.carve(f, [(low, top, 3.0 if s > 0.8 else 2.0)], lambda p: np.full(len(p), 3.5), lambda p: np.full(len(p), 0.15), 1.2)
    hv, hf, _ = claw.mesh(48, 32)
    at, *_ = cone.find(hv)
    out = f(hv) > 0
    say(f"   skin {len(g):,} triangles in {time.time() - start:.0f} s; horn {len(hf):,}, comes out from {at[out].min():.0f} mm, all out beyond {at[~out].max():.0f} mm")
    return (v, g, SKIN), (hv, hf, HORN)

show = {}
for i, name in enumerate(FINGERS):
    skin, horn = finger(name, 4 + i)
    for part, (v, g, color) in (("skin", skin), ("horn", horn)):
        show[f"{name}_{part}"] = (v + (330 * i - (60 if i == 2 else 0), 0, 0), g, color)
views = [((310, 0, -30), 1750, -90, 4, 60), ((290, 0, -30), 1500, -48, 22, 60)]
studio.clay(sys.argv[1], show, views, size=(1500, 640), samples=24, columns=1)
