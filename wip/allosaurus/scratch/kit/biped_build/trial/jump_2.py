import pickle, sys
import numpy as np
from sculptkit import biped, walk
np.set_printoptions(linewidth=230, suppress=True, precision=1)
k = pickle.load(open(sys.argv[1] + "/foot.pkl", "rb"))
leg = biped.Leg(bones=("thigh", "shin", "foot"), joints=("thigh_swing", "thigh_spread", "thigh_turn", "shin_knee", "foot_ankle", "foot_tilt"), effort=(2, 2, 2, 1, 1.5, 1, 0.6),
                digits=(("toe_3", "tip_3"), ("toe_2", "tip_2"), ("toe_4", "tip_4")))
foot = biped.Foot(leg, k["at"], k["skin"], k["c"])
share = np.linspace(0.5, 1, 33)
ahead, high, root, joints = foot(share); l = foot.lean(share)
for t in "24":
    skin, at = k["skin"][f"tip_{t}"], k["at"]
    middle, start = at[f"left_tip_{t}"], at[f"left_toe_{t}"]
    sole = walk.Sole(skin, middle)
    p = np.deg2rad(np.arange(0, 80, 5.0)); rolled, up = sole(p)
    claw = skin[biped._turned((skin - middle)[:, [0, 2]].T, np.pi / 4)[1].argmin()] - middle
    print("toe", t, "stands in the end on", (1000 * claw).round(), "from the middle joint; joint while it rolls: ahead", (1000 * rolled).round(), "high", (1000 * up).round())
    first = np.degrees(joints[f"toe_{t}_bend"] + l); last = first + np.degrees(joints[f"tip_{t}_bend"])
    print("  first", first); print("  last ", last)
    # The distance from the root in one late moment, by the pitch of the last bone.
    s0 = at["left_toe_3"]
    for s in (0.80, 0.86, 0.92, 0.98):
        a, h, _, _ = foot(np.array([s])); x, z = biped._turned((start - s0)[[0, 2]], foot.lean(np.array([s])))
        r = np.array([s0[0] + a[0] + x[0], h[0] + z[0]])
        q = np.deg2rad(np.arange(0, 80, 5.0)); rolled, up = sole(q)
        gap = np.hypot(middle[0] + rolled - r[0], up - r[1]) - np.hypot(*(middle - start)[[0, 2]])
        print(f"  share {s}: too far by mm for each 5 degrees", 1000 * gap)
