"""insert_make.py MAKE.py : puts the steps rig and model into make.py as it stands now. The sculptor may be working on the same file."""
import re, sys
from pathlib import Path
path = Path(sys.argv[1]); s = path.read_text(encoding="utf-8"); first = s
if "def make_rig" in s: sys.exit("has them already")
def swap(old, new, count=1):
    global s
    assert old in s, old
    s = s.replace(old, new, count)
form = "python make.py form OUT     sculpt the animal and measure it against the evidence    OUT/form.npz\n"
swap(form, form + "python make.py rig OUT      joints, the walk and a tour of all joints    OUT/bones.xml, OUT/rig.npz, OUT/walk.npz\n")
last = [m for m in re.finditer(r"python make\.py \w+ OUT .*\n", s[:s.index('"""', 5)])][-1]
s = s[:last.end()] + "\nAfter exporting a .blend with tools/export_skin.py:\n\npython make.py model OUT PACK    the MuJoCo model that shows the skin pack, beside the pack\n" + s[last.end():]
names = re.search(r"from sculptkit\.steps import (.*)\n", s); have = sorted({*names[1].split(", "), "load"})
s = s[:names.start()] + f"from sculptkit.steps import {', '.join(have)}\n" + '''
SPECIES = "allosaurus_fragilis"
#: Cameras for MuJoCo: where they stand when the walk begins and what they look at, in meters, and their angle of view.
CAMERAS = {
    "beside": ((-1.05, 15.5, 1.5), (-1.05, 0, 1.13), 19.5),
    "ahead": ((11.7, 3.5, 1.7), (0.8, 0, 1.15), 15),
    "behind": ((-11.8, 3.2, 2.6), (-0.8, 0, 1.2), 17),
}
''' + s[names.end():]
new = '''def meshes(form):
    """The meshes of the form in meters, as (vertices, triangles), and how much of them goes with the jaw."""

    def part(end):
        return {name.removesuffix(end): form[name] for name in form if name.endswith(end)}

    return {name: (v / 1000, form[f"{name}_f"]) for name, v in part("_v").items()}, part("_jaw")


def prepared(out):
    """The bones with their weight, and the walk before its first step."""
    import gait
    import rigging
    import skeleton
    from sculptkit import rig

    made, jaw = meshes(load(out / "form.npz"))
    bones = rigging.loaded(made, skeleton.bodies())
    rig.write_model(out / "bones.xml", SPECIES, "The bones without their skin.", bones)
    return bones, gait.prepared(rig.load(out / "bones.xml"), bones, made, rigging.weights(made, jaw, bones))


def make_rig(options, say):
    import gait
    import rigging
    from sculptkit import rig

    bones, walked = prepared(options.out)
    say(f"{len(bones)} bones that weigh {sum(bone.mass for bone in bones.values()):,.0f} kg")
    walk, stills = walked(say=say), gait.stills(walked)
    moves = {"along": rigging.beside(bones), "together": rigging.tour(bones)}
    rig.write_rig(options.out, walked.model, walk, gait.WAY, SPECIES, "adult, 7.8 m long", stills=stills, **moves)


'''
at = s.index("def make_skin(") if "def make_skin(" in s else s.index('if __name__ == "__main__":'); s = s[:at] + new + s[at:]
model = '''def make_model(options, say):
    import gait
    from sculptkit import build, rig

    bones, walked = prepared(options.out)
    # The pattern of the ground is as long as a third of the extent. So it looks the same again after each loop.
    around = {"frame": ((0.05, 0, 1.1), 1.5 * gait.WAY), "shadow": 2.4, "keys": [*gait.stills(walked).items()]}
    around["world"] = [rig.camera(name, *how) for name, how in CAMERAS.items()]

    def write(path, pack, skins):
        note = "A display model of an adult Allosaurus fragilis, 7.8 m long, written by sculpt/make.py."
        rig.write_model(path, f"{SPECIES}_adult", note, bones, pack=pack, skins=skins, **around)

    build.display_model(options.pack, options.out / "walk.npz", write)


'''
at = s.index('if __name__ == "__main__":'); s = s[:at] + model + s[at:]
table = re.search(r'"form": make_form', s); assert table
s = s[:table.end()] + ', "rig": make_rig' + s[table.end():]; end = s.index("}", table.end()); s = s[:end] + ', "model": make_model' + s[end:]
path.write_text(s, encoding="utf-8"); print("inserted:", len(s) - len(first), "characters")
