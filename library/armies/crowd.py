"""Marching blocks of soldiers. `s.troops(...)` uses this; call it yourself for other shapes than blocks.

    c = Crowd(bpy.context.scene)
    c.deploy("French", 1500, "columns", files=10, groups=5, heading=pi)
    c.deploy("Math", 2500, "ring", groups=8, radius=60)

The origin is the middle of the first rank, or of the ring. heading is in radians from -Y. ground: a function of x, y.
A block is one object with one point for every man, and all share the same few poses: thousands cost nearly nothing."""

from collections import defaultdict
from math import ceil, cos, sin, tau
from random import Random

import bpy

from engine.anim import fcurves, object_in
from library.armies.soldiers import CYCLE, gait, soldier
from library.armies.vehicles import desk


def layout(count, shape, files, groups, spacing, gap, radius, travel):
    """Yield lateral, rearward, yaw delta, group, rank and file in local coordinates."""
    dx, dy = spacing
    if count < 1 or files < 1 or groups < 1:
        raise ValueError("positive count, files and groups required")
    if shape == "ring":
        # Size for the innermost rank on the last frame, when the ring is tightest.
        n = ceil(count / groups)
        minimum = n * dx / tau + travel
        if radius and radius < minimum:
            raise ValueError(f"Use radius >= {minimum:.2f} or more ranks")
        for i in range(count):
            j, k = divmod(i, n)
            angle = tau * k / min(n, count - j * n)
            r = (radius or minimum) + j * dy
            yield r * sin(angle), r * cos(angle), -angle, j, j, k
        return
    if shape not in ("blocks", "columns", "lines"):
        raise ValueError(shape)
    if shape == "lines":
        files = ceil(count / groups)
        groups = 1
    for i in range(count):
        row, q = divmod(i, files * groups)
        group, k = divmod(q, files)
        aisle = gap if shape == "columns" else gap * 0.66
        x = (q - (files * groups - 1) / 2) * dx + (group - (groups - 1) / 2) * aisle
        yield x, row * dy, 0, group, row, k


def pose_graph(collection, period):
    """Keep the pick on the GPU instancing path. Never realize the geometry."""
    group = bpy.data.node_groups.new("March • " + collection.name, "GeometryNodeTree")
    group.interface.new_socket(name="Ranks", in_out="INPUT", socket_type="NodeSocketGeometry")
    group.interface.new_socket(name="Troops", in_out="OUTPUT", socket_type="NodeSocketGeometry")

    def node(kind, x, y):
        n = group.nodes.new(kind)
        n.location = (x, y)
        return n

    link = group.links.new
    points = node("NodeGroupInput", -280, 620)
    out = node("NodeGroupOutput", 535, 375)
    bank = node("GeometryNodeCollectionInfo", -270, 395)
    bank.inputs["Collection"].default_value = collection
    bank.inputs["Separate Children"].default_value = True
    bank.inputs["Reset Children"].default_value = True
    instances = node("GeometryNodeInstanceOnPoints", 245, 375)
    instances.inputs["Pick Instance"].default_value = True
    link(points.outputs[0], instances.inputs["Points"])
    link(bank.outputs[0], instances.inputs["Instance"])
    link(instances.outputs["Instances"], out.inputs[0])

    def attr(name, x, y):
        n = node("GeometryNodeInputNamedAttribute", x, y)
        n.data_type = "FLOAT"
        n.inputs["Name"].default_value = name
        return n.outputs["Attribute"]

    clock = node("GeometryNodeInputSceneTime", -720, 105)
    add = node("ShaderNodeMath", -453, 114)
    add.operation = "ADD"
    link(clock.outputs["Frame"], add.inputs[0])
    link(attr("phase", -715, -46), add.inputs[1])
    mod = node("ShaderNodeMath", -215, 114)
    mod.operation = "FLOORED_MODULO"
    mod.inputs[1].default_value = period
    link(add.outputs[0], mod.inputs[0])
    link(mod.outputs[0], instances.inputs["Instance Index"])
    heading = node("ShaderNodeCombineXYZ", -110, -123)
    link(attr("heading", -414, -123), heading.inputs["Z"])
    link(heading.outputs[0], instances.inputs["Rotation"])
    return group


