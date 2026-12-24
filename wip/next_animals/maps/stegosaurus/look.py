"""Side views of changed leg sets, and how far each limb hide stands out of the trunk above the joint."""
import json, math, sys, tempfile
from pathlib import Path
import mujoco, numpy as np
from PIL import Image, ImageDraw
import examples.stegosaurus_stenops.build as build
import examples.stegosaurus_stenops.limbs as limbs
from examples.stegosaurus_stenops.axial import TRUNK, _profile
from examples.stegosaurus_stenops.render import _font, _view, camera
from variants import BASE

out, sets = Path(sys.argv[1]), json.loads(sys.argv[2])
tiles = []
for name, change in sets.items():
    parts = {g: {**BASE[g], **change.get(g, {})} for g in BASE}
    for p in parts.values():
        if "bend" in p:
            c = math.cos(math.radians(p.pop("bend")))
            p["z"] = p["h"] + math.sqrt(p["a"] ** 2 + p["b"] ** 2 - 2 * p["a"] * p["b"] * c)
    def morphology(leg):
        fore = leg.endswith("f"); p = parts["fore" if fore else "hind"]; s = 1 if leg.startswith("l") else -1
        return (p["x"], s * p["y"], p["z"]), (p["a"], p["b"]), p["h"], -1 if fore else 1
    limbs.morphology = morphology
    with tempfile.TemporaryDirectory(dir=out.parent) as tmp:
        path = Path(tmp) / "model.xml"; build.build_model().write(path)
        model = mujoco.MjModel.from_xml_path(str(path))
    data = mujoco.MjData(model); mujoco.mj_forward(model, data)
    for leg in ("lf", "lh"):
        i = mujoco.mj_name2id(model, mujoco.mjtObj.mjOBJ_SKIN, leg + "_hide")
        v = model.skin_vert[model.skin_vertadr[i] : model.skin_vertadr[i] + model.skin_vertnum[i]]
        joint = np.array(morphology(leg)[0]); top = v[v[:, 2] > joint[2] - 0.02]
        # share of the skin above the joint that lies inside the trunk's elliptical section
        inside = []
        for x, y, z in top:
            w, lo, hi = _profile(TRUNK, x); inside.append((y / w) ** 2 + ((z - (lo + hi) / 2) / ((hi - lo) / 2)) ** 2)
        w, lo, hi = _profile(TRUNK, joint[0])
        print(f"{name:22s} {leg}: joint {np.round(joint, 3)}, trunk there {lo:.2f}..{hi:.2f} m high, half width {w:.3f}; joint at {(joint[1] / w) ** 2 + ((joint[2] - (lo + hi) / 2) / ((hi - lo) / 2)) ** 2:.2f} of the section (1 = surface); hide above the joint {min(inside):.2f}..{max(inside):.2f}")
    options = mujoco.MjvOption(); options.geomgroup[3] = 0; options.sitegroup[:] = 0
    im = _view(model, data, 900, 400, camera((-0.55, 0, 1.15), 4.0, 90, -4), options)
    ImageDraw.Draw(im).text((12, 8), name, font=_font(20), fill="black"); tiles.append(im)
sheet = Image.new("RGB", (900 * 2, 400 * math.ceil(len(tiles) / 2)), "white")
for k, im in enumerate(tiles):
    sheet.paste(im, (900 * (k % 2), 400 * (k // 2)))
sheet.save(out)
