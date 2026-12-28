"""Do two .blend files hold the same? same_blend.py OLD.blend NEW.blend

Compares every mesh with its attributes, normals and bone weights, every picture, material, action, object, camera, lamp,
world, collection and the settings of the scene. Prints what differs, or that nothing does.
"""

import hashlib
import sys

import bpy
import numpy as np

#: What says nothing about the content, or changes each time.
SKIP = {"rna_type", "users", "session_uid", "library", "is_evaluated", "original", "is_updated", "is_updated_data", "tag",
        "filepath", "filepath_raw", "select", "is_dirty", "bindcode", "warning_propagation", "pixels"}  # fmt: skip


def plain(struct, deeper=()):
    """All plain properties of a struct: numbers, words, flags. deeper names parts to look into as well."""
    out = {}
    for prop in struct.bl_rna.properties:
        name = prop.identifier
        if name in SKIP:
            continue
        try:
            value = getattr(struct, name)
        except Exception:
            continue
        if prop.type in ("BOOLEAN", "INT", "FLOAT", "STRING", "ENUM"):
            if getattr(prop, "is_array", False):
                value = np.array(value, float).round(6).ravel().tolist()
            elif isinstance(value, float):
                value = round(value, 6)
            elif isinstance(value, set):
                value = sorted(value)
            out[name] = value
        elif prop.type == "POINTER" and isinstance(value, bpy.types.ID):
            out[name] = f"<{value.name}>"
        elif name in deeper and value is not None:
            out[name] = plain(value) if prop.type == "POINTER" else [plain(item) for item in value]
    return out


def numbers(items, name, width, kind=np.float32):
    out = np.empty(len(items) * width, kind)
    items.foreach_get(name, out)
    return out


WIDTH = {"FLOAT": ("value", 1), "INT": ("value", 1), "BOOLEAN": ("value", 1), "INT8": ("value", 1),
         "FLOAT_VECTOR": ("vector", 3), "FLOAT2": ("vector", 2), "FLOAT_COLOR": ("color", 4), "BYTE_COLOR": ("color", 4),
         "INT32_2D": ("value", 2), "INT16_2D": ("value", 2), "QUATERNION": ("value", 4)}  # fmt: skip


def tree(nodes, links):
    out = {}
    for node in nodes:
        out[f"node {node.name}"] = plain(node, ("color_ramp", "mapping")) | {"kind": node.bl_idname}
        if ramp := getattr(node, "color_ramp", None):
            out[f"ramp {node.name}"] = [(round(e.position, 6), [round(c, 6) for c in e.color]) for e in ramp.elements]
        for socket in node.inputs:
            value = getattr(socket, "default_value", None)
            if value is not None and not isinstance(value, (str, bpy.types.ID)):
                value = np.array(value, float).round(6).ravel().tolist() if hasattr(value, "__len__") else round(float(value), 6)
            out[f"input {node.name} {socket.identifier}"] = str(value)
    out["links"] = sorted(
        (link.from_node.name, link.from_socket.identifier, link.to_node.name, link.to_socket.identifier) for link in links
    )
    return out