class Crowd:
    def __init__(self, scene):
        self.scene = scene
        self.banks = {}
        self.carriers = []

    def bank(self, army, motion, hero, standard, slope):
        key = army, motion, hero, standard, slope
        if key in self.banks:
            return self.banks[key]
        length = CYCLE[motion]
        label = f"{army} {motion} " + ("hero" if hero else "field") + (" colours" if standard else "")
        source = bpy.data.collections.new(label)
        for k in range(length):
            geo = soldier(army, hero, k / length, mode=motion, standard=standard, slope=slope)
            if motion == "write":
                desk(geo)
            geo.finish(f"{label} {k:02d}", source)
        self.banks[key] = pose_graph(source, length)
        return self.banks[key]

    def deploy(
        self,
        army,
        count,
        shape="blocks",
        *,
        origin=(0, 0, 0),
        heading=0,
        files=12,
        groups=3,
        spacing=(5.23, 4.91),
        gap=13,
        radius=None,
        seed=13,
        motion="march",
        ground=None,
        perfect=None,
        hero=False,
        standard=None,
        offset=0,
        slope=0,
    ):
        """hero and standard may each be a bool or predicate(group,rank,file)."""
        if perfect is None:
            perfect = army == "Math"
        gen = Random(seed)
        start, end = self.scene.frame_start, self.scene.frame_end
        period = CYCLE[motion]
        travel = 2 * gait(0, motion)[0] * (end - start) / period
        batches = defaultdict(list)
        for x, y, turn, group, rank, k in layout(count, shape, files, groups, spacing, gap, radius, travel):
            yaw = heading + turn
            if not perfect:
                x += gen.uniform(-0.135, 0.135)
                y += gen.uniform(-0.194, 0.194)
            X = origin[0] + x * cos(heading) - y * sin(heading)
            Y = origin[1] + x * sin(heading) + y * cos(heading)

            def pos(t):
                px, py = X + sin(yaw) * travel * t, Y - cos(yaw) * travel * t
                return px, py, origin[2] + (ground(px, py) if ground else 0)

            phase = (offset - start + (0 if perfect else gen.choice([-2, -1, -1, 0, 0, 0, 1, 1, 2]))) % period
            dye = 0 if perfect else gen.uniform(-0.103, 0.101)
            flags = tuple(bool(v(group, rank, k) if callable(v) else v) for v in (hero, standard))
            batches[flags].append((pos(0), pos(1), yaw, phase, dye))
        result = []
        for (detail, bearer), pts in batches.items():
            graph = self.bank(army, motion, detail, bearer, slope)
            label = f"{army} • {shape} • {len(pts)}"
            data = bpy.data.meshes.new(label)
            data.from_pydata([p[0] for p in pts], [], [])
            for j, name in enumerate(("heading", "phase", "dye"), 2):
                field = data.attributes.new(name, "FLOAT", "POINT")
                field.data.foreach_set("value", [p[j] for p in pts])
            ob = object_in(label, data)
            ob["army"] = army
            ob["soldiers"] = len(pts)
            ob["perfect"] = perfect
            ob["motion"] = motion
            ob["flag bearers"] = bearer
            ob["hero"] = detail
            if travel:
                ob.shape_key_add(name="Initial positions")
                dest = ob.shape_key_add(name="Advance")
                dest.data.foreach_set("co", [v for p in pts for v in p[1]])
                dest.value = 0
                dest.keyframe_insert("value", frame=start)
                dest.value = 1
                dest.keyframe_insert("value", frame=end)
                for fc in fcurves(data.shape_keys):
                    for key in fc.keyframe_points:
                        key.interpolation = "LINEAR"
            mod = ob.modifiers.new("Ranks", "NODES")
            mod.node_group = graph
            self.carriers.append(ob)
            result.append(ob)
        return result
