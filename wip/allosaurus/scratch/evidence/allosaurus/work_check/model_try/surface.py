"""Generate textured surface meshes in metres around a separately defined rigid plant.

Rings describe anatomical cross-sections. Surfaces overlap at mobile joints,
with cut ends buried under adjacent skin. Pigmentation is an artistic choice.
"""

import struct
import zlib
from math import cos, exp, pi, sin, sqrt
from pathlib import Path
from xml.etree.ElementTree import SubElement

TAU = 2 * pi


def unit(v):
    n = sqrt(sum(x * x for x in v))
    return tuple(x / n for x in v)


def cross(a, b):
    return a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]


def mix(a, b, t):
    return tuple(x + (y - x) * t for x, y in zip(a, b))


def write_hide(file):
    """Seamless fine-grain field above a countershaded, barred flank."""
    width, height = 512, 256
    pixels = bytearray()
    for row in range(height):
        pixels.append(0)  # PNG filter None
        theta = (1 - (row + 0.5) / height) * TAU
        h = sin(theta)
        for col in range(width):
            u = (col + 0.5) / width
            # Repeated longitudinal periods keep all texture joins continuous.
            mottling = sin(u * TAU * 9 + 2 * cos(theta * 4)) * 0.5 + cos(u * TAU * 21 + 4 * sin(theta * 3)) * 0.3
            wave = cos(TAU * 5 * u + 1.6 * sin(theta * 2) + 0.44 * sin(TAU * 3 * u)) + 0.26 * sin(
                TAU * 11 * u - 3 * theta
            )
            shade = max(0.0, min(1.0, (h + 0.49) / 1.24))
            base = mix((209, 178, 131), (114, 102, 70), shade)
            bar = max(0.0, min(1.0, (wave - 0.19) * 1.45)) * max(0.0, min(1.0, (h + 0.29 + 0.10 * mottling) * 1.55))
            scale = (col * 374761393 + row * 668265263) & 0xFFFFFFFF
            scale = ((scale ^ (scale >> 13)) * 1274126177) & 0xFFFFFFFF
            grain = ((scale >> 16) / 65535.0 - 0.5) * 11
            rgb = mix(base, (67, 64, 49), 0.68 * bar)
            pixels.extend(max(0, min(255, round(c + 4 * mottling + grain))) for c in rgb)

    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))

    header = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    file.write_bytes(
        b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) + chunk(b"IDAT", zlib.compress(pixels, 9)) + chunk(b"IEND", b"")
    )


def numbers(values):
    return " ".join(f"{v:.6g}" for v in values)


