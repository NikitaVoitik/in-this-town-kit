"""Soldiers and pupils in blocks. For men who each go their own way see library/armies/herd.py."""

from math import cos, sin

import bpy
from mathutils import Euler
from mathutils import Vector as V

from library.armies import soldiers

from .anim import fcurves, key, linear, object_in


class Troops:
    def troops(self, name, count, pos, files, yaw=0, motion="march", groups=1, flags=True, **kw):
        """A block of soldiers: `count` men, `files` side by side, in `groups` blocks. See library/armies/crowd.py."""
        if flags is True:
            flags = lambda g, r, k: r % 7 == 0 and k % 8 == 2
        return self.crowd.deploy(
            name,
            count,
            origin=pos,
            files=files,
            groups=groups,
            heading=yaw,
            motion=motion,
            standard=flags,
            **kw,
        )

    def pupils(self, count, pos, files, action="idle", yaw=0, **kw):
        """A crowd of school children. action: idle, cheer, film, gasp, point ... (or a function of group, row, file)."""
        if self.school is None:
            from library.people.school import School

            self.school = School(self.s)
        return self.school.deploy(count, origin=pos, heading=yaw, files=files, motion=action, **kw)

    def one(self, army, pos, yaw=0, mode="stand", phase=0, hero=True):
        """One soldier who can be moved by himself."""
        k = (army, mode, phase, hero)
        if k not in self.single:
            o = soldiers.soldier(army, hero, phase, mode).finish(f"{army} single {mode} {phase}")
            self.single[k] = o.data
            bpy.data.objects.remove(o)
        o = object_in(army + " soldier", self.single[k])
        o.location, o.rotation_euler = pos, (0, 0, yaw)
        return o

    def fling(self, o, at, v, spin, g=0.045, land=None, end=None):
        """Real throw: straight velocity, gravity, spin. Studs and radians per frame. Pivots near the waist."""
        p0, r0 = o.location.copy(), Euler(o.rotation_euler)
        end = end or self.n
        c = V((0, 0, 2.8))
        key(o, max(1, at), location=p0, rotation_euler=r0)
        for f in range(at + 1, end + 1):
            t = f - at
            z = v[2] * t - g * t * t / 2
            rot = Euler((r0.x + spin[0] * t, r0.y + spin[1] * t, r0.z + spin[2] * t))
            if land is not None and p0.z + z < land and v[2] - g * t < 0:
                break
            key(o, f, location=p0 + V((v[0] * t, v[1] * t, z)) + c - rot.to_matrix() @ c, rotation_euler=rot)
        linear(o)

    def advance(self, group, dist, f0=1, f1=None, steps=9, ground=None, ease=None):
        """Walk crowd carriers forward along their heading, following the ground. dist may be negative."""
        f1 = f1 or self.n
        ground = ground or self.z
        ease = ease or (lambda u: u)
        for o in group:
            me = o.data
            if me.shape_keys:
                o.shape_key_clear()
            yaw = [a.value for a in me.attributes["heading"].data]
            base = [v.co.copy() for v in me.vertices]
            o.shape_key_add(name="Basis")
            keys = []
            for i in range(0, steps + 1):
                k = o.shape_key_add(name=f"Step {i}")
                d = dist * ease(i / steps)
                co = []
                for p, a in zip(base, yaw):
                    x, y = p.x + sin(a) * d, p.y - cos(a) * d
                    co += [x, y, ground(x, y)]
                k.data.foreach_set("co", co)
                keys.append((f0 + (f1 - f0) * i / steps, k))
            for i, (f, k) in enumerate(keys):
                k.value = 1
                k.keyframe_insert("value", frame=f)
                k.value = 0
                if i:
                    k.keyframe_insert("value", frame=keys[i - 1][0])
                if i < steps:
                    k.keyframe_insert("value", frame=keys[i + 1][0])
            for fc in fcurves(me.shape_keys):
                for p in fc.keyframe_points:
                    p.interpolation = "LINEAR"
        return group

    def collapse(self, group, start, duration=9, angle=1.36, shrink=False):
        """Topple a bank of instances around each soldier's planted feet."""
        for carrier in group:
            mod = carrier.modifiers[0]
            graph = mod.node_group = mod.node_group.copy()
            node = next(n for n in graph.nodes if n.bl_idname == "ShaderNodeCombineXYZ")
            socket = node.inputs["X"]
            for f, pitch in [(start, 0), (start + duration, angle)]:
                key(socket, f, default_value=pitch)
            if shrink:
                instance = next(n for n in graph.nodes if n.bl_idname == "GeometryNodeInstanceOnPoints")
                size = instance.inputs["Scale"]
                key(size, start + duration // 2, default_value=(1, 1, 1))
                key(size, start + duration, default_value=(0, 0, 0))
