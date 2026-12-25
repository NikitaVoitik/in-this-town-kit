"""Lamps of a shot. The mood of the whole picture (sky, haze, colour) is in look.py."""

from math import cos, sin

import bpy
from mathutils import Vector as V

from .anim import R, aim, object_in
from .project import asset

# sky: which painted sky of sets.blend; sun: colour, power, direction; fill: colour, power; world: colour, strength
SUNS = {
    "afternoon": dict(
        sky="morning",
        sun=((1, 0.66, 0.33), 7.2, (-0.62, -1, -0.62)),
        fill=((0.62, 0.72, 1), 1.5),
        world=((0.42, 0.5, 0.95), 0.40),
    ),
    "dusk": dict(
        sky="sunset",
        sun=((1, 0.42, 0.16), 5.6, (-0.5, -1, -0.30)),
        fill=((0.45, 0.48, 1), 0.85),
        world=((0.27, 0.25, 0.75), 0.34),
    ),
    "day": dict(
        sky=None,
        sun=((1, 0.86, 0.66), 5.6, (0.75, 1, -0.95)),
        fill=((0.66, 0.78, 1), 1.2),
        world=((0.5, 0.63, 1), 0.44),
    ),
    "noon": dict(
        sky="day",
        sun=((1, 0.9, 0.74), 5.6, (0.75, 1, -0.95)),
        fill=((0.66, 0.78, 1), 1.2),
        world=((0.5, 0.63, 1), 0.44),
    ),
    "dawn": dict(
        sky="dawn",
        sun=((1, 0.58, 0.3), 6.6, (-0.45, -1, -0.36)),
        fill=((0.6, 0.62, 1), 1.3),
        world=((0.45, 0.42, 0.85), 0.38),
    ),
    "storm": dict(
        sky="storm",
        sun=((1, 0.5, 0.2), 6.0, (-0.6, -1, -0.42)),
        fill=((0.6, 0.45, 1), 1.25),
        world=((0.3, 0.22, 0.6), 0.34),
    ),
    "rain": dict(
        sky="rain",
        sun=((0.75, 0.83, 1), 2.4, (-0.5, -1, -0.9)),
        fill=((0.6, 0.7, 1), 1.2),
        world=((0.4, 0.48, 0.72), 0.5),
    ),
}


class Light:
    def light(self, at, yaw=0, power=1):
        """A soft key light and a coloured edge light for a person at `at`."""
        name = self.spec["set"]
        warm = (1, 0.69, 0.38)
        cyan = (0.22, 0.66, 1)
        keycol, rim = (warm, cyan) if "night" in name or "sunset" in name else ((0.95, 0.89, 1), (1, 0.42, 0.095))
        if "encirclement" in name:
            keycol, rim = (0.68, 0.78, 1), (1, 0.23, 0.09)
        if "History" in name:
            keycol, rim = (1, 0.88, 0.72), (0.2, 0.82, 1)
        for label, p, c, w in [("Key", (-4, -6, 5), keycol, 430), ("Edge", (3, 3, 3), rim, 800)]:
            data = bpy.data.lights.new(label, "AREA")
            data.color = c
            data.energy = w * power
            data.shape = "DISK"
            data.size = 4
            data.use_shadow = False
            ob = object_in(label, data)
            ob.location = V(at) + R("Z", yaw).to_3x3() @ V(p)
            ob.rotation_euler = (V(at) - ob.location).to_track_quat("-Z", "Y").to_euler()

    def sun(self, mood="afternoon", fill=1.0, face=None, way=None):
        """face: 'enemy' fills people who look at us from the Math side, 'home' the other way."""
        s = self.s
        for o in list(s.objects):
            if o.type == "LIGHT" and o.data.type == "SUN":
                bpy.data.objects.remove(o)
            elif o.name.startswith(("The valley", "Snow and granite", "Distant ridge", "Layered rock", "Fir")):
                o.visible_shadow = o.name.startswith("Fir") and abs(o.location.x) < 90 and o.location.y < 150
        c = dict(SUNS[mood])
        if c["sky"]:
            for o in list(s.objects):
                if o.name.startswith("Sky |"):
                    bpy.data.objects.remove(o)
            with bpy.data.libraries.load(str(asset("models/sets.blend"))) as (src, dst):
                dst.objects = [next(n for n in src.objects if n.startswith("Sky | " + c["sky"]))]
            sky = dst.objects[0]
            s.collection.objects.link(sky)
            sky.visible_shadow = False
        bg = s.world.node_tree.nodes["Background"].inputs
        bg[0].default_value = (*c["world"][0], 1)
        bg[1].default_value = c["world"][1]
        if way:
            c["sun"] = (*c["sun"][:2], way)

        def lamp(name, color, power, d, shadow):
            data = bpy.data.lights.new(name, "SUN")
            data.color, data.energy, data.use_shadow, data.angle = color, power, shadow, 0.03
            o = object_in(name, data)
            aim(o, d)
            return o

        lamp("Low sun", *c["sun"], True)
        # soft light from the camera side so faces read against the bright sky
        if face == "all":
            for a in range(3):
                lamp(
                    "Sky fill",
                    c["fill"][0],
                    c["fill"][1] * fill * 0.55,
                    (cos(a * 2.1 + 0.5), sin(a * 2.1 + 0.5), -0.5),
                    False,
                )
        else:
            lamp(
                "Sky fill",
                c["fill"][0],
                c["fill"][1] * fill,
                (0.55, 1, -0.55) if face != "home" else (0.9, -0.6, -0.5),
                False,
            )
        return self

    def spot(self, at, d, color=(1, 0.72, 0.45), power=900, size=3):
        """A soft lamp at `at + d` that shines on `at`."""
        data = bpy.data.lights.new("Face light", "AREA")
        data.color, data.energy, data.shape, data.size, data.use_shadow = color, power, "DISK", size, False
        o = object_in("Face light", data)
        o.location = V(at) + V(d)
        aim(o, -V(d))
        return o

    def air(self, near=70, far=420, amount=0.6, color=(1, 0.6, 0.36)):
        """Warm haze on scenery only."""
        for o in self.s.objects:
            if not o.name.startswith(("The valley", "Snow and granite", "Distant ridge", "Layered rock", "Buttercup")):
                continue
            for m in list(o.data.materials):
                if not m or m.get("air"):
                    continue
                m["air"] = 1
                nt = m.node_tree
                out = nt.nodes["Material Output"]
                old = out.inputs[0].links[0].from_socket
                N = lambda t: nt.nodes.new("ShaderNode" + t)
                cam, ran, em, mix = N("CameraData"), N("MapRange"), N("Emission"), N("MixShader")
                ran.inputs[1].default_value, ran.inputs[2].default_value, ran.inputs[4].default_value = (
                    near,
                    far,
                    amount,
                )
                em.inputs[0].default_value, em.inputs[1].default_value = (*color, 1), 0.75
                nt.links.new(cam.outputs["View Distance"], ran.inputs[0])
                nt.links.new(ran.outputs[0], mix.inputs[0])
                nt.links.new(old, mix.inputs[1])
                nt.links.new(em.outputs[0], mix.inputs[2])
                nt.links.new(mix.outputs[0], out.inputs[0])
