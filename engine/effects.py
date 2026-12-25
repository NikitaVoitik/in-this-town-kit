"""Dust, smoke, fog, rain, sparks and explosions."""

import random
from math import cos, sin

import bpy
from mathutils import Vector as V

from .anim import fcurves, key, linear, object_in, retime
from .mesh import Mesh
from .project import asset


class Effects:
    def glow_mat(self, name, color, power):
        m = bpy.data.materials.get(name)
        if not m:
            m = bpy.data.materials.new(name)
            m.use_nodes = True
            nt = m.node_tree
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs[0].default_value, em.inputs[1].default_value = (*color, 1), power
            nt.links.new(em.outputs[0], nt.nodes["Material Output"].inputs[0])
        return m

    def dust(
        self,
        pts,
        size=1.4,
        f0=1,
        f1=None,
        rise=0.05,
        drift=(0, 0),
        color=(1, 0.72, 0.42),
        n=1,
        seed=3,
        density=0.55,
        grow=1.9,
        life=26,
    ):
        """Soft camera-facing puffs. pts(f) -> list of xyz emitted on frame f."""
        r = random.Random(seed)
        m = bpy.data.materials.get("Dust puff")
        if not m:
            m = bpy.data.materials.new("Dust puff")
            m.use_nodes = True
            m.surface_render_method = "BLENDED"
            nt = m.node_tree
            nt.nodes.clear()
            N = lambda t: nt.nodes.new("ShaderNode" + t)
            co = N("TexCoord")
            ln = N("VectorMath")
            ln.operation = "LENGTH"
            nz = N("TexNoise")
            nz.inputs["Scale"].default_value = 1.7
            nz.inputs["Detail"].default_value = 4
            info = N("ObjectInfo")
            add = N("VectorMath")
            add.operation = "ADD"
            nt.links.new(co.outputs["Object"], add.inputs[0])
            nt.links.new(info.outputs["Location"], add.inputs[1])
            nt.links.new(add.outputs[0], nz.inputs[0])
            nt.links.new(co.outputs["Object"], ln.inputs[0])
            fall = N("MapRange")
            fall.interpolation_type = "SMOOTHSTEP"
            (
                fall.inputs[1].default_value,
                fall.inputs[2].default_value,
                fall.inputs[3].default_value,
                fall.inputs[4].default_value,
            ) = 0.15, 1.0, 1.0, 0.0
            nt.links.new(ln.outputs["Value"], fall.inputs[0])
            cl = N("MapRange")
            cl.inputs[1].default_value, cl.inputs[2].default_value = 0.33, 0.68
            nt.links.new(nz.outputs[0], cl.inputs[0])
            a = N("Math")
            a.operation = "MULTIPLY"
            nt.links.new(fall.outputs[0], a.inputs[0])
            nt.links.new(cl.outputs[0], a.inputs[1])
            b = N("Math")
            b.operation = "MULTIPLY"
            nt.links.new(a.outputs[0], b.inputs[0])
            nt.links.new(info.outputs["Alpha"], b.inputs[1])
            em = N("Emission")
            nt.links.new(info.outputs["Color"], em.inputs[0])
            em.inputs[1].default_value = 0.62
            tr = N("BsdfTransparent")
            mix = N("MixShader")
            out = N("OutputMaterial")
            nt.links.new(b.outputs[0], mix.inputs[0])
            nt.links.new(tr.outputs[0], mix.inputs[1])
            nt.links.new(em.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], out.inputs[0])
            q = bpy.data.meshes.new("Puff")
            q.from_pydata([(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], [], [(0, 1, 2, 3)])
            q.materials.append(m)
            self.puff = q
        out = []
        for f in range(f0, (f1 or self.n) + 1):
            for p in pts(f):
                for _ in range(n):
                    o = object_in("Dust", self.puff)
                    o.visible_shadow = False
                    con = o.constraints.new("COPY_ROTATION")
                    con.target = self.cam
                    q = V(p) + V((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(0, 0.6))) * size * 0.5
                    s0 = size * r.uniform(0.6, 1.2)
                    k = r.uniform(0.8, 1.15)
                    c = [x * k for x in color]
                    for u, a in ((0, 0), (0.12, 1), (0.45, 0.65), (1, 0)):
                        ff = f + u * life
                        key(
                            o,
                            ff,
                            location=q + V((drift[0], drift[1], rise)) * u * life,
                            scale=(s0 * (1 + grow * u),) * 3,
                            color=(*c, a * density),
                        )
                    if f > 1:
                        key(o, f - 1, hide_render=True)
                        key(o, f, hide_render=False)
                    out.append(o)
        return out

    def fog(self, pts, size, density, drift=0.02, color=(1, 0.86, 0.78), seed=2):
        """Standing mist: big soft puffs that stay for the whole shot. pts: list of xyz."""
        r = random.Random(seed)
        self.dust(lambda f: [], 1)
        for p in pts:
            o = object_in("Mist", self.puff)
            o.visible_shadow = False
            c = o.constraints.new("COPY_ROTATION")
            c.target = self.cam
            s0 = size * r.uniform(0.7, 1.3)
            a = density * r.uniform(0.6, 1.1)
            v = V((r.uniform(-1, 1), r.uniform(-0.4, 0.4), 0)) * drift
            for f in (1, self.n):
                key(o, f, location=V(p) + v * f, scale=(s0 * 1.5, s0 * 0.75, 1), color=(*color, a))
            linear(o)

    def rain(self, box, n=700, speed=2.1, slant=0.12, seed=2, power=0.55):
        """Falling streaks that loop. box is the volume they fill."""
        r = random.Random(seed)
        x0, x1, y0, y1, z0, z1 = box
        P = 14.7
        m = self.glow_mat(f"Rain {power:g}", (0.72, 0.84, 1), power)
        g = []
        fs = []
        for _ in range(n):
            x, y, z = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(0, P)
            L, w = r.uniform(0.9, 2.0), r.uniform(0.010, 0.022)
            k = 0
            while z + k * P < z1 - z0 + P:
                b = len(g)
                q = z0 + z + k * P
                g += [
                    (x - w + slant * q, y, q),
                    (x + w + slant * q, y, q),
                    (x + w + slant * (q + L), y, q + L),
                    (x - w + slant * (q + L), y, q + L),
                ]
                fs.append((b, b + 1, b + 2, b + 3))
                k += 1
        me = bpy.data.meshes.new("Rain")
        me.from_pydata(g, [], fs)
        me.materials.append(m)
        o = object_in("Rain", me)
        o.visible_shadow = False
        for f in range(1, self.n + 1):
            d = (f * speed) % P
            key(o, f, location=(-slant * d, 0, -d))
        return o

    def motes(
        self, n, box, drift=(0, 0, 0.03), size=0.07, f0=1, f1=None, color=(1, 0.42, 0.05), power=3.2, seed=1, sway=0.25
    ):
        """Gold fragments drifting through a box (x0,x1,y0,y1,z0,z1)."""
        r = random.Random(seed)
        g = Mesh()
        g.box((0, 0, 0), (1, 1, 1), "#ffffff")
        me = g.finish("mote")
        data = me.data
        bpy.data.objects.remove(me)
        data.materials.clear()
        data.materials.append(self.glow_mat(f"Mote {power:g}", color, power))
        for _i in range(n):
            o = object_in("Mote", data)
            o.visible_shadow = False
            p = V((r.uniform(*box[:2]), r.uniform(*box[2:4]), r.uniform(*box[4:])))
            s0 = size * r.uniform(0.4, 1.5)
            w = r.uniform(0, 6)
            for f in range(f0, (f1 or self.n) + 4, 4):
                t = f - f0
                k = s0 * (0.65 + 0.35 * sin(t * 0.5 + w))
                key(
                    o,
                    f,
                    location=p + V(drift) * t + V((sin(t * 0.13 + w) * sway, cos(t * 0.11 + w) * sway, 0)),
                    scale=(k, k, k * 0.45),
                    rotation_euler=(t * 0.17 + w, t * 0.11, w),
                )

    def gale(self, n, box, v, f0=1, f1=None, title="HISTORY", seed=4, scale=0.75):
        """Exam sheets torn along by the wind. box is where they start."""
        r = random.Random(seed)
        g = Mesh()
        g.box((0, 0, 0), (2.17, 2.99, 0.02), "#fff7e2")
        for i in range(6):
            g.box((0, 0.9 - i * 0.4, 0.014), (1.7 - 0.3 * (i % 3), 0.06, 0.006), "#5a6a8c")
        g.box((0, 1.25, 0.014), (1.9, 0.32, 0.006), "#14255a")
        for i in range(6):
            g.box((0, 0.9 - i * 0.4, -0.014), (1.7 - 0.3 * ((i + 1) % 3), 0.06, 0.006), "#5a6a8c")
        g.box((0, 1.25, -0.014), (1.9, 0.32, 0.006), "#14255a")
        o = g.finish("sheet")
        data = o.data
        bpy.data.objects.remove(o)
        for i in range(n):
            o = object_in("Loose sheet", data)
            k = scale * r.uniform(0.8, 1.15)
            o.scale = (k,) * 3
            p = V((r.uniform(*box[:2]), r.uniform(*box[2:4]), r.uniform(*box[4:])))
            w = r.uniform(0, 6)
            s0 = r.uniform(0.75, 1.3)
            sp = V((r.uniform(-0.3, 0.3), r.uniform(-0.3, 0.3), r.uniform(-0.25, 0.25)))
            for f in range(f0, (f1 or self.n) + 1, 2):
                t = f - f0
                key(
                    o,
                    f,
                    location=p
                    + V(v) * t * s0
                    + V((sin(t * 0.21 + w) * 0.7, cos(t * 0.17 + w) * 0.7, sin(t * 0.3 + w) * 0.9)),
                    rotation_euler=(w + sp.x * t, w * 2 + sp.y * t, w * 3 + sp.z * t),
                )

    def blast(self, pos, hit, size, smoke=0):
        """The impact effect with at most `smoke` of its soft clouds, so faces stay visible."""
        before = set(bpy.data.objects)
        self.burst(pos, hit, size)
        clouds = [o for o in set(bpy.data.objects) - before if o.name.startswith("Loam")]
        for o in sorted(clouds, key=lambda o: o.name)[smoke:]:
            bpy.data.objects.remove(o)

    def burst(self, pos, hit, size):
        """An explosion of earth on frame `hit`."""
        # The Impact library strikes at local frame 19. Shift its particles in a private copy.
        with bpy.data.libraries.load(str(asset("models/fx.blend"))) as (_, dst):
            dst.collections = ["FX Impact"]
        col = dst.collections[0]
        for o in col.all_objects:
            retime(o, hit - 19)
        for m in {m for o in col.all_objects if o.type == "MESH" for m in o.data.materials if m}:
            if m.node_tree:
                retime(m.node_tree, hit - 19)
        burst = self.instance(col, pos)
        burst.scale = (size,) * 3

    def trail(self, pos, end, yaw):
        """The dust that a charge leaves behind."""
        self.track(self.fx("Charge trail", pos, yaw), end)

    def vanish(self, a, delay=0):
        """The person dissolves from the feet up into orange embers (used when a commander has lost)."""
        from library.effects.pack import dissolve

        mats = {m for o in a.col.all_objects if o.type == "MESH" for m in o.data.materials if m}
        for m in mats:
            if not m.use_nodes:
                continue
            nt = m.node_tree
            old = set(nt.nodes)
            dissolve(m)
            retime(nt, delay)
            coord = next(n for n in nt.nodes if n not in old and n.type == "TEX_COORD")
            xyz = nt.nodes.new("ShaderNodeTexCoord")
            xyz.object = a.mark
            mul = nt.nodes.new("ShaderNodeVectorMath")
            mul.operation = "SCALE"
            mul.inputs["Scale"].default_value = 1 / 7.4
            nt.links.new(xyz.outputs["Object"], mul.inputs[0])
            for link in list(coord.outputs["Generated"].links):
                nt.links.new(mul.outputs[0], link.to_socket)
        self.fx("Sparks", a.mark.location)
        if delay and not hasattr(self, "delayed"):
            self.delayed = True
            for obj in self.cache["fx", "FX Sparks"].all_objects:
                if obj.animation_data and obj.animation_data.action:
                    retime(obj, delay)
        # the edge of the dissolve: thin embers instead of a white band
        for m in {
            m for o in a.col.all_objects if o and o.type == "MESH" for m in o.data.materials if m and m.use_nodes
        }:
            for n in m.node_tree.nodes:
                if n.type == "EMISSION" and abs(n.inputs[1].default_value - 7) < 0.01:
                    n.inputs[0].default_value = (1, 0.30, 0.02, 1)
                    n.inputs[1].default_value = 2.4
            for c in fcurves(m.node_tree):
                if any(abs(k.co.y - 1.4) < 1e-3 for k in c.keyframe_points):
                    for k in c.keyframe_points:
                        k.co.y += 0.055
                        k.handle_left.y += 0.055
                        k.handle_right.y += 0.055
