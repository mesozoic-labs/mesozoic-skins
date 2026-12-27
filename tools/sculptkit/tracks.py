"""The prints that the recorded walk leaves in the ground of the .blend.

The stage has the prints of the animal at rest and of the steps that brought it there. When it walks on, the ground
takes a new one wherever a foot comes down. The rig says in its own property "way" how far the walk has come, and a
modifier on the ground shows the prints up to there. In any other animation the way has to be NOWHERE, and there is
none.
"""

from typing import NamedTuple

import bpy
import numpy as np

#: The way while nothing walks, in meters. It lies before every print.
NOWHERE = -99.0
#: A foot has landed when it moves less than SLIP while the animal goes on by GOES. The ground gives way over the GOES
#: before that. Both are parts of the height at rest of the bone without a parent.
GOES, SLIP = 1 / 10, 1 / 400


class Step(NamedTuple):
    """A foot comes to stand on the ground. Its print is that of the foot at rest, moved and turned."""

    way: float  #: How far the animal has come by then, in meters.
    foot: str
    shift: np.ndarray  #: How far the print lies from the one at rest, x and y in meters.
    turn: float  #: How far it is turned to the left around the foot's bone, in radians.
    bone: np.ndarray  #: Where this bone lies at rest, x and y in meters.


def _way(meta, table):
    """How far the walk has come in each frame, the way of one loop, and the height at rest of the bone that shows them.

    The way is the x of the bone without a parent. That is right for an animal that walks straight ahead, even if it
    sways. One that turns would need the length of its path.
    """
    root = meta["parents"].index(-1)
    x = table["motion_pos"][:, root, 0]
    return x, x[-1] - x[0] + (x[1] - x[0] + x[-1] - x[-2]) / 2, table["body_pos"][root, 2]


def landings(meta, table, feet):
    """The steps of the recorded walk in their order. The first ones are from before it begins: the last of each foot.

    feet are the bones that lie in a print as they lie at rest, such as those of the toes.
    """
    (x, loop, high), steps = _way(meta, table), []
    wait = max(round(GOES * high / loop * len(x)), 1)
    for foot in feet:
        i = meta["bodies"].index(foot)
        place, (w, _, _, z) = table["motion_pos"][:, i, :2] - table["body_pos"][i, :2], table["motion_quat"][:, i].T
        later = np.vstack([place, place + (loop, 0)])[wait : wait + len(x)]
        stays = np.linalg.norm(later - place, axis=1) < SLIP * high
        turn = 2 * np.arctan(np.roll(z / w, -wait))
        bone, lands = table["body_pos"][i, :2], np.flatnonzero(stays & ~np.roll(stays, 1))
        made = [Step(x[k], foot, later[k], turn[k], bone) for k in lands]
        if not made:
            raise ValueError(f"{foot} never comes to stand on the ground")
        steps += [made[-1]._replace(way=made[-1].way - loop, shift=made[-1].shift - (loop, 0)), *made]
    return sorted(steps, key=lambda step: step.way)


