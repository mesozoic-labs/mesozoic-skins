"""same.py SCULPT OUT: what the quickly made parts of the form look like in a folder with the scripts."""
import pickle, sys
sys.path[:0] = [sys.argv[1], "/home/user/mesozoic-skins/tools"]
import numpy as np


class Recorder:
    """Keeps the arguments of every call."""

    def __init__(self): self.calls = []
    def __getattr__(self, name):
        def call(*a, **k):
            self.calls.append((name, [np.array(x, float) if not isinstance(x, str) else x for x in a if x is not None], {n: np.array(x, float) for n, x in k.items() if x is not None}))
            return np.array(a[0], float) + 0.1 if name == 'trace' else self
        return call


import face, head, mouth, talons, teeth
h = Recorder()
face._brow(h)
out = {"brow": h.calls, "crests": head.crests(), "claws": talons.horn(), "teeth": [teeth.meshes(n) for n in ("upper", "lower")], "eyes": face.eyes(), "spacing": mouth.spacing(np.random.default_rng(1).uniform((2000, -100, 1850), (2900, 100, 2100), (20000, 3)))}
pickle.dump(out, open(sys.argv[2], "wb"))