class Surface:
    def __init__(self, asset, directory, bodies):
        self.asset = asset
        self.origins = {}

        def record_origin(node, parent=(0, 0, 0)):
            pos = tuple(a + float(b) for a, b in zip(parent, node.get("pos", "0 0 0").split()))
            self.origins[node.get("name")] = pos
            for child in node.findall("body"):
                record_origin(child, pos)

        record_origin(bodies["pelvis"])
        texture_dir = directory / "textures"
        texture_dir.mkdir(exist_ok=True)
        write_hide(texture_dir / "hide.png")
        SubElement(asset, "texture", name="scale_field", type="2d", file="textures/hide.png")
        SubElement(asset, "material", name="dermis", texture="scale_field", specular=".12", shininess=".18")
        colors = {
            "fold": (0.35, 0.311, 0.222),
            "orbit": (0.37, 0.324, 0.225),
            "iris": (0.57, 0.403, 0.187),
            "pupil": (0.052, 0.046, 0.034),
            "nostril": (0.208, 0.168, 0.115),
            "sole": (0.47, 0.373, 0.266),
            "toe": (0.55, 0.462, 0.323),
            "claw": (0.302, 0.252, 0.181),
        }
        for name, c in colors.items():
            SubElement(
                asset,
                "material",
                name=name,
                rgba=" ".join(f"{v:.3f}" for v in (*c, 1)),
                specular=".16",
                shininess=".18",
            )

    def rings(self, body, name, sections, material="dermis", n=16, axial=False):
        """Loft elliptical rings normal to a centerline, or in the YZ plane."""
        vertices, tex, faces = [], [], []
        origin = self.origins[body.get("name")]
        for i, (x, y, z, w, r) in enumerate(sections):
            if axial:
                lateral, radial = (0, 1, 0), (0, 0, 1)
            else:
                a, b = sections[max(0, i - 1)], sections[min(len(sections) - 1, i + 1)]
                axis = unit(tuple(q - p for p, q in zip(a[:3], b[:3])))
                guide = (0, 1, 0) if abs(axis[1]) < 0.94 else (0, 0, 1)
                radial = unit(cross(axis, guide))
                lateral = unit(cross(radial, axis))
            for j in range(n):
                angle = TAU * j / n
                c, d = cos(angle), sin(angle)
                point = tuple(v + o + a * c * w + b * d * r for v, o, a, b in zip((x, y, z), origin, lateral, radial))
                vertices.extend(point)
                tex.extend((point[0] / 2.65 + 0.41, 0.475 + 0.09 * (point[2] - 1.8) + 0.028 * d))
                if i:
                    k = (j + 1) % n
                    a, b = (i - 1) * n, i * n
                    faces.extend((a + j, a + k, b + j, a + k, b + k, b + j))
        for j in range(1, n - 1):
            a = (len(sections) - 1) * n
            faces.extend((0, j + 1, j, a, a + j, a + j + 1))
        skin = SubElement(
            self.asset,
            "skin",
            name=name,
            material=material,
            group="2",
            vertex=numbers(vertices),
            face=numbers(faces),
            texcoord=numbers(tex),
        )
        count = len(vertices) // 3
        SubElement(
            skin,
            "bone",
            body=body.get("name"),
            bindpos=numbers(origin),
            bindquat="1 0 0 0",
            vertid=numbers(range(count)),
            vertweight=numbers([1] * count),
        )

    def oval(self, body, name, material, pos, size, **attrs):
        SubElement(
            body,
            "geom",
            name=name,
            type="ellipsoid",
            material=material,
            pos=" ".join(str(i) for i in pos),
            size=" ".join(str(i) for i in size),
            **{"class": "hide"},
            **attrs,
        )


def smooth_skin(s, name, rows, bones, n, axial=False):
    """Linear-blend skin in the home frame; gives turning joints a continuous hide."""
    vertices, faces, tex = [], [], []
    bindings = {bone: [] for bone in bones}
    for i, (center, w, r, weights) in enumerate(rows):
        if axial:
            lateral, dorsal = (0, 1, 0), (0, 0, 1)
        else:
            a, b = rows[max(0, i - 1)][0], rows[min(len(rows) - 1, i + 1)][0]
            axis = unit(tuple(q - p for p, q in zip(a, b)))
            dorsal = unit(cross(axis, (0, 1, 0)))
            lateral = unit(cross(dorsal, axis))
        for j in range(n):
            c, d = cos(TAU * j / n), sin(TAU * j / n)
            point = tuple(v + c * w * side + d * r * up for v, side, up in zip(center, lateral, dorsal))
            if axial and center[0] > 2.255:
                # The antorbital depression and paired lacrimal bosses are
                # sculpted in the head surface. The median skull roof remains low.
                x = center[0] - 2.245
                crest = 0.105 * exp(-(((x - 0.195) / 0.060) ** 2)) * exp(-(((d - 0.70) / 0.12) ** 2))
                muzzle = exp(-(((x - 0.325) / 0.075) ** 2)) * exp(-(((d - 0.25) / 0.35) ** 2))
                point = (point[0], point[1] * (1 - 0.08 * muzzle), point[2] + crest)
            k = i * n + j
            vertices.extend(point)
            for bone, weight in weights.items():
                if weight:
                    bindings[bone].append((k, weight))
            if axial:
                # Duplicate-free UV mapping wraps at the lower flank. Use
                # continuous dorsal height to avoid a texture seam on the skin.
                tex.extend((point[0] / 2.65 + 0.41, 0.50 + 0.245 * d))
            else:
                blend = max(0.0, min(1.0, (point[2] - 1.26) / 0.56))
                ground = bones["pelvis"][2]
                u = point[0] / 2.65 + 0.41 - 0.14 * (1 - blend) * (ground - point[2])
                v = 0.52 + 0.055 * d + blend * (0.43 * (point[2] - ground - 0.09) - 0.02 - 0.055 * d)
                tex.extend((u, v))
            if i:
                nxt = (j + 1) % n
                a = (i - 1) * n + j
                b = (i - 1) * n + nxt
                faces.extend((a, b, k, b, i * n + nxt, k))
    for j in range(1, n - 1):
        a = (len(rows) - 1) * n
        faces.extend((0, j + 1, j, a, a + j, a + j + 1))

    skin = SubElement(
        s.asset,
        "skin",
        name=name,
        material="dermis",
        group="2",
        vertex=numbers(vertices),
        face=numbers(faces),
        texcoord=numbers(tex),
    )
    for bone, items in bindings.items():
        if items:
            SubElement(
                skin,
                "bone",
                body=bone,
                bindpos=numbers(bones[bone]),
                bindquat="1 0 0 0",
                vertid=numbers(i for i, _ in items),
                vertweight=numbers(w for _, w in items),
            )


