"""Which entries of adult.json does no script read? Every look at a key is written down while all parts are built, coarse
where the form is heavy."""
import json
import sys
from pathlib import Path

A = Path("/home/user/mesozoic-skins/allosaurus_fragilis/sculpt")
sys.path.insert(0, str(A)); sys.path.insert(0, str(A.parents[1] / "tools"))
SEEN, WHOLE = set(), set()


class Dict(dict):
    path = ()
    def __getitem__(self, k): SEEN.add(self.path + (k,)); return super().__getitem__(k)
    def get(self, k, d=None): SEEN.add(self.path + (k,)); return super().get(k, d)
    def items(self): SEEN.update(self.path + (k,) for k in self); return super().items()
    def values(self): SEEN.update(self.path + (k,) for k in self); return super().values()
    def __or__(self, other): out = Dict(dict.__or__(self, other)); out.path = self.path; return out


class List(list):
    path = ()
    def __getitem__(self, k): SEEN.add(self.path + (k,) if isinstance(k, int) else self.path + ("*",)); return super().__getitem__(k)
    def __iter__(self): WHOLE.add(self.path); return super().__iter__()


def watch(x, path=()):
    if isinstance(x, dict): out = Dict({k: watch(v, path + (k,)) for k, v in x.items()})
    elif isinstance(x, list) and any(isinstance(y, (dict, list)) for y in x): out = List(watch(v, path + (i,)) for i, v in enumerate(x))
    else: return x
    out.path = path
    return out


import adult
words = adult.ORIGIN
adult.SPEC = watch(json.loads(json.dumps(adult.SPEC)))
import animal, arms, body, check, face, feet, folds, head, mouth, skeleton, talons, teeth  # noqa
f = animal.hide(2.0)
animal.head.crests(); animal.face.eyes(); talons.horn(); teeth.meshes("upper"); teeth.meshes("lower"); mouth.mouth(); skeleton.bodies()
mouth.spacing(animal.np.zeros((3, 3))); animal._fine_places()
if len(sys.argv) > 1:
    np = animal.np
    with np.load(sys.argv[1]) as data:
        made = {n[:-2]: (data[n], data[f"{n[:-2]}_f"]) for n in data if n.endswith("_v")}
        shares = {n[:-4]: data[n] for n in data if n.endswith("_jaw")}
    check.report(made, shares)


def unread(x, path=()):
    out = []
    if isinstance(x, dict):
        for k in dict.keys(x):
            if k in words and len(path) == 1: continue
            if path + (k,) not in SEEN: out.append(path + (k,))
            else: out += unread(dict.__getitem__(x, k), path + (k,))
    elif isinstance(x, list) and path not in WHOLE:
        pass  # np.array reads a list without __iter__; rows of numbers are always taken whole.
    return out


print("NOT READ:"); [print("  ", ".".join(map(str, p))) for p in unread(adult.SPEC) if p[0] != "about"]
