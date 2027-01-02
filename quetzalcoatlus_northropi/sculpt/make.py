"""Build the flight sculpt, Blender file and two skin packs on the example's actual skeleton."""

import argparse
import json
import shutil
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "tools"))

import form
import paint
from form import BLEND_END, SHOULDER
from sculptkit import parts, rig
from sculptkit.surface import step

SPECIES = "quetzalcoatlus_northropi"
ASSETS = Path(__file__).resolve().parents[3] / "mesozoic-labs" / "environments" / SPECIES / "anatomical/assets"
MODEL = ASSETS / f"{SPECIES}_anatomical.xml"
SHINE = {
    "arms": (0.08, 0.16),
    "bill": (0.18, 0.32),
    "membrane": (0.08, 0.14),
    "crest": (0.08, 0.14),
    "hide": (0.06, 0.11),
}


def skeleton(model, folder, trace):
    bodies = rig.names(model)
    expected = {"torso": (0, 0, 0), "l_wing": (0, SHOULDER, 0), "r_wing": (0, -SHOULDER, 0)}
    if set(bodies) != expected.keys():
        raise ValueError(f"Expected {list(expected)} in the flight example, found {bodies}")
    sweep, joints = rig.sweep(model)
    positions, rotations = rig.frames(model, sweep)
    origin = positions[0, bodies.index("torso")].copy()
    positions -= origin
    if not np.allclose(positions[0], [expected[b] for b in bodies]) or not np.allclose(rotations[0], [1, 0, 0, 0]):
        raise ValueError("Check the flight example's shoulder positions and neutral rotations before binding.")
    meta = {
        "schema": "mesozoic.skin-rig/v1",
        "species": SPECIES,
        "embodiment": "anatomical",
        "bodies": bodies,
        "parents": (model.body_parentid[1:] - 1).tolist(),
        "clip_joints": joints,
        "clip_frames_per_joint": rig.SWEEP_FRAMES,
    }
    extra = {}
    if trace:
        with np.load(trace) as replay:
            times, poses = replay["time"], replay["qpos"]
        if (
            times.ndim != 1
            or len(times) < 2
            or poses.shape != (len(times), model.nq)
            or not np.isfinite(poses).all()
            or not np.allclose(np.diff(times), 1 / rig.FPS)
        ):
            raise ValueError("Use the 24 FPS qpos trace from the flight audit")
        rig.inside(model, poses, times)
        at, turned = rig.frames(model, poses)
        extra = dict(motion_pos=at - origin, motion_quat=turned)
    np.savez_compressed(
        folder / "rig.npz",
        meta=json.dumps(meta),
        body_pos=positions[0],
        body_quat=rotations[0],
        clip_pos=positions,
        clip_quat=rotations,
        **extra,
    )
    return bodies


def bind(name, mesh, bodies):
    v, f, uv = mesh
    if name in ("arms", "membrane", "eyes"):
        v, f = parts.mirrored(v, f)
        uv = np.concatenate([uv, uv[:, ::-1] if uv.ndim == 3 else uv])
    share = step(abs(v[:, 1]), SHOULDER, BLEND_END) if name in ("membrane", "arms") else np.zeros(len(v))
    if name == "arms":
        share[v[:, 0] < -0.50] = 0  # Hind feet stay with the pelvis.
    columns = {"torso": 1 - share, "l_wing": share * (v[:, 1] > 0), "r_wing": share * (v[:, 1] < 0)}
    return v, f, uv, np.column_stack([columns[b] for b in bodies])


def blend(folder, meshes, depths):
    import bpy

    from sculptkit import build, studio

    vertices, faces = parts.joined(*meshes.values())
    weights = np.vstack([w for _, _, _, w in meshes.values()])
    armature, meta, table = build.start(folder / "rig.npz", (vertices, weights))
    bodies = meta["bodies"]
    # Reserve the name "hide" for the animal's trunk. The reference must include both wings.
    build.whole_skin(vertices, faces, weights, bodies, armature)
    bpy.data.objects["hide"].name = "whole"
    for name, (v, f, uv, w) in meshes.items():
        prefix = folder / "textures" / name
        image = studio.picture(Path(f"{prefix}_color.png"))
        if name == "eyes":
            material = studio.plain_material(name, image, 0.25, coat=0.45)
        else:
            relief = studio.picture(Path(f"{prefix}_relief.png"), "Non-Color")
            lit = studio.picture(Path(f"{prefix}_mujoco.png"))
            material = studio.skin_material(
                name, image, relief, depths[name], shine=SHINE[name], mujoco=lit, sheen=0.12 if name == "hide" else 0
            )
        build.add_skin(name, v, f, uv, w, material, armature, bodies)
    scene = studio.cycles(samples=32)
    studio.daylight(height=36, direction=-35, width=14)
    studio.camera("portrait", (2.3, 0, 0.42), 3.6, -58, 13, 83)
    studio.camera("wings", (0.6, 0, 0), 16, 1, 80, 45)
    studio.camera("glide", (0.61, 0, 0), 15, -38, 25, 46)
    # Follow the replay without rolling the horizon. A static camera would lose the glider within a second.
    for camera in studio.stage().objects:
        if camera.type == "CAMERA":
            follow = camera.constraints.new("COPY_LOCATION")
            follow.target, follow.subtarget, follow.use_offset = armature, "torso", True
    scene.render.fps = rig.FPS
    build.finish(folder / "animal.blend", armature, meta, table, reference="whole")