def facts(path):
    bpy.ops.wm.open_mainfile(filepath=path)
    out = {}
    for mesh in bpy.data.meshes:
        key = f"mesh {mesh.name}"
        out[key] = {"materials": [m and m.name for m in mesh.materials], "active uv": mesh.uv_layers.active and mesh.uv_layers.active.name}
        out[f"{key} vertices"] = numbers(mesh.vertices, "co", 3)
        out[f"{key} corners"] = numbers(mesh.loops, "vertex_index", 1, np.int32)
        out[f"{key} faces"] = numbers(mesh.polygons, "loop_start", 1, np.int32)
        out[f"{key} normals"] = numbers(mesh.corner_normals, "vector", 3)
        for layer in mesh.attributes:
            if layer.name.startswith("."):
                continue
            field, width = WIDTH[layer.data_type]
            out[f"{key} attribute {layer.name} {layer.domain} {layer.data_type}"] = numbers(layer.data, field, width)
    for obj in bpy.data.objects:
        key = f"object {obj.name}"
        out[key] = plain(obj) | {"collections": sorted(c.name for c in obj.users_collection), "own": sorted(map(str, obj.items()))}
        out[f"{key} place"] = np.array(obj.matrix_world)
        out[f"{key} constraints"] = [plain(c) for c in obj.constraints]
        out[f"{key} modifiers"] = [plain(m) for m in obj.modifiers]
        if obj.type == "MESH" and obj.vertex_groups:
            rows = (x for v in obj.data.vertices for g in v.groups for x in (v.index, g.group, g.weight))
            out[f"{key} groups"] = [g.name for g in obj.vertex_groups]
            out[f"{key} weights"] = np.fromiter(rows, np.float32)
        if obj.type == "ARMATURE":
            for bone in obj.data.bones:
                out[f"{key} bone {bone.name}"] = plain(bone, ("color",)) | {"own": sorted(map(str, bone.items()))}
            for bone in obj.pose.bones:
                out[f"{key} pose {bone.name}"] = plain(bone) | {"own": sorted(map(str, bone.items()))}
                out[f"{key} pose {bone.name} constraints"] = [
                    plain(c) | {"bone": getattr(c, "subtarget", None)} for c in bone.constraints
                ]
            for group in obj.data.collections_all:
                out[f"{key} bones {group.name}"] = plain(group) | {"bones": sorted(b.name for b in group.bones)}
    for image in bpy.data.images:
        packed = image.packed_file
        out[f"image {image.name}"] = plain(image) | {
            "space": image.colorspace_settings.name, "own": sorted(map(str, image.items())),
            "data": hashlib.sha1(packed.data).hexdigest() if packed else None,
        }  # fmt: skip
    for kind in ("materials", "worlds", "node_groups", "lights"):
        for item in getattr(bpy.data, kind):
            out[f"{kind} {item.name}"] = plain(item) | {"own": sorted(map(str, item.items()))}
            nodes = item if kind == "node_groups" else item.node_tree
            if nodes:
                for name, value in tree(nodes.nodes, nodes.links).items():
                    out[f"{kind} {item.name} {name}"] = value
    for camera in bpy.data.cameras:
        out[f"camera {camera.name}"] = plain(camera, ("dof",))
    for action in bpy.data.actions:
        for layer in action.layers:
            for strip in layer.strips:
                for bag in strip.channelbags:
                    for curve in bag.fcurves:
                        key = f"action {action.name} {curve.data_path} {curve.array_index}"
                        out[key] = numbers(curve.keyframe_points, "co", 2)
    for scene in bpy.data.scenes:
        out[f"scene {scene.name}"] = plain(scene, ("render", "cycles", "view_settings", "display_settings", "eevee"))
        out[f"markers {scene.name}"] = sorted((m.frame, m.name) for m in scene.timeline_markers)

        def layers(layer):
            return {layer.name: [layer.exclude, layer.hide_viewport, [layers(c) for c in layer.children]]}

        out[f"layers {scene.name}"] = [layers(view.layer_collection) for view in scene.view_layers]
    for kind in ("objects", "armatures", "meshes", "materials", "worlds", "scenes", "cameras", "lights", "collections"):
        for item in getattr(bpy.data, kind):
            made = getattr(item, "animation_data", None)
            if not made:
                continue
            out[f"moved {kind} {item.name}"] = [
                made.action and made.action.name,
                [(track.name, track.mute, [(s.name, s.action and s.action.name, s.frame_start, s.frame_end) for s in track.strips])
                 for track in made.nla_tracks],
            ]  # fmt: skip
            for curve in made.drivers:
                driver = curve.driver
                out[f"driver {kind} {item.name} {curve.data_path} {curve.array_index}"] = plain(driver) | {
                    v.name: [v.type] + [plain(target) for target in v.targets] for v in driver.variables
                }
    for collection in bpy.data.collections:
        out[f"collection {collection.name}"] = plain(collection)
    return out


def main(old, new):
    a, b = facts(old), facts(new)
    differs = [f"only in the old file: {key}" for key in a if key not in b]
    differs += [f"only in the new file: {key}" for key in b if key not in a]
    for key in a:
        if key not in b:
            continue
        x, y = a[key], b[key]
        if isinstance(x, np.ndarray):
            if x.shape != y.shape:
                differs.append(f"{key}: {x.shape} and {y.shape}")
            elif not np.array_equal(x, y):
                far = np.abs(x.astype(float) - y.astype(float))
                differs.append(f"{key}: {(far > 0).sum():,} of {far.size:,} numbers differ, by at most {far.max():.3g}")
        elif x != y:
            if isinstance(x, dict):
                x, y = ({k: v for k, v in s.items() if s.get(k) != t.get(k)} for s, t in ((x, y), (y, x)))
            differs.append(f"{key}: {str(x)[:300]}  ->  {str(y)[:300]}")
    print(f"\n{len(a):,} things in the old file, {len(b):,} in the new one")
    print("\n".join(differs[:60]) if differs else "THE SAME FILE CONTENT")
    if len(differs) > 60:
        print(f"... and {len(differs) - 60} more")
    return bool(differs)


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