def axial_surface(s, bodies):
    # [x, half-width, belly z, back z] relative to the hip. The weighted
    # surface spans both passive caudal joints and the arched cervical series.
    stations = [
        (-4.929, 0.004, -0.034, -0.026),
        (-4.88, 0.018, -0.063, -0.004),
        (-4.8, 0.022, -0.073, -0.001),
        (-4.6, 0.029, -0.09, 0.001),
        (-4.3, 0.035, -0.113, 0.006),
        (-4, 0.042, -0.143, 0.005),
        (-3.65, 0.051, -0.168, 0.008),
        (-3.3, 0.061, -0.185, 0.013),
        (-2.95, 0.076, -0.205, 0.021),
        (-2.6, 0.097, -0.232, 0.058),
        (-2.25, 0.117, -0.245, 0.097),
        (-1.9, 0.129, -0.247, 0.143),
        (-1.55, 0.14, -0.246, 0.192),
        (-1.25, 0.151, -0.247, 0.225),
        (-1.1, 0.156, -0.277, 0.244),
        (-0.95, 0.163, -0.308, 0.269),
        (-0.8, 0.17, -0.353, 0.297),
        (-0.64, 0.178, -0.415, 0.323),
        (-0.52, 0.185, -0.474, 0.337),
        (-0.4, 0.193, -0.546, 0.349),
        (-0.29, 0.206, -0.596, 0.364),
        (-0.14, 0.231, -0.619, 0.374),
        (0, 0.25, -0.642, 0.383),
        (0.14, 0.258, -0.668, 0.378),
        (0.28, 0.267, -0.696, 0.388),
        (0.4, 0.28, -0.707, 0.379),
        (0.52, 0.295, -0.663, 0.376),
        (0.64, 0.307, -0.625, 0.365),
        (0.76, 0.312, -0.6, 0.335),
        (0.88, 0.31, -0.574, 0.313),
        (1, 0.301, -0.54, 0.286),
        (1.12, 0.285, -0.498, 0.259),
        (1.24, 0.261, -0.451, 0.254),
        (1.33, 0.24, -0.405, 0.252),
        (1.42, 0.214, -0.336, 0.262),
        (1.497, 0.19, -0.242, 0.279),
        (1.55, 0.186, -0.214, 0.295),
        (1.6, 0.179, -0.187, 0.313),
        (1.68, 0.169, -0.143, 0.361),
        (1.76, 0.158, -0.099, 0.428),
        (1.84, 0.148, -0.054, 0.483),
        (1.92, 0.141, -0.001, 0.523),
        (2, 0.138, 0.063, 0.547),
        (2.07, 0.136, 0.108, 0.561),
        (2.14, 0.136, 0.127, 0.567),
        (2.21, 0.135, 0.138, 0.561),
        (2.262, 0.157, 0.139, 0.562),
        (2.3, 0.154, 0.124, 0.559),
        (2.34, 0.149, 0.108, 0.52),
        (2.38, 0.141, 0.102, 0.51),
        (2.43, 0.126, 0.102, 0.503),
        (2.48, 0.105, 0.104, 0.499),
        (2.54, 0.092, 0.121, 0.493),
        (2.6, 0.088, 0.145, 0.487),
        (2.66, 0.086, 0.158, 0.48),
        (2.72, 0.08, 0.163, 0.466),
        (2.77, 0.072, 0.169, 0.447),
        (2.81, 0.061, 0.176, 0.429),
        (2.84, 0.052, 0.195, 0.407),
        (2.86, 0.04, 0.21, 0.377),
        (2.877, 0.006, 0.257, 0.317),
    ]
    hip_z = float(bodies["pelvis"].get("pos").split()[2])
    origins = {"pelvis": (0, 0, hip_z), "tail_base": (-0.29, 0, hip_z + 0.095), "tail_distal": (-1.787, 0, hip_z - 0.018)}

    def transition(x, mid, span):
        t = max(0.0, min(1.0, 0.5 + (x - mid) / span))
        return t * t * (3 - 2 * t)

    rows = []
    for x, w, low, high in stations:
        base = transition(x, -1.787, 0.40)
        trunk = transition(x, -0.29, 0.40)
        weights = {"pelvis": trunk, "tail_base": base - trunk, "tail_distal": 1 - base}
        rows.append(((x, 0, hip_z + (low + high) * 0.5), w, (high - low) * 0.5, weights))
    smooth_skin(s, "axial_hide", rows, origins, 32, axial=True)


