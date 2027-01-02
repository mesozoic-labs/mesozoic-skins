"""measure.py GROUP ... : folded area, stretch and squeeze of the skin in the poses of a group, each against the whole skin that moves."""
import sys
sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/rig/allosaurus/work")
from bench import *
L = lambda **k: {f"left_{n}": x for n, x in k.items()}
GROUPS = {
    "hip": [L(thigh_swing=-58, shin_knee=75), L(thigh_swing=-30, shin_knee=45), L(thigh_swing=25), L(thigh_swing=65, shin_knee=40), L(thigh_spread=23.8), L(thigh_spread=-11), L(thigh_turn=26), L(thigh_turn=-30),
            {"left_thigh_swing": -12, "right_thigh_swing": 22}, {"thigh_swing": -28, "shin_knee": 50}, {"thigh_swing": -57, "shin_knee": 77}],
    "knee": [L(shin_knee=84), L(shin_knee=40), L(shin_knee=-45)],
    "ankle": [L(foot_ankle=-80), L(foot_ankle=-40), L(foot_ankle=32), L(foot_tilt=12.9), L(foot_tilt=-7), L(foot_turn=-20), L(foot_turn=16)],
    "toes": [L(toe_2_bend=-28, toe_3_bend=-28, toe_4_bend=-28), L(toe_2_bend=50, toe_3_bend=50, toe_4_bend=50), L(toe_2_bend=87, toe_3_bend=87, toe_4_bend=87), L(tip_2_bend=-15, tip_3_bend=-15, tip_4_bend=-15), L(tip_2_bend=45, tip_3_bend=45, tip_4_bend=45), L(toe_2_turn=14, toe_4_turn=-14), L(toe_2_turn=-10, toe_4_turn=10)],
    "arm": [L(upper_arm_swing=57), L(upper_arm_swing=-21), L(upper_arm_spread=45), L(forearm_elbow=52), L(forearm_elbow=-22), L(hand_wrist=40), L(hand_wrist=-20), L(finger_1_curl=12, claw_1_curl=38, finger_2_curl=18, middle_2_curl=21, claw_2_curl=49, finger_3_curl=12, middle_3_curl=37, claw_3_curl=65),
            L(finger_1_curl=-62, claw_1_curl=-37, finger_2_curl=-45, middle_2_curl=-43, claw_2_curl=-32, finger_3_curl=-48, middle_3_curl=-97, claw_3_curl=-32)],
    "neck": [{"neck_1_pitch": 6}, {"neck_2_pitch": 30.5}, {"neck_3_pitch": 20.9}, {"neck_4_pitch": 10.7}, {"neck_2_pitch": 29.9, "neck_3_pitch": 13.3, "neck_4_pitch": 3, "neck_5_pitch": -2.5, "skull_pitch": -5.5, "jaw_open": 18},
             {"neck_2_pitch": -8, "neck_3_pitch": -15.1, "neck_4_pitch": -22.8, "neck_5_pitch": -9.9}, {"neck_1_yaw": 12.5, "neck_2_yaw": 25, "neck_3_yaw": 31, "neck_4_yaw": 31, "neck_5_yaw": 15.6, "skull_yaw": 18.8}, {"skull_pitch": 45}, {"skull_pitch": -10.9}, {"skull_roll": 20}, {"jaw_open": 55}],
    "trunk": [{f"back_{i}_pitch": 5 for i in (1, 2, 3)}, {f"back_{i}_pitch": -5 for i in (1, 2, 3)}, {f"back_{i}_yaw": 7 for i in (1, 2, 3)}, {f"tail_{i}_yaw": 15 if i < 4 else 14 for i in range(1, 12)}, {f"tail_{i}_pitch": 10 for i in range(1, 12)}, {f"tail_{i}_pitch": -9 for i in range(1, 12)}],
}


def table(group, v, f, w, poser, say=True):
    rows = []
    for turns in GROUPS[group]:
        q = poser.q(turns); turn, _ = poser.frames(q)
        moving = np.abs(turn - np.eye(3)).sum((1, 2)) > 1e-9
        now = poser.places(v, w, q)
        mine = (w[:, moving].max(1) > 1e-3)[f].any(1)
        area, big, small, folded = strain(v, f[mine], w, now, turn)
        fine = area > 1e-10; order = np.argsort(big[fine]); total = np.cumsum(area[fine][order]); big99 = big[fine][order][np.searchsorted(total, .995 * total[-1])]
        order = np.argsort(small[fine]); total = np.cumsum(area[fine][order]); small1 = small[fine][order][np.searchsorted(total, .005 * total[-1])]
        where = now[f[mine][folded]].mean((0, 1)) if folded.any() else np.zeros(3)
        rows.append((1e4 * area[folded].sum(), 1e4 * area[big > 1.6].sum(), 1e4 * area[small < .4].sum(), big99, small1))
        if say: print(f"  {str(turns).replace('left_', '').replace(chr(39), ''):100.100s} folded {rows[-1][0]:7.1f} cm2, >1.6 {rows[-1][1]:7.0f}, <0.4 {rows[-1][2]:7.0f}, {big99:5.2f} {small1:5.2f} at {np.round(where, 2)}")
    return np.array(rows)


if __name__ == "__main__":
    made, shares = form(); bones = skeleton.bodies(); poser = Poser(bones); v, f = made["hide"]
    t = time.time(); w = rigging.hide(v, np.asarray(shares["hide"], float), bones); print(f"weights {time.time() - t:.1f} s, sums within {np.abs(w.sum(1) - 1).max():.0e}, at most {(w > 0).sum(1).max()} bones")
    for group in sys.argv[1:]:
        print(group); table(group, v, f, w, poser)
