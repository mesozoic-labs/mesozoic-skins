"""See a rigged animal in MuJoCo straight from arrays, without a detour through Blender.

    sys.path.insert(0, "/tmp/claude-0/s/175075497205/scratchpad/verify")
    from quickpack import pack
    model = pack(folder, "species_name", bones, meshes, motion=qpos, fps=24, look=rig.LAND, cameras=(...), keys=[...])

bones   {name: rig.Bone}, in the order of rig.ordered().
meshes  {name: (v in metres, f, weights, look)}: weights has one column per bone, in the same order. look is a color
        (r, g, b) from 0 to 1, or (uv with one row per vertex, path of a PNG).
More arguments go to rig.write_model(), such as shadow, world and assets.
It writes folder/adult.xml, folder/demo_skin/ and folder/walk.npz, the layout that check_mujoco.py, check_bend.py and
check_gait.py read. The finished animal gets these files from tools/export_skin.py and make.py instead.
"""
import json
import shutil
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, "/home/user/mesozoic-skins/tools")
sys.path.insert(0, str(Path(__file__).resolve().parent))
from sculptkit import rig  # noqa: E402
from skins import write_skn  # noqa: E402


def pack(folder, species, bones, meshes, motion=None, fps=24, look=rig.LAND, cameras=(), keys=(), name="walk", frame=((0, 0, 1), 3), fovy=38, **more):
    folder = Path(folder)
    (folder / "demo_skin").mkdir(parents=True, exist_ok=True)
    order = list(bones)
    at = np.array([bones[b].at for b in order], float)
    turned = np.tile([1.0, 0, 0, 0], (len(order), 1))
    entries = []
    for part, (v, f, w, paint) in meshes.items():
        entry = {"name": part, "file": f"{part}.skn", "rgba": [1, 1, 1, 1], "specular": 0.1, "shininess": 0.12}
        uv = None
        if len(paint) == 2:
            uv, image = paint
            shutil.copyfile(image, folder / "demo_skin" / f"{part}.png")
            entry["texture"] = f"{part}.png"
        else:
            entry["rgba"] = [*map(float, paint), 1]
        write_skn(folder / "demo_skin" / entry["file"], v, f, np.asarray(w, np.float32), order, at, turned, uv)
        entries.append(entry)
    manifest = {"schema": "mesozoic.demo-skin/v1", "species": species, "embodiment": "anatomical", "skins": entries}
    (folder / "demo_skin/skin.json").write_text(json.dumps(manifest, indent=2))
    rig.write_model(folder / "adult.xml", species, "A test.", bones, look, cameras, frame, "demo_skin", entries, keys, fovy, **more)
    model = rig.load(folder / "adult.xml")
    if rig.names(model) != order:
        raise ValueError("The bones are not in MuJoCo's order. Use rig.ordered().")
    if motion is not None:
        closed = np.vstack([motion, motion[0]])  # As sculptkit.rig.write_rig does. The way here is estimated.
        closed[-1, 0] += motion[-1, 0] - motion[0, 0] + (motion[1, 0] - motion[0, 0] + motion[-1, 0] - motion[-2, 0]) / 2
        np.savez_compressed(folder / f"{name}.npz", qpos=closed, times=np.arange(len(closed)) / fps)
    return model
