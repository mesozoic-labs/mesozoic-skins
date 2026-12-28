"""The walk of the evidence (recommendation.walk in evidence.json) in the words of biped.Walk.
Angles of the foot and the toes come out of its table with fit_evidence.py. Three things are other than there. A track of
0.20 m, which it calls as good as 0.16, and a wider arc in the air keep the small first toe from the other leg. And the
ground pushes 30 mm farther back: the table was solved with the center of mass 0.13 m ahead of the hips, and by its own
rule the push moves back as the weight does. The rough animal has it at 0.10 m."""

TAIL = ((0.9, 0.25, 0.05),) * 4 + ((0.5, 0.33, 0.12),) * 3 + ((0.4, 0.25, 0.20),) * 4  # aside, up, late; for each third.

WALK = {
    "stride": 2.0, "strides": 4, "frames": 36,  # 1.5 s at 24 frames per second. 43 frames (1.8 s) look heavier.
    "down": {"hind": 0.7},
    "order": {"left_hind": 0.0, "right_hind": 0.5},
    "hind": {
        "aside": 0.10, "lands": -6, "flat": 0.14,
        "lean": [[0, -11.9], [0.1, -7.2], [0.21, -7.3], [0.36, -3.9], [0.5, 1.5], [0.64, 8.6], [0.79, 18.4], [0.9, 26.5], [1, 31.7]],
        "roots": [0.50, 1.12, 38], "tips": [0.64, 1.12, 31],
        "loads": 0.286, "unloads": 0.286,
        "push": [[0, -0.05], [0.11, 0.04], [0.5, 0.13], [0.86, 0.23], [1, 0.30]], "push_inward": 0.0,
        "clear": 0.057, "fold": {f"{bone}_{toe}_bend": x for toe in (3, 2, 4) for bone, x in (("toe", 50), ("tip", 5))} | {"shin_knee": 25},
        "lag": 0.25, "stray": 0.02, "lead": 0.05, "outward": 0.12,
    },
    "body": {"hip": 1.675, "bob": 0.018, "pitch": [0.7, 0.12], "yaw": [3.0, 0.02], "roll": [1.2, 0.81]},
    "head": {"look": 8, "nod": [0.3, 0.2], "neck_nods": 0.6, "steady": [0.5, 0.9], "turns": 1.0},
    "tail": {"swing": [list(row) for row in TAIL], "level": 0.8, "lift": [0.42, 0.5], "drift": [0.3, 0.1]},
    "uneven": {
        "tempo": 0.03, "body": 0.12, "prints": 0.02, "lift": 0.1, "own": {"left_hind": 0.0, "right_hind": 0.6},
        "turn": {"hind": 2.5},
    },
}

#: The turns near which a leg with seven joints stays: knees out, clear of the pubic boot, and feet that point ahead.
WAY = {"thigh_spread": 0, "thigh_turn": 14, "foot_turn": -10}
