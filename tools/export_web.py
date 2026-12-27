"""Turn a finished animal into one small .glb file for the website.

    blender --background --python-exit-code 1 --python tools/export_web.py -- \
        tyrannosaurus_rex/tyrannosaurus_rex.blend build/tyrannosaurus_rex.glb

A Python environment with bpy works too: python tools/export_web.py FILE.blend FILE.glb. The tool never saves the .blend.

It takes every mesh in the "Skin" collection in its rest pose, with the same picture and shininess that export_skin.py
gives MuJoCo. In the .glb, one unit is one meter, Y is up, the animal faces +X, and the ground is at Y = 0.

It thins out the triangles of all meshes alike. Thin layers such as feathers can get holes from that: --keep MESH leaves
one of them as it is, and only the others get thinner.

Needs gltfpack 1.3. With Node.js installed: npm install --global gltfpack@1.3.0
"""

import argparse
import hashlib
import json
import shutil
import struct
import subprocess
import sys
import tempfile
from pathlib import Path

import bpy
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))  # Blender does not look for modules beside a script.
from export_skin import ExportError, find_meshes, find_rig, read_material, used_material

#: The tool stops if a file gets larger than this. With the defaults below, those of some animals do. The front page has a
#: table with options for them.
MAX_BYTES = 5_000_000
TRIANGLES, TEXTURE = 150_000, 4096
WEBP_QUALITY = 80


def thinner(share, copies):
    """Options of gltfpack for these meshes: keep this share of the triangles, but move the surface by at most 0.1% of
    its size.

    Open edges stay as they are, because another mesh may begin there, as that of the mouth does in the hide. Feathers
    are nearly all edge and could not get thinner that way. So with a coat among the meshes, the edges of all may move.
    """
    whole = all(copy.data.materials[0].use_backface_culling for copy in copies)
    return "-si", str(share), "-se", "0.001", *(("-slb",) if whole else ())


def leaves(mesh):
    """Whether a mesh is a heap of thin leaves such as feathers: most of its corners lie at open edges."""
    ends, used = np.empty(2 * len(mesh.edges), np.int32), np.empty(len(mesh.loops), np.int32)
    mesh.edges.foreach_get("vertices", ends)
    mesh.loops.foreach_get("edge_index", used)
    single = np.bincount(used, minlength=len(mesh.edges)) == 1
    return len(np.unique(ends.reshape(-1, 2)[single])) > len(mesh.vertices) / 2


def web_material(name, entry, image, width):
    """A material that every browser can draw: one picture or color, and one number for the shine."""
    material = bpy.data.materials.new(name)
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    shader.inputs["Roughness"].default_value = 1 - entry["shininess"]
    shader.inputs["Alpha"].default_value = entry["rgba"][3]
    if image is None:
        shader.inputs["Base Color"].default_value = (*entry["linear"], 1)
        return material
    if max(image.size) > width:
        image.scale(*(max(1, round(side * width / max(image.size))) for side in image.size))
    node = nodes.new("ShaderNodeTexImage")
    node.image = image
    links.new(node.outputs["Color"], shader.inputs["Base Color"])
    return material


def web_copies(width):
    """Copies of the meshes as they look at rest, in a scene of their own, centered on the ground."""
    rig, _ = find_rig()
    rig.data.pose_position = "REST"
    bpy.context.view_layer.update()
    depsgraph = bpy.context.evaluated_depsgraph_get()
    copies = []
    for source in find_meshes():
        evaluated = source.evaluated_get(depsgraph)
        mesh = bpy.data.meshes.new_from_object(evaluated)
        mesh.transform(source.matrix_world)
        original = used_material(evaluated, mesh)
        entry, image, uv_map = read_material(original, mesh)
        shader = original.node_tree.get_output_node("ALL").inputs["Surface"].links[0].from_node
        entry["linear"] = shader.inputs["Base Color"].default_value[:3]
        for layer in [layer.name for layer in mesh.uv_layers if layer.name != uv_map]:
            mesh.uv_layers.remove(mesh.uv_layers[layer])
        mesh.materials.clear()
        mesh.materials.append(web_material(f"web_{source.name}", entry, image, width))
        # Leaves are seen from both sides. Of other meshes the inside would only shine through at their rims.
        mesh.materials[0].use_backface_culling = not leaves(mesh)
        copies.append(bpy.data.objects.new(f"web_{source.name}", mesh))
    corners = []
    for copy in copies:
        points = np.empty(len(copy.data.vertices) * 3, np.float32)
        copy.data.vertices.foreach_get("co", points)
        corners += [points.reshape(-1, 3).min(0), points.reshape(-1, 3).max(0)]
    low, high = np.min(corners, 0), np.max(corners, 0)
    scene = bpy.data.scenes.new("web")
    for copy in copies:
        copy.location = -(low[0] + high[0]) / 2, -(low[1] + high[1]) / 2, -low[2]
        scene.collection.objects.link(copy)
    bpy.context.window.scene = scene
    count = sum(len(polygon.vertices) - 2 for copy in copies for polygon in copy.data.polygons)
    return count, dict(zip(("length", "width", "height"), (round(float(x), 3) for x in high - low), strict=True))


