"""The open sea in Blender: light that comes down through the water, the blue in which far things sink, lamps beside the
camera, and soft skin that light soaks into. Lengths are in meters.

The water swallows red first. That is worked out in the compositor, never in the materials, so the skin that gets
exported has its own colors. For ground, plants and stones there is `studio`.
"""

import bpy
import numpy as np
from mathutils import Vector

from . import atlas, studio, tones


def _linear(color):
    return *tones.linear(np.asarray(color, float) / 255), 1.0


def water(colors, brightness):
    """The sea as background and as light: bright above, dark below. colors are those of the water when one looks up,
    level and down, as sRGB from 0 to 255, and their light is multiplied by brightness."""
    world = bpy.data.worlds.new("water")
    bpy.context.scene.world = world
    nodes, links = world.node_tree.nodes, world.node_tree.links
    way, split, ramp = (nodes.new(f"ShaderNode{n}") for n in ("TexCoord", "SeparateXYZ", "ValToRGB"))
    links.new(way.outputs["Generated"], split.inputs[0])
    half = nodes.new("ShaderNodeMapRange")
    half.inputs["From Min"].default_value = -1
    links.new(split.outputs["Z"], half.inputs["Value"])
    links.new(half.outputs[0], ramp.inputs[0])
    up, level, down = colors
    stops = ramp.color_ramp.elements
    ramp.color_ramp.interpolation = "B_SPLINE"
    stops[0].color, stops[1].color = _linear(down), _linear(up)
    for place, color in ((0.36, down), (0.5, level), (0.80, up)):
        stops.new(place).color = _linear(color)
    links.new(ramp.outputs["Color"], nodes["Background"].inputs["Color"])
    nodes["Background"].inputs["Strength"].default_value = brightness
    return world


def haze(lost, reach):
    """Let the water between camera and animal swallow light and put its own color in the place. Call it after water().

    lost is the share of red, green and blue light that is lost on every meter. What is farther away than reach looks as
    if it were at that distance. The studio's hazy() does the same in the materials of a stage on land.
    """
    scene = bpy.context.scene
    near = scene.view_layers[0]
    near.use_pass_mist = True
    mist = scene.world.mist_settings
    mist.start, mist.depth, mist.falloff = 0.0, reach, "LINEAR"
    # The same view without the animal says which blue lies behind each pixel.
    behind = scene.view_layers.get("water") or scene.view_layers.new("water")
    behind.samples, behind.use_solid = 1, False
    tree = bpy.data.node_groups.new("water", "CompositorNodeTree")
    tree.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
    scene.compositing_node_group, nodes, links = tree, tree.nodes, tree.links
    front, back = nodes.new("CompositorNodeRLayers"), nodes.new("CompositorNodeRLayers")
    front.layer, back.layer = near.name, behind.name
    left = nodes.new("CompositorNodeCombineColor")
    for name, share in zip(("Red", "Green", "Blue"), lost):
        power = nodes.new("ShaderNodeMath")
        power.operation, power.inputs[0].default_value = "POWER", (1 - share) ** reach
        links.new(front.outputs["Mist"], power.inputs[1])
        links.new(power.outputs[0], left.inputs[name])

    def join(kind, a, b):
        node = nodes.new("ShaderNodeVectorMath")
        node.operation = kind
        for socket, value in zip(node.inputs, (a, b)):
            links.new(value, socket) if hasattr(value, "links") else setattr(socket, "default_value", value)
        return node.outputs[0]

    kept = join("MULTIPLY", front.outputs["Image"], left.outputs[0])
    veil = join("MULTIPLY", back.outputs["Image"], join("SUBTRACT", (1, 1, 1), left.outputs[0]))
    links.new(join("ADD", kept, veil), nodes.new("NodeGroupOutput").inputs[0])


def snow(v, f, way, copies, color, glow):
    """Marine snow, which stands still while the animal swims through it: the cloud of swimming.snow(), several times in
    a row.

    way is that of one loop, and copies says in which places the cloud stands, counted in ways of a loop from the
    animal: so many that they fill what the cameras see. The flakes shine by themselves with this share of their color.
    The lamps do not reach all of them, and the others would pass the animal as dark specks.
    """
    cloud = atlas.make_mesh("snow", v, f, studio.stage()).data
    cloud.materials.append(studio.plain_material("snow", color, 0.9, specular=0.0))
    shader = cloud.materials[0].node_tree.get_output_node("ALL").inputs["Surface"].links[0].from_node
    shader.inputs["Emission Color"].default_value, shader.inputs["Emission Strength"].default_value = (*color, 1), glow
    cloud.materials[0].cycles.emission_sampling = "NONE"
    for i in copies:
        if i:  # The first one stands there already.
            studio.put(cloud, (i * way, 0, 0))