def skull_surface(s, head):
    # The upper jaw is narrow rostrally and deeper under the orbit. Two separate
    # lacrimal crests rise anterior to the eye; the closed lip seam follows the
    # maxillary rim. Three-dimensional nostrils and lids sit on the outer skin.
    for side, sign in (("l", 1), ("r", -1)):
        # Surface landmarks sampled on the fleshed maxilla and dentary. A thin
        # tapering commissure separates the lips along the ventral third.
        def line(name, points, material):
            s.rings(
                head,
                side + "_" + name,
                [(x, y * sign, z, a, b) for x, y, z, a, b in points],
                material,
                n=10,
                axial=True,
            )

        s.oval(head, side + "_eyelid", "orbit", (0.151, 0.099 * sign, 0.047), (0.027, 0.010, 0.022))
        s.oval(head, side + "_eye", "iris", (0.150, 0.101 * sign, 0.049), (0.017, 0.011, 0.014))
        s.oval(head, side + "_pupil", "pupil", (0.150, 0.109 * sign, 0.049), (0.006, 0.004, 0.006))
        s.oval(head, side + "_naris", "nostril", (0.591, 0.056 * sign, -0.053), (0.014, 0.006, 0.0065), euler="0 -.52 0")
        s.oval(head, side + "_ear", "fold", (-0.027, 0.127 * sign, -0.045), (0.011, 0.006, 0.008))
        line(
            "gape",
            [
                (0.241, 0.104, -0.143, 0.001, 0.001),
                (0.254, 0.092, -0.136, 0.003, 0.0035),
                (0.299, 0.085, -0.135, 0.003, 0.0035),
                (0.373, 0.081, -0.158, 0.003, 0.0035),
                (0.448, 0.077, -0.172, 0.003, 0.0035),
                (0.518, 0.068, -0.166, 0.003, 0.0035),
                (0.578, 0.053, -0.162, 0.003, 0.0035),
                (0.634, 0.016, -0.165, 0.001, 0.001),
            ],
            "fold",
        )