def save(path, **options):
    """Save the copies as a .glb file. options go to Blender's exporter."""
    options |= {"export_format": "GLB", "use_active_scene": True, "export_yup": True, "export_animations": False}
    bpy.ops.export_scene.gltf(filepath=str(path), **options)


def pack(packer, source, target, *options):
    subprocess.run([packer, "-i", source, "-o", target, *options], check=True)


def thin_others(names, triangles, packer, folder):
    """Thin out all meshes but these, so that together they have about this many triangles.

    gltfpack treats every mesh of a file alike. So the others make a detour through a file of their own.
    """
    copies = {copy.name.removeprefix("web_"): copy for copy in bpy.context.scene.objects}
    if unknown := set(names) - set(copies):
        raise ExportError(f"There is no mesh {', '.join(sorted(unknown))}. There are {', '.join(sorted(copies))}")
    count = {name: sum(len(polygon.vertices) - 2 for polygon in copy.data.polygons) for name, copy in copies.items()}
    kept = sum(count[name] for name in names)
    if kept >= triangles:
        raise ExportError(f"The meshes to keep have {kept:,} triangles already. Raise --triangles.")
    if set(names) == set(copies):
        return
    for name, copy in copies.items():
        copy.select_set(name not in names)
    raw, thin = folder / "others.glb", folder / "thin.glb"
    save(raw, use_selection=True, export_materials="NONE")
    share = min(1, (triangles - kept) / (sum(count.values()) - kept))
    others = [copy for name, copy in copies.items() if name not in names]
    pack(packer, raw, thin, *thinner(share, others), "-noq", "-kn", "-kv")
    bpy.ops.import_scene.gltf(filepath=str(thin))
    for found in bpy.context.selected_objects:
        copy = copies[found.name.removeprefix("web_").rsplit(".", 1)[0]]
        found.data.materials.clear()
        found.data.materials.append(copy.data.materials[0])
        copy.data = found.data
        bpy.data.objects.remove(found)


def export(blend, output, triangles, width, gltfpack, keep=()):
    packer = shutil.which(gltfpack)
    if packer is None:
        raise ExportError("gltfpack is missing. Install Node.js, then run: npm install --global gltfpack@1.3.0")
    with blend.open("rb") as file:
        if file.read(23) == b"version https://git-lfs":
            raise ExportError(f"{blend} is not here yet, only its Git LFS pointer. Run: git lfs pull")
    bpy.ops.wm.open_mainfile(filepath=str(blend.resolve()))
    before, size = web_copies(width)
    with tempfile.TemporaryDirectory() as folder:
        raw, packed = Path(folder) / "raw.glb", Path(folder) / "packed.glb"
        if keep:
            thin_others(keep, triangles, packer, Path(folder))
        save(raw, export_image_format="WEBP", export_image_quality=WEBP_QUALITY)
        # Thin out the triangles, unless that is done. Then compress what is left.
        options = thinner(1 if keep else min(1, triangles / before), bpy.context.scene.objects)
        pack(packer, raw, packed, *options, "-vp", "16", "-vt", "14", "-cc", "-ce", "ext")
        data = packed.read_bytes()
    if len(data) > MAX_BYTES:
        raise ExportError(f"The file has {len(data):,} bytes, more than {MAX_BYTES:,}. Lower --triangles or --texture.")
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(data)
    gltf = json.loads(data[20 : 20 + struct.unpack_from("<I", data, 12)[0]])
    faces = sum(gltf["accessors"][part["indices"]]["count"] for mesh in gltf["meshes"] for part in mesh["primitives"])
    print(f"Wrote {output}: {faces // 3:,} of {before:,} triangles. For the website:")
    facts = {"file": output.name, "size": len(data), "sha256": hashlib.sha256(data).hexdigest(), "meters": size}
    print(json.dumps(facts, indent=2))


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("blend", type=Path, help="The finished .blend")
    parser.add_argument("output", type=Path, help="The .glb to write")
    parser.add_argument("--triangles", type=int, default=TRIANGLES, help=f"Triangles to keep (default: {TRIANGLES:,})")
    parser.add_argument("--texture", type=int, default=TEXTURE, help=f"Widest picture in pixels (default: {TEXTURE})")
    parser.add_argument("--gltfpack", default="gltfpack", help="Path to gltfpack, if it is not on PATH")
    parser.add_argument(
        "--keep",
        action="append",
        default=[],
        metavar="MESH",
        help="A mesh that keeps all its triangles. Can be given more than once",
    )
    # Blender passes script arguments after "--".
    args = parser.parse_args(sys.argv[sys.argv.index("--") + 1 :] if "--" in sys.argv else None)
    try:
        export(args.blend, args.output, args.triangles, args.texture, args.gltfpack, args.keep)
    except ExportError as error:
        print(f"Error: {error}", file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