class Lamps:
    """The lamps of a research vehicle that carries a camera.

    eyes is the object of the animal's eyes. Such large lamps would be mirrored in them as white discs and bars, so they
    leave the eyes out, and glint() lights nothing else. away is how far from what they light the lamps stand at most.
    All their distances and sizes go with it, and the brightness stays the same. Half as far as the farthest camera is a
    good choice.
    """

    def __init__(self, eyes, away):
        self.eyes, self.away, self.made = eyes, away, []

    def _light(self, lamp, eyes):
        """Let a lamp light only the eyes, and nothing stands in its way, or let it light everything but them."""
        name = "only the eyes" if eyes else "all but the eyes"
        group = bpy.data.collections.get(name)
        if group is None:
            group = bpy.data.collections.new(name)
            group.objects.link(self.eyes)
            group.collection_objects[0].light_linking.link_state = "INCLUDE" if eyes else "EXCLUDE"
        lamp.light_linking.receiver_collection = group
        if eyes:
            lamp.light_linking.blocker_collection = group

    def _put(self, lamp, target, way, away):
        """Let a lamp shine on the target from this way, so many meters from it."""
        lamp.location, lamp.rotation_euler = Vector(target) + way * away, way.to_track_quat("Z", "Y").to_euler()
        studio.stage().objects.link(lamp)
        self.made.append(lamp)
        return lamp

    def _round(self, name, size, color, energy, target, way, away):
        lamp = bpy.data.objects.new(name, bpy.data.lights.new(name, "AREA"))
        lamp.data.shape, lamp.data.size, lamp.data.color, lamp.data.energy = "DISK", size, color, energy
        return self._put(lamp, target, way, away)

    def beside(self, target, distance, azimuth, elevation, power, aside, above, fill, color):
        """The main lamp and a weaker one on the other side, aimed at a point that the camera sees from this distance,
        azimuth and elevation, as in studio.camera().

        power 1 is a clear light. aside and above say where the main lamp stands, to the side of the camera and above it
        in degrees, and fill the same for the other one. color is red, green and blue light from 0 to 1.
        """
        away = float(np.clip(distance, 0.4 * self.away, self.away))
        for name, side, up, size, share, light in (
            ("key", aside, above, 0.55, 1.0, color),
            ("fill", *fill, 0.9, 0.34, (0.95, 1.01 * color[1], 1.08 * color[2])),
        ):
            way = studio.toward(np.clip(elevation + up, -60, 75), azimuth + side)
            lamp = self._round(name, size * away / 4, light, 14.0 * share * power * away**2, target, way, away)
            self._light(lamp, False)

    def torch(self, target, away, azimuth, elevation, wide, strength, color):
        """A narrow lamp that lights one place with a soft edge, so many meters away from it. Its beam is wide degrees
        wide. With strength 1 it is as bright there as the main lamp."""
        lamp = bpy.data.objects.new("torch", bpy.data.lights.new("torch", "SPOT"))
        self._light(lamp, False)
        lamp.data.spot_size, lamp.data.spot_blend = np.deg2rad(wide), 1.0
        lamp.data.shadow_soft_size = 0.15 * self.away / 4
        # A spot lamp of so many watts is as bright from this distance as the lamps above.
        lamp.data.energy, lamp.data.color = 14.0 * 4 * strength * away**2, color
        return self._put(lamp, target, studio.toward(elevation, azimuth), away)

    def glint(self, camera, eye, facing):
        """A small lamp for the eye on the side of the camera. The front of the eye mirrors it into the camera at the
        place that faces this way.

        Seen from the edge an eye gets none, and neither does one farther from the camera than 2.25 times away, where
        the other lamps do not reach it: it would glow in the dark.
        """
        way, scale = Vector(camera) - eye, self.away / 4
        seen = way.normalized()
        if facing.dot(seen) > 0.2 and way.length < 2.25 * self.away:
            mirrored = 2 * facing.dot(seen) * facing - seen
            energy = 5.0 * scale**2
            lamp = self._round("glint", 0.17 * scale, (0.95, 0.98, 1.0), energy, eye, mirrored, 0.4 * self.away)
            self._light(lamp, True)

    def belong(self, camera, number, last):
        """Let all these lamps travel with the anchor of the camera and shine only while it is the active one. Its
        cameras are numbered from 0 to last."""
        scene, place, camera["lamps"] = bpy.context.scene, studio.stage(), number
        group = bpy.data.collections.new(camera.name.replace("camera", "lamps", 1))
        place.children.link(group)
        for lamp in sorted(self.made, key=lambda lamp: lamp.name):
            place.objects.unlink(lamp)
            group.objects.link(lamp)
            lamp.parent = camera.parent
            for hidden in ("hide_render", "hide_viewport"):
                driver = lamp.driver_add(hidden).driver
                active = driver.variables.new()
                active.name, seen = "active", active.targets[0]
                seen.id_type, seen.id, seen.data_path = "SCENE", scene, 'camera["lamps"]'
                # With a camera that somebody adds, the lamps of the last one shine.
                seen.use_fallback_value, seen.fallback_value = True, last
                # The frame is in there so that a switch shows in the viewport with the next one.
                driver.expression = f"active != {number} + 0 * frame"


