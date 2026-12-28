"""Rebuild the anatomical MJCF and its PNG hide texture in SI units.

Run `python environments/allosaurus_fragilis/scripts/build_anatomy.py` from
the repository root. Asset generation uses the Python standard library.
"""

from pathlib import Path
from typing import TYPE_CHECKING
from xml.etree import ElementTree as ET

if TYPE_CHECKING or __package__:
    from .surface import add_surface
else:  # Allow a direct, standard-library-only invocation.
    from surface import add_surface

ASSETS = Path(__file__).resolve().parents[1] / "anatomical" / "assets"
MODEL_NAME = "allosaurus_fragilis_anatomical.xml"

# Local neutral joint-to-joint vectors. Medial offsets take each foot slightly
# inside its hip. Pitch is about +Y on both sides and roll is about +X.
FEMUR = (0.2633, 0.072, -0.6124)
TIBIA = (-0.3324, -0.002, -0.6581)
METATARSUS = (0.071, 0, -0.3584)
HIP_Z = 1.7033
# Every leg servo saturates at its torque limit after this much position
# error: kp = limit / SERVO_SATURATION_RAD.  A 1229 kg animal standing 1.7 m
# tall tips over on a stiffness of about mgh = 19 kN.m/rad, so a softer servo
# lets the zero-action statue fall (kp = limit / 0.17 rad at the MTP tips backward as a rigid body); see configs/plant_versions.toml note 28.
SERVO_SATURATION_RAD = 0.1


def vec(values):
    return " ".join(f"{value:.6g}" for value in values)


def mirror(v, side):
    return v[0], v[1] * side, v[2]


def body(parent, name, pos, mass, center, inertia):
    node = ET.SubElement(parent, "body", name=name, pos=vec(pos))
    ET.SubElement(node, "inertial", mass=str(mass), pos=vec(center), diaginertia=vec(inertia))
    return node


def hidden_collision(node, name, kind="ellipsoid", **shape):
    return ET.SubElement(node, "geom", name=name, type=kind, **{"class": "collision"}, **shape)


def make_legs(pelvis, actuator, sensors, bodies):
    for prefix, sign in (("l", 1), ("r", -1)):
        femur, tibia, mt = [mirror(p, sign) for p in (FEMUR, TIBIA, METATARSUS)]
        thigh = body(
            pelvis, f"{prefix}_thigh", (0, 0.12 * sign, 0), 78.9, mirror((0.0967, 0.0543, -0.252), sign), (2.7227, 3.7218, 1.985)
        )
        shin = body(thigh, f"{prefix}_shin", femur, 27.5, mirror((-0.1534, 0.0037, -0.2445), sign), (1.0064, 1.2043, 0.3363))
        metatarsus = body(
            shin, f"{prefix}_metatarsus", tibia, 7.5, mirror((0.0289, 0.0025, -0.1739), sign), (0.1063, 0.1043, 0.032)
        )
        foot = body(metatarsus, f"{prefix}_foot", mt, 4.1, mirror((0.0901, -0.0108, -0.024), sign), (0.0314, 0.0397, 0.0639))
        for node in (thigh, shin, metatarsus, foot):
            bodies[node.get("name")] = node
        # kv is critical damping of kp on the joint's own diagonal of the
        # free-root mass matrix at the home keyframe (58.763, 61.739, 16.581, 2.383, 0.555 kg m2): 2 sqrt(kp I), rounded to three figures.
        for name, node, axis, bounds, damping, armature, limit, kv in [
            ("hip_roll", thigh, "1 0 0", (-0.20, 0.42) if sign > 0 else (-0.42, 0.20), 110, 2.4, 6700, 3970),
            ("hip_pitch", thigh, "0 1 0", (-1.04, 1.1), 100, 3.5, 8800, 4660),
            ("knee", shin, "0 1 0", (-0.79, 1.48), 80, 2.5, 7800, 2270),
            ("ankle", metatarsus, "0 1 0", (-1.40, 0.57), 48, 1.3, 6000, 756),
            ("mtp", foot, "0 1 0", (-0.46, 1.55), 18, 0.48, 2800, 249),
        ]:
            full = f"{prefix}_{name}"
            ET.SubElement(
                node,
                "joint",
                name=full,
                type="hinge",
                axis=axis,
                range=vec(bounds),
                damping=str(damping),
                armature=str(armature),
            )
            ET.SubElement(
                actuator,
                "position",
                name=full,
                joint=full,
                kp=vec((limit / SERVO_SATURATION_RAD,)),
                kv=str(kv),
                ctrlrange=vec(bounds),
                forcerange=vec((-limit, limit)),
            )
        hidden_collision(
            thigh,
            f"{prefix}_thigh_collision",
            "capsule",
            fromto=vec((0.03922, 0.011 * sign, -0.09125, 0.2241, 0.061 * sign, -0.5201)),
            size=".125",
        )
        hidden_collision(
            shin,
            f"{prefix}_shin_collision",
            "capsule",
            fromto=vec((-0.05005, 0 * sign, -0.09851, -0.2823, -0.002 * sign, -0.5596)),
            size=".068",
        )
        hidden_collision(
            metatarsus,
            f"{prefix}_mt_collision",
            "capsule",
            fromto=vec((0.007767, 0 * sign, -0.04026, 0.05906, 0 * sign, -0.292)),
            size=".055",
        )
        # The metatarsophalangeal pad and the plantar surfaces of digits II,
        # III and IV all touch the floor. The medially placed hallux is clear.
        # The pads collide with the ground, never with another part of the animal.
        ET.SubElement(
            foot,
            "geom",
            name=f"{prefix}_pad",
            type="ellipsoid",
            pos=vec((-0.020, 0.064 * sign, -0.035)),
            size=".064 .071 .040",
            **{"class": "pad"},
        )
        for digit, start, end, radius in [
            (2, (0.108, -0.102), (0.197, -0.126), 0.029),
            (3, (0.115, 0.0), (0.287, 0.014), 0.035),
            (4, (0.059, 0.095), (0.170, 0.138), 0.030),
        ]:
            z = -0.075 + radius
            ET.SubElement(
                foot,
                "geom",
                name=f"{prefix}_pad_d{digit}",
                type="capsule",
                fromto=vec((start[0], start[1] * sign, z, end[0], end[1] * sign, z)),
                size=vec((radius,)),
                **{"class": "pad"},
            )
            ET.SubElement(
                foot,
                "site",
                name=f"{prefix}_toe_d{digit}",
                pos=vec((end[0], end[1] * sign, -0.075)),
                size=".004",
                group="4",
            )
        ET.SubElement(
            metatarsus, "site", name=f"{prefix}_hallux", pos=vec((-0.02476, -0.156 * sign, -0.3824)), size=".004", group="4"
        )
        ET.SubElement(
            foot,
            "site",
            name=f"{prefix}_foot",
            pos=".17 0 -.07",
            size=".236 .18 .085",
            type="box",
            group="4",
            rgba="0 0 0 0",
        )
    for prefix in ("r", "l"):
        ET.SubElement(sensors, "touch", name=f"{prefix}_foot_touch", site=f"{prefix}_foot")


