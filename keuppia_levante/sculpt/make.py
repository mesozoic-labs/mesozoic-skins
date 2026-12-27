"""Build the animal, one step after the other. OUT is any folder, for example
build/keuppia_levante, which git ignores.

python make.py form OUT     sculpt the animal and measure it      OUT/form.npz
python make.py skin OUT     lay the skin out flat and paint it    OUT/skin.npz, OUT/textures/
python make.py rig OUT      joints, a loop of swimming, a sweep   OUT/bones.xml, OUT/rig.npz, OUT/swim.npz

After exporting OUT/animal.blend with tools/export_skin.py:

python make.py model OUT PACK    the MuJoCo model that shows the skin pack, beside the pack

To try things out, --size 0.5 or 0.25 paints smaller images, and --only paints some of them again.

The first build after a fresh checkout compiles the kit's functions and may differ from later ones by a vertex or two.
"""

import os
import sys
from pathlib import Path

os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import numpy as np

import animal
import check
import eyes
import fins
import suckers
from sculptkit import steps

#: The large images. The step skin can paint each of them alone.
SKIN = ("body", "arms", "fins")


def small_parts(hide):
    """Everything that is not skin, as arrays named after the part they belong to."""
    out = {f"suckers_{name}": values for name, values in vars(suckers.standing(hide)).items()}
    out |= dict(zip(("fins_v", "fins_f", "fins_side", "fins_far"), fins.both(hide.v, hide.f)))
    return out | dict(zip(("eyes_v", "eyes_f", "eyes_uv"), eyes.both()))


def make_form(options, say):
    hide = animal.hide(say)
    parts = small_parts(hide)
    np.savez(options.out / "form.npz", **{f"hide_{k}": v for k, v in vars(hide).items()}, **parts)
    say(f"{len(hide.f) + sum(len(f) for name, f in parts.items() if name.endswith('_f')):,} triangles in all")
    check.main(options.out)


def make_skin(options, say):
    import skin

    steps.paint(skin, options, say)


SPECIES = "keuppia_levante"


def make_rig(options, say):
    import rigging
    import swim
    from sculptkit import rig

    bones = rigging.bones()
    say(f"{len(bones)} bodies that weigh {1000 * sum(bone.mass for bone in bones.values()):.0f} g")
    rig.write_model(options.out / "bones.xml", SPECIES, "The bodies without their skin.", bones)
    model = rig.load(options.out / "bones.xml")
    motion, groups = swim.motion(model), rigging.sweep()
    rig.write_rig(
        options.out, model, motion, swim.loop_way(), SPECIES, "adult, 32 cm long", "swim",
        along=rigging.along, together=groups, fps=swim.FPS,
    )  # fmt: skip


def make_model(options, say):
    import rigging
    import swim
    from sculptkit import build, rig

    model = rig.load(options.out / "bones.xml")
    (images, flakes), (paints, ground) = swim.flakes(), swim.floor()
    note = "A display model of an adult Keuppia levante, 32 cm long, written by sculpt/make.py."

    def write(path, pack, skins):
        rig.write_model(
            path, f"{SPECIES}_adult", note, rigging.bones(), look=rigging.SEA, cameras=swim.along(),
            frame=((0, 0, 0), 0.32), pack=pack, skins=skins, keys=swim.stills(model),
            world=[*swim.cameras(), *flakes, *ground], assets=[*images, *paints],
        )  # fmt: skip

    build.display_model(options.pack, options.out / "swim.npz", write)


STEPS = {"form": make_form, "skin": make_skin, "rig": make_rig, "model": make_model}

if __name__ == "__main__":
    steps.run(__doc__, STEPS, SKIN)