def give(made, name, values):
    """Numbers or vectors for every vertex of a mesh, for its material to read."""
    kind, field = ("FLOAT", "value") if values.ndim == 1 else ("FLOAT_VECTOR", "vector")
    made.data.attributes.new(name, kind, "POINT").data.foreach_set(field, values.astype(np.float32).ravel())


def _attribute(nodes, name, spot):
    node = nodes.new("ShaderNodeAttribute")
    node.attribute_name, node.location = name, spot
    return node


def soft_skin(name, color, relief, depth, flesh, rims, net, rough=(0.70, 0.60), specular=0.04, shine=(0.03, 0.08)):
    """The material of a skin without scales, painted with atlas.bake(). It is studio.skin_material() with two things
    more. The finest net of creases, too fine for the images, runs over it, and thin rims let light through, which comes
    out redder than it went in.

    flesh says how much light is scattered in it and how far red, green and blue light reach, and rims how far they
    reach in a thin rim. net says how far apart the creases of the net are and how deep.

    Its mesh needs three things for every vertex, see give(): "flesh", how much light is scattered there, "thin", from 0
    to 1 in a thin rim, and "rest", its place on the sculpture, so that the net moves with the skin.
    """
    material = studio.skin_material(
        name, color, relief, depth, rough=rough, specular=specular, flesh=flesh[0], bleed=tuple(flesh[1:]), shine=shine
    )
    nodes, links = material.node_tree.nodes, material.node_tree.links
    shader = nodes["Principled BSDF"]
    rest = _attribute(nodes, "rest", (-1100, -600))
    bent = nodes.new("ShaderNodeTexNoise")
    bent.location = (-1100, -800)
    apart, high = net
    bent.inputs["Scale"].default_value, bent.inputs["Detail"].default_value = 0.35 / apart, 1.0
    links.new(rest.outputs["Vector"], bent.inputs["Vector"])
    moved = nodes.new("ShaderNodeMix")
    moved.data_type, moved.blend_type, moved.location = "RGBA", "LINEAR_LIGHT", (-900, -650)
    moved.inputs["Factor"].default_value = 0.9 * apart
    links.new(rest.outputs["Vector"], moved.inputs["A"])
    links.new(bent.outputs["Color"], moved.inputs["B"])
    cells = nodes.new("ShaderNodeTexVoronoi")
    cells.feature, cells.location = "DISTANCE_TO_EDGE", (-700, -650)
    cells.inputs["Scale"].default_value = 1 / apart
    links.new(moved.outputs["Result"], cells.inputs["Vector"])
    soft = nodes.new("ShaderNodeMapRange")
    soft.interpolation_type, soft.location = "SMOOTHSTEP", (-500, -650)
    soft.inputs["From Max"].default_value = 0.28
    links.new(cells.outputs["Distance"], soft.inputs["Value"])
    bump = nodes.new("ShaderNodeBump")
    bump.location = (-300, -500)
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.6, high
    links.new(soft.outputs[0], bump.inputs["Height"])
    folds = shader.inputs["Normal"].links[0].from_node
    links.new(folds.outputs[0], bump.inputs["Normal"])
    links.new(bump.outputs[0], shader.inputs["Normal"])
    links.new(_attribute(nodes, "flesh", (-700, -900)).outputs["Fac"], shader.inputs["Subsurface Weight"])
    reach = nodes.new("ShaderNodeMix")
    reach.data_type, reach.location = "VECTOR", (-300, -800)
    links.new(_attribute(nodes, "thin", (-700, -1100)).outputs["Fac"], reach.inputs["Factor"])
    reach.inputs["A"].default_value = flesh[1:]
    reach.inputs["B"].default_value = rims
    links.new(reach.outputs["Result"], shader.inputs["Subsurface Radius"])
    return material