def make_model():
    root = ET.Element("mujoco", model="allosaurus_fragilis_anatomical")
    ET.SubElement(root, "compiler", angle="radian", autolimits="true")
    ET.SubElement(root, "option", timestep=".002", gravity="0 0 -9.81", integrator="implicitfast", cone="elliptic")
    ET.SubElement(root, "statistic", center="-.54 0 1.38", extent="4.45")
    default = ET.SubElement(root, "default")
    ET.SubElement(default, "geom", friction="1.10 .006 .0005", condim="3", solref=".012 1", solimp=".92 .99 .002")
    for name, attrs in [
        ("collision", dict(contype="2", conaffinity="1", group="3", rgba=".7 .3 .1 1")),
        ("pad", dict(contype="2", conaffinity="1", group="3", rgba=".6 .2 .1 1")),
        ("hide", dict(contype="0", conaffinity="0", group="1", mass="0")),
    ]:
        ET.SubElement(ET.SubElement(default, "default", {"class": name}), "geom", **attrs)
    visual = ET.SubElement(root, "visual")
    ET.SubElement(visual, "global", azimuth="93", elevation="-7", offwidth="1280", offheight="800")
    ET.SubElement(visual, "headlight", ambient=".34 .34 .34", diffuse=".40 .40 .40", specular=".07 .07 .07")
    ET.SubElement(visual, "quality", shadowsize="2048", offsamples="4")
    asset = ET.SubElement(root, "asset")
    ET.SubElement(
        asset,
        "texture",
        type="skybox",
        builtin="gradient",
        rgb1=".69 .75 .75",
        rgb2=".85 .86 .79",
        width="128",
        height="768",
    )
    ET.SubElement(
        asset,
        "texture",
        name="ground_texture",
        type="2d",
        builtin="checker",
        width="64",
        height="64",
        rgb1=".44 .46 .41",
        rgb2=".48 .50 .45",
    )
    ET.SubElement(
        asset,
        "material",
        name="ground_mat",
        texture="ground_texture",
        texuniform="true",
        texrepeat="1 1",
        specular=".08",
        shininess=".08",
    )
    world = ET.SubElement(root, "worldbody")
    ET.SubElement(
        world,
        "light",
        name="sun",
        directional="true",
        pos="-2 -4 6",
        dir=".34 .45 -.84",
        diffuse=".80 .73 .62",
        specular=".18 .16 .12",
    )
    ET.SubElement(
        world,
        "light",
        name="skyfill",
        directional="true",
        pos="2 5 5",
        dir="-.3 -.5 -.75",
        diffuse=".32 .38 .42",
        castshadow="false",
    )
    ET.SubElement(
        world, "geom", name="floor", type="plane", size="0 0 .1", material="ground_mat", contype="1", conaffinity="2"
    )
    # The scene has no mocap body: the walking course is measured from the
    # spawn along its heading (base_env.py), not toward a placed target.
    # All segment masses are reconstruction choices. Inertias are explicit so
    # changes to the artist's surface cannot change the contact or mass model.
    pelvis = body(world, "pelvis", (0, 0, HIP_Z), 508.6, (0.5836, -0.0001, -0.1175), (45.2057, 154.473, 128.926))
    ET.SubElement(pelvis, "freejoint", name="root")
    hidden_collision(pelvis, "thorax_collision", pos=".80 0 -.13", size=".70 .29 .45")
    hidden_collision(pelvis, "pelvic_collision", pos="0 0 -.13", size=".42 .24 .48")
    ET.SubElement(pelvis, "site", name="imu", size=".012", group="4")
    neck = body(pelvis, "neck", (1.495, 0, 0.088), 85.4, (0.3365, 0, 0.1018), (3.007, 6.1207, 4.2389))
    head = body(neck, "head", (0.75, 0, 0.323), 42.4, (0.2103, 0, -0.096), (0.6856, 1.6242, 1.2793))
    hidden_collision(head, "head_collision", pos=".31 0 -.10", size=".31 .09 .17")
    ET.SubElement(head, "site", name="head_tip", pos=".632 0 -.124", size=".01", group="4")
    tail = body(pelvis, "tail_base", (-0.29, 0, 0.095), 259.6, (-0.5832, 0, -0.14), (10.1696, 54.786, 48.5668))
    ET.SubElement(
        tail,
        "joint",
        name="tail_base_yaw",
        axis="0 0 1",
        range="-.16 .16",
        stiffness="10900",
        damping="555",
        armature="4",
    )
    tip = body(tail, "tail_distal", (-1.497, 0, -0.113), 96.8, (-0.8267, 0, -0.055), (0.8793, 46.4982, 46.1475))
    ET.SubElement(
        tip,
        "joint",
        name="tail_distal_yaw",
        axis="0 0 1",
        range="-.25 .25",
        stiffness="3630",
        damping="254",
        armature="1.1",
    )
    hidden_collision(tail, "tail_collision", "capsule", fromto="-.10 0 -.15 -1.45 0 -.14", size=".12")
    hidden_collision(tip, "tail_distal_collision", "capsule", fromto="0 0 -.03 -3.05 0 -.02", size=".03")
    ET.SubElement(tip, "site", name="tail_tip", pos="-3.142 0 -.012", size=".012", group="4")
    bodies = {b.get("name"): b for b in (pelvis, neck, head, tail, tip)}
    actuators = ET.SubElement(root, "actuator")
    sensors = ET.SubElement(root, "sensor")
    ET.SubElement(sensors, "gyro", name="pelvis_gyro", site="imu")
    ET.SubElement(sensors, "accelerometer", name="pelvis_accel", site="imu")
    ET.SubElement(sensors, "framequat", name="pelvis_orientation", objtype="site", objname="imu")
    make_legs(pelvis, actuators, sensors, bodies)
    # Symmetric static inverse dynamics at the home pose, sharing the vertical
    # reaction force equally at the projected whole-animal centre of mass.
    left_hold = (-351.743, 380.848, -1030.29, 893.964, 471.01)
    # Gravity preload: each servo's home target sits hold / kp past the home
    # pose, so action zero commands the holding torque at the keyframe.
    limits = (6700, 8800, 7800, 6000, 2800)
    left_target = tuple(hold * SERVO_SATURATION_RAD / limit for hold, limit in zip(left_hold, limits))
    home_ctrl = (*left_target, -left_target[0], *left_target[1:])
    ET.SubElement(
        ET.SubElement(root, "keyframe"),
        "key",
        name="home",
        qpos=vec([0, 0, HIP_Z, 1, 0, 0, 0] + [0] * 12),
        ctrl=vec(home_ctrl),
    )
    return root, asset, bodies


def write(assets: Path = ASSETS):
    root, asset, bodies = make_model()
    add_surface(asset, bodies, assets)
    ET.indent(root)
    (assets / MODEL_NAME).write_bytes(ET.tostring(root, encoding="utf-8", xml_declaration=True) + b"\n")


if __name__ == "__main__":
    write()
