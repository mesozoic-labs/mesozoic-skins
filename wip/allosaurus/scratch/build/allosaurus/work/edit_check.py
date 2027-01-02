from pathlib import Path
p = Path("/home/user/mesozoic-skins/allosaurus_fragilis/sculpt/check.py"); s = p.read_text()
# limbs: on the right, because the left shin has the lump; and only where they lie free
s = s.replace('''#: Which sides of a slice of a limb lie free: from which share of the way between the joints on.
FREE = {
    "thigh": {"front": 0.9, "rear": 0.9, "inner": 0.9, "outer": 0.2},
    "shank": {"front": 0.0, "rear": 0.0, "inner": 0.0, "outer": 0.0},
    "metatarsus": {"front": 0.0, "rear": 0.0, "inner": 0.0, "outer": 0.0},
    "upper_arm": {"front": 0.7, "rear": 0.4, "inner": 0.7, "outer": 0.4},
    "forearm": {"front": 0.1, "rear": 0.0, "inner": 0.0, "outer": 0.0},
}
''', '''#: From which to which share of the way between the joints each side of a limb lies free. Elsewhere the body, the other
#: part of the limb in a bend, the first toe or the pad of the heel lies there.
FREE = {
    "thigh": {"front": (2, 2), "rear": (0.7, 0.8), "inner": (2, 2), "outer": (0, 1)},
    "shank": {"front": (0.1, 1), "rear": (0.1, 1), "inner": (0.1, 1), "outer": (0, 1)},
    "metatarsus": {"front": (0.1, 0.8), "rear": (0, 0.6), "inner": (0, 0.6), "outer": (0, 1)},
    "upper_arm": {"front": (0, 0.6), "rear": (2, 2), "inner": (2, 2), "outer": (0, 1)},
    "forearm": {"front": (0.4, 1), "rear": (0, 1), "inner": (0.2, 1), "outer": (0, 1)},
}
''')
s = s.replace('''    """The left limbs, cut square to the lines between their joints. Rows of (limb, share of the way, wanted, got):
    front, rear, inner and outer distance of the skin from that line in mm, where it lies free."""
    rows = []
    for name, c in EVIDENCE["limbs"].items():
        a, b, front = (np.array(c[k], float) for k in ("from", "to", "front"))
        outer = np.cross(unit(b - a), front)
        outer *= np.sign(outer[1])
''', '''    """The right limbs, because the left shin has its healed lump, cut square to the lines between their joints. Rows of
    (limb, share of the way, wanted, got): front, rear, inner and outer distance of the skin from that line in mm, where
    it lies free."""
    rows = []
    for name, c in EVIDENCE["limbs"].items():
        a, b, front = (np.array(c[k], float) * (1, -1, 1) for k in ("from", "to", "front"))
        outer = np.cross(unit(b - a), front)
        outer *= -np.sign(outer[1])
''')
s = s.replace('''            ways, free = (front, -front, -outer, outer), [share >= FREE[name][k] for k in ("front", "rear", "inner", "outer")]
''', '''            ends = [FREE[name][k] for k in ("front", "rear", "inner", "outer")]
            ways, free = (front, -front, -outer, outer), [low <= share <= high for low, high in ends]
''')
p.write_text(s)