def limb_surface(s, bodies):
    for prefix, sign in (("l", 1), ("r", -1)):

        def loft(node, part, sections, mat="dermis", n=16):
            points = [(a, b * sign, c, d, e) for a, b, c, d, e in sections]
            s.rings(node, prefix + "_" + part, points, mat, n=n)

        thigh, shin, mt, foot = [bodies[prefix + "_" + p] for p in ("thigh", "shin", "metatarsus", "foot")]
        # A continuous, skinned leg rounds the forward knee and raised ankle.
        # Each blend is limited to the immediate joint region.
        origins = {}
        base = (0, 0, float(bodies["pelvis"].get("pos").split()[2]))
        for node in (thigh, shin, mt):
            base = tuple(a + float(b) for a, b in zip(base, node.get("pos").split()))
            origins[node.get("name")] = base
        origins["pelvis"] = (0, 0, float(bodies["pelvis"].get("pos").split()[2]))
        tb, sb, mb = [node.get("name") for node in (thigh, shin, mt)]
        rows = []

        def section(bone, data):
            for x, y, z, w, r, weights in data:
                origin = origins[bone]
                center = (origin[0] + x, origin[1] + y * sign, origin[2] + z)
                rows.append((center, w, r, weights))

        section(
            tb,
            [
                (-0.02, -0.03, 0.21, 0.09, 0.15, {"pelvis": 0.88, tb: 0.12}),
                (-0.02, 0.01, 0.11, 0.14, 0.24, {"pelvis": 0.66, tb: 0.34}),
                (-0.009, 0.04, -0.004, 0.16, 0.282, {"pelvis": 0.42, tb: 0.58}),
                (0.022, 0.047, -0.081, 0.166, 0.284, {"pelvis": 0.16, tb: 0.84}),
                (0.054, 0.053, -0.158, 0.168, 0.28, {tb: 1}),
                (0.118, 0.063, -0.312, 0.157, 0.24, {tb: 1}),
                (0.181, 0.072, -0.466, 0.13, 0.182, {tb: 1}),
            ],
        )
        section(
            sb,
            [
                (0.004, 0.006, -0.002, 0.108, 0.13, {tb: 0.42, sb: 0.58}),
                (-0.06, 0.006, -0.069, 0.11, 0.15, {tb: 0.12, sb: 0.88}),
                (-0.128, 0.006, -0.142, 0.11, 0.158, {sb: 1}),
                (-0.179, 0.005, -0.24, 0.102, 0.144, {sb: 1}),
                (-0.204, 0.005, -0.31, 0.089, 0.12, {sb: 1}),
                (-0.226, 0.004, -0.382, 0.077, 0.095, {sb: 1}),
                (-0.248, 0.003, -0.454, 0.069, 0.076, {sb: 1}),
                (-0.275, 0.002, -0.523, 0.069, 0.07, {sb: 1}),
                (-0.306, 0.001, -0.588, 0.081, 0.074, {sb: 0.97, mb: 0.03}),
            ],
        )
        section(
            mb,
            [
                (-0.009, 0.003, -0.002, 0.101, 0.085, {sb: 0.45, mb: 0.55}),
                (0.009, 0.004, -0.091, 0.086, 0.072, {sb: 0.10, mb: 0.90}),
                (0.031, 0.004, -0.18, 0.078, 0.061, {mb: 1}),
                (0.049, 0.003, -0.27, 0.093, 0.058, {mb: 1}),
                (0.065, -0.001, -0.36, 0.121, 0.062, {mb: 1}),
            ],
        )
        smooth_skin(s, prefix + "_hindlimb_hide", rows, origins, 22)
        # Medial pedal digit I arises above the main rays, directed caudomedially.
        loft(
            mt,
            "hallux_hide",
            [
                (0.0515, -0.082, -0.2437, 0.026, 0.028),
                (0.0286, -0.112, -0.273, 0.022, 0.024),
                (0.0123, -0.125, -0.3, 0.018, 0.02),
                (-0.004, -0.138, -0.327, 0.018, 0.02),
            ],
            "toe",
            12,
        )
        loft(
            mt,
            "hallux_claw",
            [
                (0.0002, -0.134, -0.3192, 0.014, 0.017),
                (-0.006, -0.1433, -0.343, 0.013, 0.017),
                (-0.0136, -0.1517, -0.3684, 0.008, 0.011),
                (-0.028, -0.159, -0.3903, 0.002, 0.002),
            ],
            "claw",
            12,
        )
        s.oval(foot, prefix + "_plantar_hide", "sole", (-0.020, 0.064 * sign, -0.035), (0.064, 0.071, 0.040))
        for digit, digit_rows, claw_rows in [
            (
                2,
                [
                    (-0.005, -0.072, 0.0045, 0.0432, 0.0645),
                    (0.0515, -0.087, -0.0207, 0.0248, 0.0522),
                    (0.108, -0.102, -0.036, 0.0275, 0.038),
                    (0.1455, -0.112, -0.0402, 0.0248, 0.0328),
                    (0.183, -0.122, -0.0415, 0.0295, 0.0325),
                    (0.195, -0.1251, -0.041, 0.0183, 0.0183),
                ],
                [
                    (0.1853, -0.1226, -0.041, 0.0162, 0.0183),
                    (0.212, -0.1298, -0.04, 0.0153, 0.0183),
                    (0.2468, -0.1391, -0.049, 0.0106, 0.013),
                    (0.2781, -0.1474, -0.061, 0.0059, 0.0071),
                    (0.299, -0.153, -0.071, 0.002, 0.002),
                ],
            ),
            (
                3,
                [
                    (0, 0, -0.004, 0.0418, 0.056),
                    (0.0575, 0, -0.0237, 0.0288, 0.0493),
                    (0.115, 0, -0.0335, 0.032, 0.0405),
                    (0.16, 0.0025, -0.0377, 0.0288, 0.0353),
                    (0.205, 0.005, -0.039, 0.0335, 0.035),
                    (0.2375, 0.0085, -0.0427, 0.027, 0.0302),
                    (0.27, 0.012, -0.0435, 0.03, 0.0305),
                    (0.282, 0.0138, -0.044, 0.0186, 0.0186),
                ],
                [
                    (0.2723, 0.0124, -0.044, 0.0165, 0.0186),
                    (0.299, 0.0165, -0.043, 0.0156, 0.0186),
                    (0.3338, 0.0219, -0.052, 0.0108, 0.0132),
                    (0.3651, 0.0268, -0.064, 0.006, 0.0072),
                    (0.386, 0.03, -0.07, 0.002, 0.002),
                ],
            ),
            (
                4,
                [
                    (-0.006, 0.07, 0.005, 0.0396, 0.065),
                    (0.0265, 0.0825, -0.0185, 0.027, 0.0545),
                    (0.059, 0.095, -0.032, 0.03, 0.042),
                    (0.085, 0.105, -0.037, 0.027, 0.036),
                    (0.111, 0.115, -0.039, 0.0315, 0.035),
                    (0.131, 0.1225, -0.0427, 0.027, 0.0302),
                    (0.151, 0.13, -0.0435, 0.03, 0.0305),
                    (0.167, 0.1365, -0.0462, 0.0252, 0.0267),
                    (0.183, 0.143, -0.046, 0.028, 0.028),
                    (0.195, 0.1461, -0.045, 0.0174, 0.0174),
                ],
                [
                    (0.1847, 0.1436, -0.045, 0.0154, 0.0174),
                    (0.2037, 0.1507, -0.044, 0.0146, 0.0174),
                    (0.2287, 0.16, -0.053, 0.0101, 0.0123),
                    (0.2511, 0.1684, -0.065, 0.0056, 0.0067),
                    (0.266, 0.174, -0.07, 0.002, 0.002),
                ],
            ),
        ]:
            loft(foot, f"digit_{digit}", digit_rows, "toe", 14)
            loft(foot, f"ungual_{digit}", claw_rows, "claw", 12)
        arm = bodies["pelvis"]
        loft(
            arm,
            "brachium",
            [
                (1.33, 0.15, -0.225, 0.05, 0.07),
                (1.31, 0.193, -0.281, 0.062, 0.089),
                (1.254, 0.208, -0.315, 0.061, 0.086),
                (1.197, 0.223, -0.347, 0.053, 0.072),
                (1.139, 0.239, -0.377, 0.049, 0.061),
                (1.081, 0.257, -0.409, 0.052, 0.062),
            ],
            n=16,
        )
        loft(
            arm,
            "antebrachium",
            [
                (1.08, 0.257, -0.412, 0.052, 0.062),
                (1.109, 0.252, -0.467, 0.049, 0.062),
                (1.136, 0.246, -0.522, 0.043, 0.057),
                (1.164, 0.241, -0.578, 0.041, 0.05),
                (1.191, 0.236, -0.633, 0.039, 0.048),
            ],
            n=14,
        )
        loft(
            arm,
            "manus",
            [
                (1.191, 0.235, -0.633, 0.034, 0.044),
                (1.2027, 0.235, -0.6812, 0.028, 0.055),
                (1.2143, 0.235, -0.7293, 0.028, 0.06),
            ],
            "toe",
            14,
        )
        # Medially-facing palms. Short, robust manual I bears the strongest claw.
        for digit, finger_rows, claw_rows in [
            (
                1,
                [
                    (1.2168, 0.235, -0.6627, 0.0252, 0.0306),
                    (1.238, 0.235, -0.687, 0.028, 0.034),
                    (1.305, 0.206, -0.784, 0.022, 0.026),
                ],
                [
                    (1.305, 0.206, -0.784, 0.0115, 0.0333),
                    (1.3238, 0.1787, -0.7972, 0.0106, 0.028),
                    (1.3405, 0.144, -0.8155, 0.0085, 0.0182),
                    (1.35, 0.1068, -0.837, 0.0051, 0.0095),
                    (1.353, 0.082, -0.852, 0.002, 0.002),
                ],
            ),
            (
                2,
                [
                    (1.2064, 0.235, -0.7001, 0.0261, 0.0279),
                    (1.219, 0.235, -0.755, 0.029, 0.031),
                    (1.243, 0.215, -0.845, 0.022, 0.025),
                    (1.263, 0.174, -0.92, 0.02, 0.023),
                ],
                [
                    (1.263, 0.174, -0.92, 0.0095, 0.0271),
                    (1.2718, 0.1502, -0.9281, 0.0088, 0.0228),
                    (1.2775, 0.12, -0.9395, 0.007, 0.0148),
                    (1.2769, 0.0876, -0.9533, 0.0042, 0.0077),
                    (1.274, 0.066, -0.963, 0.002, 0.002),
                ],
            ),
            (
                3,
                [
                    (1.1883, 0.235, -0.6952, 0.0162, 0.018),
                    (1.186, 0.235, -0.746, 0.018, 0.02),
                    (1.189, 0.225, -0.791, 0.014, 0.016),
                    (1.19, 0.211, -0.824, 0.012, 0.014),
                    (1.192, 0.183, -0.86, 0.011, 0.013),
                ],
                [
                    (1.192, 0.183, -0.86, 0.0068, 0.0171),
                    (1.1967, 0.1658, -0.8645, 0.0063, 0.0144),
                    (1.1988, 0.144, -0.8711, 0.005, 0.0094),
                    (1.1964, 0.1206, -0.8792, 0.003, 0.0049),
                    (1.193, 0.105, -0.885, 0.002, 0.002),
                ],
            ),
        ]:
            loft(arm, f"finger_{digit}", finger_rows, "toe", 10)
            loft(arm, f"hand_claw_{digit}", claw_rows, "claw", 10)


def add_surface(asset, bodies, directory: Path):
    s = Surface(asset, directory, bodies)
    axial_surface(s, bodies)
    skull_surface(s, bodies["head"])
    limb_surface(s, bodies)
