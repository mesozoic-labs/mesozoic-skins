"""Check the sculpt after its round trip through Blender and the MuJoCo skin exporter. No display needed."""

import argparse
import json
import sys
from itertools import product
from pathlib import Path

import mujoco
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

from form import BLEND_END, EYE, FINGER, OUTLINE, SHOULDER, TIP
from make import MODEL, SPECIES
from sculptkit import rig


def attach(source, pack):
    """Add the sculpt's textured meshes to the example in memory. Hide its own visual geometry."""
    spec = mujoco.MjSpec.from_file(str(source))
    for skin in list(spec.skins):
        spec.delete(skin)
    meta = json.loads((pack / "skin.json").read_text())
    if meta["species"] != SPECIES or meta["embodiment"] != "anatomical":
        raise ValueError("Expected the Quetzalcoatlus anatomical skin")
    if {entry["name"] for entry in meta["skins"]} != {"hide", "eyes", "bill", "crest", "membrane", "arms"}:
        raise ValueError("Export all six meshes in the Skin collection")
    for entry in meta["skins"]:
        name = "sculpt_" + entry["name"]
        material = spec.add_material(
            name=name, rgba=entry["rgba"], specular=entry["specular"], shininess=entry["shininess"]
        )
        spec.add_texture(
            name=name,
            type=mujoco.mjtTexture.mjTEXTURE_2D,
            colorspace=mujoco.mjtColorSpace.mjCOLORSPACE_LINEAR,
            file=str((pack / entry["texture"]).resolve()),
        )
        material.textures[mujoco.mjtTextureRole.mjTEXROLE_RGB] = name
        spec.add_skin(name=name, material=name, file=str((pack / entry["file"]).resolve()))
    model = spec.compile()
    model.geom_rgba[:, 3] = 0
    return model


def measurements(model, rest):
    """Compare the documented adult with the exported skin and the unmodified reference flight rig."""
    adult = json.loads(Path(__file__).with_name("adult.json").read_text(encoding="utf-8"))
    dimensions, landmarks = adult["dimensions"], adult["landmarks"]
    front, back, _ = OUTLINE.integrate(SHOULDER, TIP)
    measured = {
        "span_m": np.ptp(rest[:, 1]),
        "bill_to_toes_m": np.ptp(rest[:, 0]),
        "height_m": np.ptp(rest[:, 2]),
        "bill_tip_x_m": rest[:, 0].max(),
        "projected_membranes_m2": 2 * (front - back),
        "wing_finger_fraction": (TIP - FINGER) / (TIP - SHOULDER),
        "trial_mass_kg": mujoco.mj_getTotalmass(model),
    }
    for name, value in measured.items():
        np.testing.assert_allclose(value, dimensions[name], rtol=0, atol=0.0005, err_msg=name)
    np.testing.assert_allclose(model.body("l_wing").pos, landmarks["shoulder"], err_msg="shoulder")
    np.testing.assert_allclose(EYE, landmarks["eye_center"], err_msg="eye_center")

    # At an anatomical station the vertices form an ellipse. Its extremes give the center even at UV seams.
    skin = model.skin("sculpt_arms").id
    start = model.skin_vertadr[skin]
    limbs = rest[start : start + model.skin_vertnum[skin]]
    left = limbs[limbs[:, 1] > 0]
    for name in ("elbow", "wrist", "wing_finger_base", "knee", "ankle", "longest_toe_tip"):
        point = landmarks[name]
        axis = 1 if name in ("elbow", "wrist", "wing_finger_base") else 0
        ring = left[np.isclose(left[:, axis], point[axis], atol=1e-6, rtol=0)]
        if not len(ring):
            raise ValueError(f"No section through the exported limb at {name}")
        center = (ring.max(0) + ring.min(0)) / 2
        np.testing.assert_allclose(center, point, atol=1e-6, rtol=0, err_msg=name)


def check(model, trace=None):
    data, scene = mujoco.MjData(model), mujoco.MjvScene(model, maxgeom=100)
    options, camera = mujoco.MjvOption(), mujoco.MjvCamera()
    rest = model.skin_vert.reshape(-1, 3)
    measurements(model, rest)
    np.testing.assert_allclose([rest[:, 1].min(), rest[:, 1].max()], [-TIP, TIP], atol=1e-5)
    uv = model.skin_texcoord
    if not np.isfinite(uv).all() or uv.min() < -1e-6 or uv.max() > 1 + 1e-6:
        raise ValueError("The exported skin has invalid texture coordinates")
    for start, count in zip(model.skin_texcoordadr, model.skin_vertnum):
        if start < 0 or np.ptp(uv[start : start + count], axis=0).min() < 0.75:
            raise ValueError("Missing or collapsed UV chart")

    # Drive every combination of hinge limits together as well as each hinge on its own.
    poses, names = rig.sweep(model)
    joints = [model.joint(name).id for name in names]
    corners = np.array(list(product(*model.jnt_range[joints])))
    stress = np.tile(model.qpos0, (len(corners), 1))
    stress[:, model.jnt_qposadr[joints]] = corners
    poses = np.vstack([poses, stress])
    if trace:
        with np.load(trace) as recording:
            poses = np.vstack([poses, recording["qpos"]])
    faces = np.vstack(
        [
            model.skin_face[first : first + count] + start
            for start, first, count in zip(model.skin_vertadr, model.skin_faceadr, model.skin_facenum)
        ]
    )
    # Loading only the flexible part keeps the stress test quick. Rigid triangles cannot change their area.
    y = abs(rest[faces, 1])
    blend = faces[(y.max(1) > SHOULDER) & (y.min(1) < BLEND_END)]

    def area(vertices):
        a, b, c = vertices[blend].transpose(1, 0, 2)
        return np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2

    reference = area(rest)
    if reference.min() <= 0:
        raise ValueError("Degenerate triangle in the rest pose")
    ratios = []

    # Outside the shoulder blend, the outer wing and the middle of the back each follow just one bone.
    for pose in poses:
        data.qpos[:] = pose
        mujoco.mj_forward(model, data)
        mujoco.mjv_updateScene(model, data, options, None, camera, mujoco.mjtCatBit.mjCAT_ALL, scene)
        moved = scene.skinvert.reshape(-1, 3)
        if not np.isfinite(moved).all():
            raise ValueError("Non-finite skin vertices")
        ratio = area(moved) / reference
        ratios.append((ratio.min(), ratio.max()))
        for name, side in (("torso", 0), ("l_wing", 1), ("r_wing", -1)):
            region = side * rest[:, 1] >= BLEND_END if side else abs(rest[:, 1]) <= SHOULDER
            body = data.body(name)
            expected = (rest[region] - [0, side * SHOULDER, 0]) @ body.xmat.reshape(3, 3).T + body.xpos
            np.testing.assert_allclose(moved[region], expected, atol=2e-5, rtol=0)
    least, most = np.min(ratios), np.max(ratios)
    if least < 0.3 or most > 3.0:
        raise ValueError(f"Check the wing roots for collapse or stretch: area ratios {least:.3f} to {most:.3f}")
    print(f"{model.nskin} skins follow {len(names)} joints through {len(poses)} poses.")
    print(f"Area of triangles around the wing roots, relative to rest: {least:.3f} to {most:.3f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pack", type=Path)
    parser.add_argument("--model", type=Path, default=MODEL)
    parser.add_argument("--trace", type=Path, help="Also test the flight audit recording")
    args = parser.parse_args()
    check(attach(args.model, args.pack), args.trace)
