"""How high may the claws of the side toes point before a toe jumps? The claws of the rough animal, turned up about their
roots by so many degrees. Prints the largest step and change of a step of the side toes per frame, in degrees."""
import pickle, sys
import numpy as np
from sculptkit import biped, walk
np.set_printoptions(linewidth=230, suppress=True, precision=1)
k = pickle.load(open("claws_up/foot.pkl", "rb"))
at, base, c = k["at"], k["skin"], k["c"]
leg = biped.Leg(bones=("thigh", "shin", "foot"), joints=("thigh_swing", "thigh_spread", "thigh_turn", "shin_knee", "foot_ankle", "foot_tilt"), effort=(2, 2, 2, 1, 1.5, 1, 0.6),
                digits=(("toe_3", "tip_3"), ("toe_2", "tip_2"), ("toe_4", "tip_4")))
d = np.load("whole/form_claws_up.npz"); v, f = d["claws_v"] / 1000, d["claws_f"]
from sculptkit.surface import pieces
count, piece = pieces(f, len(v))
claws = {}
for i in range(count):
    p = v[piece == i]
    if p[:, 1].mean() > 0 and p[:, 2].max() < 0.2 and p[:, 0].mean() > 0.1:
        t = min("324", key=lambda t: np.linalg.norm(p.mean(0) - at[f"left_tip_{t}"]))
        claws[t] = p
flesh = {}
for t in "324":
    s = base[f"tip_{t}"]; from scipy.spatial import cKDTree
    flesh[t] = s[cKDTree(claws[t]).query(s)[0] > 1e-4]
def table(turn):
    skin = dict(base)
    tips = []
    for t in "324":
        p = claws[t]; root = p[p[:, 0] < p[:, 0].min() + 0.03].mean(0); way = p.mean(0) - root; way = way * (1, 1, 0) / np.hypot(*way[:2])
        q = p - root; a = np.deg2rad(turn); along, up = q @ way, q[:, 2]
        new = q - along[:, None] * way + (along * np.cos(a) - up * np.sin(a))[:, None] * way
        new[:, 2] = up * np.cos(a) + along * np.sin(a)
        new = new + root; far = new @ way
        tips.append(1000 * new[far > far.max() - 0.004][:, 2].mean()); skin[f"tip_{t}"] = np.vstack([flesh[t], new])
    return skin, tips
if __name__ == "__main__":
    print("turn  tips high (III, II, IV)   step  change  lowest(mm)  slides in a frame (mm)", flush=True)
    for turn in range(-60, 21, 5):
        skin, tips = table(turn)
        low = min(skin[f"tip_{t}"][:, 2].min() for t in "324")
        if low < -0.004: continue
        try: foot = biped.Foot(leg, at, skin, c)
        except Exception as e: print(turn, e); continue
        out = []
        for shift in np.linspace(0, 1, 9):
            share = np.arange(shift / 31.2, 1 + 1e-9, 1 / 31.2); ahead, high, root, joints = foot(share); l = foot.lean(share)
            for t in "24":
                a, b = np.degrees(joints[f"toe_{t}_bend"]), np.degrees(joints[f"tip_{t}_bend"])
                x, z = biped._turned((at[f"left_toe_{t}"] - at["left_toe_3"])[[0, 2]], l); first = joints[f"toe_{t}_bend"] + l; tip = first + joints[f"tip_{t}_bend"]
                dx, dz = biped._turned((at[f"left_tip_{t}"] - at[f"left_toe_{t}"])[[0, 2]], first); rolled, up = walk.Sole(skin[f"tip_{t}"], at[f"left_tip_{t}"])(tip)
                over = 1000 * (high + z + dz - up); slip = 1000 * (ahead + x + dx - (at[f"left_tip_{t}"] - at["left_toe_3"])[0] - rolled); on = (over < 2) & (share > c["flat"])
                out.append([max(np.abs(np.diff(q)).max() for q in (a, b)), max(np.abs(np.diff(q, 2)).max() for q in (a, b)), over.min(), np.abs(np.diff(slip)[on[1:]]).max() if on[1:].any() else 0])
        out = np.array(out)
        print(f"{turn:4d}  {np.round(tips)}  {out[:, 0].max():6.1f} {out[:, 1].max():6.1f}  {out[:, 2].min():6.1f}  {out[:, 3].max():6.1f}")