def tread(ground, armature, meta, table, feet, press, before=None, yields=None):
    """Let the ground take the prints of the walk. Call this before build.finish(), which adds the animations.

    ground is an object at the origin with a mesh that is fine enough for a print wherever the walk goes. feet are as in
    landings(). press(x, y, z, step) gets places of the ground, in meters, and a Step. It returns how high the ground
    lies there after that step, and how damp it is, from 0 to 1, which only counts if the mesh has an attribute "wet".

    before(places, steps) gets where the points of the ground lie at rest, x, y and z in each row, and all Steps. It
    returns where they lie in the walk before anything steps on them. So the ground can be level there, and have more
    points where the feet come down. yields is how far the animal goes, in meters, while the ground gives way to a foot.
    """
    data, steps, count = ground.data, landings(meta, table, feet), len(ground.data.vertices)
    rest, wet, damps = np.empty(3 * count), np.ones(count), "wet" in data.attributes
    data.vertices.foreach_get("co", rest)
    if damps:
        data.attributes["wet"].data.foreach_get("value", wet)
    places = rest.reshape(-1, 3).copy()
    if before:
        places = before(places, steps)
        moves = (places.ravel() - rest).astype(np.float32)
        data.attributes.new("moves", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", moves)
    x, y, z = places.T
    # Each layer has one change at most for every place: when it comes, how far the ground rises and how damp it gets.
    layers, used = [], np.zeros(count, int)
    for step in steps:
        high, damp = press(x, y, z, step)
        change = np.column_stack([np.full(count, step.way), high - z, np.maximum(damp - wet, 0)])
        hit = np.flatnonzero((np.abs(change[:, 1]) > 1e-4) | (change[:, 2] > 0.01))
        for i in range(used[hit].max(initial=-1) + 1):
            if i == len(layers):
                layers.append(np.zeros((count, 3), np.float32))
            here = hit[used[hit] == i]
            layers[i][here] = change[here]
        used[hit] += 1
        z[hit], wet[hit] = z[hit] + change[hit, 1], wet[hit] + change[hit, 2]
    for i, rows in enumerate(layers):
        data.attributes.new(f"print_{i}", "FLOAT_VECTOR", "POINT").data.foreach_set("vector", rows.ravel())
    armature["way"] = NOWHERE
    armature.id_properties_ui("way").update(
        description="How far the walk has come, in meters. The ground shows the prints up to there"
    )
    tree = _nodes(len(layers), GOES * _way(meta, table)[2] if yields is None else yields, damps, bool(before))
    ground.modifiers.new("prints", "NODES").node_group = tree
    driver = tree.nodes["way"].outputs[0].driver_add("default_value").driver
    driver.type = "SUM"  # Of one number. This needs no script, which Blender may forbid.
    source = driver.variables.new().targets[0]
    source.id, source.data_path = armature, '["way"]'


def key_way(meta, table):
    """Write the way into the two animations of build_starter.animate(). Blender does not reset a property that an
    animation says nothing about. So any further one, made with build_starter.key_poses(), needs a key of its own."""
    for name, way in (("recorded_motion", _way(meta, table)[0]), ("range_of_motion", [NOWHERE])):
        action = bpy.data.actions[name]
        curve = action.layers[0].strips[0].channelbag(action.slots[0]).fcurves.new('["way"]')
        curve.keyframe_points.add(len(way))
        curve.keyframe_points.foreach_set("co", np.column_stack([1 + np.arange(len(way)), way]).ravel())
        for key in curve.keyframe_points:
            key.interpolation = "LINEAR"
        curve.update()


def _nodes(layers, yields, damps, moves):
    """Raise, lower and wet the ground by what each step does to it, once the way has come far enough."""
    tree = bpy.data.node_groups.new("prints", "GeometryNodeTree")
    for side in ("INPUT", "OUTPUT"):
        tree.interface.new_socket("Geometry", in_out=side, socket_type="NodeSocketGeometry")

    def node(kind, *values, **settings):
        made = tree.nodes.new(kind)
        made.location = 180 * len(tree.nodes), 0
        for name, value in settings.items():
            setattr(made, name, value)
        for socket, value in zip(made.inputs, values):
            if isinstance(value, bpy.types.NodeSocket):
                tree.links.new(value, socket)
            elif value is not None:
                socket.default_value = value
        return made.outputs

    ground, way, up = node("NodeGroupInput")[0], node("ShaderNodeValue", name="way", label="way")[0], 0.0
    wet = node("GeometryNodeInputNamedAttribute", "wet")[0] if damps else None
    for i in range(layers):
        stored = node("GeometryNodeInputNamedAttribute", f"print_{i}", data_type="FLOAT_VECTOR")[0]
        lands, rises, wets = node("ShaderNodeSeparateXYZ", stored)
        past = node("ShaderNodeMath", way, lands, operation="SUBTRACT")[0]
        done = node("ShaderNodeMapRange", past, -yields, 0.0, interpolation_type="SMOOTHSTEP")[0]
        up = node("ShaderNodeMath", done, rises, up, operation="MULTIPLY_ADD")[0]
        if damps:
            wet = node("ShaderNodeMath", done, wets, wet, operation="MULTIPLY_ADD")[0]
    if damps:
        ground = node("GeometryNodeStoreNamedAttribute", ground, None, "wet", wet)[0]
    offset = node("ShaderNodeCombineXYZ", 0.0, 0.0, up)[0]
    if moves:
        walks = node("ShaderNodeMath", way, NOWHERE / 2, operation="GREATER_THAN")[0]
        moved = node("GeometryNodeInputNamedAttribute", "moves", data_type="FLOAT_VECTOR")[0]
        offset = node("ShaderNodeVectorMath", moved, walks, offset, operation="MULTIPLY_ADD")[0]
    node("NodeGroupOutput", node("GeometryNodeSetPosition", ground, None, None, offset)[0])
    return tree