def light(pack, output, size):
    """Same vertices and weights for training. Give smaller areas proportionately smaller textures."""
    output.mkdir(parents=True, exist_ok=True)
    for entry in json.loads((pack / "skin.json").read_text())["skins"]:
        shutil.copyfile(pack / entry["file"], output / entry["file"])
        path = entry["texture"]
        with Image.open(pack / path) as image:
            cap = max(1, round(size * paint.SIZES[entry["name"]] / 2048))
            image.thumbnail((cap, cap), Image.Resampling.LANCZOS)
            image.convert("RGB").save(output / path)
    shutil.copyfile(pack / "skin.json", output / "skin.json")


def display(folder, model, trace):
    """Generate a self-contained display model beside the full skin. Its masses only serve playback."""
    bones = {}
    for i, body in enumerate(rig.names(model), start=1):
        parent = model.body_parentid[i]
        joints = [
            (model.joint(j).name, model.jnt_axis[j], *np.rad2deg(model.jnt_range[j]))
            for j in np.flatnonzero(model.jnt_bodyid == i)
            if parent
        ]
        bones[body] = rig.Bone(
            model.body(parent).name if parent else None,
            model.body_pos[i] if parent else (0, 0, 0),
            joints,
            mass=model.body_mass[i],
        )

    if trace:
        with np.load(trace) as source:
            poses = source["qpos"].copy()
    else:
        poses, _ = rig.sweep(model)
    # Replay in the same local frame as the Blender cameras. Time includes the terminal sample.
    poses[:, :3] -= model.qpos0[:3]
    np.savez_compressed(folder / "motion.npz", qpos=poses, times=np.arange(len(poses)) / rig.FPS)
    stills = [
        (name, rig.pose(model, {f"{side}_shoulder_roll": roll for side in ("l", "r")}, at=(0, 0, 0)))
        for name, roll in (("spread", 0), ("raised", 0.20), ("lowered", -0.20))
    ]
    pack = folder / "demo_skin"
    rig.write_model(
        folder / "adult.xml",
        f"{SPECIES}_adult",
        "A 10 m Quetzalcoatlus northropi for replay.",
        bones,
        look=rig.LAND | {"ground": None},
        frame=((0.65, 0, 0), 10),
        pack=pack.name,
        skins=json.loads((pack / "skin.json").read_text())["skins"],
        keys=stills,
        world=(
            rig.camera("glide", (11.32, -8.37, 6.34), (0.61, 0, 0), 25),
            rig.camera("wings", (1, 0, 16), (0.60, 0, 0), 24),
            rig.camera("portrait", (4.5, -3.4, 1.15), (2.28, 0, 0.45), 19),
        ),
    )
    rig.load(folder / "adult.xml")


def make(args):
    import export_skin

    if not args.size > 0 or args.texture < 1:
        raise ValueError("Texture sizes must be positive")
    folder = args.output.resolve()
    folder.mkdir(parents=True, exist_ok=True)
    if (folder / "animal.blend").exists() and not args.rebuild:
        raise FileExistsError("Use a new folder to keep the previous sculpt, or --rebuild to overwrite generated art.")
    model = rig.load(args.model)
    bodies = skeleton(model, folder, args.trace)
    textures = folder / "textures"
    saved = textures / "depths.json"
    depths = json.loads(saved.read_text()) if args.reuse_paint else {}
    meshes = {}
    for name, mesh in form.meshes():
        if not args.reuse_paint:
            depths[name] = float(paint.paint(textures, name, *mesh, args.size))
        meshes[name] = bind(name, mesh, bodies)
        print(f"{name}: {len(meshes[name][1]):,} triangles")
    saved.write_text(json.dumps(depths, indent=2) + "\n")
    np.savez(folder / "skin.npz", **{name + "_depth": depth for name, depth in depths.items()})
    blend(folder, meshes, depths)
    export_skin.export(folder / "demo_skin")
    light(folder / "demo_skin", folder / "training_skin", args.texture)
    display(folder, model, args.trace)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--model", type=Path, default=MODEL)
    parser.add_argument("--trace", type=Path, help="24 FPS flight audit .npz for Blender's recorded_motion")
    parser.add_argument("--size", type=float, default=1.0, help="Multiply all texture sizes, e.g. 0.25 for previews")
    parser.add_argument("--texture", type=int, default=640, help="Largest texture of the training pack")
    parser.add_argument("--rebuild", action="store_true", help="Allow replacing generated animal.blend")
    parser.add_argument("--reuse-paint", action="store_true", help="Keep existing textures when changing the rig")
    make(parser.parse_args())
