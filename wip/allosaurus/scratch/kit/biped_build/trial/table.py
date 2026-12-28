"""The numbers of the walk of the trial."""

WALK = {
    "stride": 2.4, "strides": 3, "frames": 48,
    "down": {"hind": 0.65},
    "order": {"left_hind": 0.0, "right_hind": 0.5},
    "hind": {
        "aside": 0.125, "lands": -6, "flat": 0.14,
        "lean": [[0, -12], [0.15, -6], [0.45, 8], [0.66, 22], [0.84, 38], [1, 54]],
        "roots": [0.52, 1.10, 60], "tips": [0.78, 1.16, 50],
        "loads": 0.23, "unloads": 0.23,
        "push": [[0, 0.0], [0.2, 0.03], [0.5, 0.08], [0.8, 0.17], [1, 0.24]], "push_inward": 0.0,
        "clear": 0.07, "fold": {"toe_3_bend": 18, "toe_2_bend": 18, "toe_4_bend": 18, "tip_3_bend": 12, "tip_2_bend": 12, "tip_4_bend": 12},
        "lag": 0.25, "stray": 0.05, "lead": 0.05, "outward": 0.06,
    },
    "body": {"hip": 1.50, "bob": 0.02, "pitch": [0.8, 0.10], "yaw": [3.0, 0.0], "roll": [1.5, 0.83]},
    "head": {"look": 8, "nod": [1.2, 0.2], "neck_nods": 0.6, "steady": [0.4, 0.5], "turns": 0.6},
    "tail": {
        "swing": [[0.5 + 0.12 * i, 0.10 + 0.03 * i, 0.03 * (i + 1) + 0.002 * i * i] for i in range(10)],
        "level": 0.8, "lift": [0.42, 0.5], "drift": [0.3, 0.1],
    },
    "uneven": {
        "tempo": 0.03, "body": 0.12, "prints": 0.02, "lift": 0.1, "own": {"left_hind": 0.0, "right_hind": 0.6},
        "turn": {"hind": 3},
    },
}
