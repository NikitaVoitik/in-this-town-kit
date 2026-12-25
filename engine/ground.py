"""The ground of a set: clear a place, add grass, bare earth, mud or a hill."""

import random
from math import cos, pi, sin, tau

import bpy
from mathutils import Vector as V
from mathutils import noise

from library.places.heights import pratzen

from .anim import object_in
from .mesh import Mesh


class Ground:
    def clear(
        self,
        x0,
        x1,
        y0,
        y1,
        names=("Briar", "Split rail fence", "Scarlet tent", "Cobalt tent", "Fir", "Pratzen meadow", "Frost meadow"),
    ):
        """Hide set dressing in a box so nothing blocks the lens."""
        for o in self.s.objects:
            if (
                o.name.startswith(names)
                and x0 < o.matrix_world.translation.x < x1
                and y0 < o.matrix_world.translation.y < y1
            ):
                o.hide_render = True

    def field(self):
        for o in self.s.objects:
            if (
                o.name.startswith(("Briar", "Split rail fence", "Scarlet tent", "Cobalt tent", "Fir"))
                and -50 < o.location.y < 181
                and abs(o.location.x) < 66
            ):
                o.hide_render = True

    def pratzen(self):
        for o in self.s.objects:
            if (
                o.name.startswith(("Briar", "Split rail fence", "Fir", "Scarlet tent", "Cobalt tent"))
                and abs(o.location.x) < 120
            ):
                o.hide_render = True
        return pratzen

    def grass(self, x0, x1, y0, y1, n=5000, seed=4, h=0.75, path=None):
        """Tufts, trampled earth and stones where the camera is low."""
        r = random.Random(seed)
        g = Mesh()
        for _ in range(n):
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if path and path(x, y):
                continue
            z = self.z(x, y)
            q = r.uniform(0.35, 1) * h
            c = r.choice(["#6f9a1f", "#8fb52c", "#577f1d", "#a9bd3d", "#4a7420"])
            a = r.uniform(0, pi)
            for k in range(3):
                dx, dy = cos(a + k * 2.1) * q * 0.34, sin(a + k * 2.1) * q * 0.34
                g.panel(
                    [
                        (x - dy * 0.22, y + dx * 0.22, z - 0.05),
                        (x + dy * 0.22, y - dx * 0.22, z - 0.05),
                        (x + dx, y + dy, z + q * r.uniform(0.7, 1.2)),
                    ],
                    c,
                )
        o = g.finish("Tufts")
        o.visible_shadow = False
        return o

    def patch(self, pts, seed=1, color="#7a5a2c"):
        r = random.Random(seed)
        g = Mesh()
        for x, y, w in pts:
            z = self.z(x, y) + 0.03 + r.random() * 0.02
            n = 14
            ring = [
                (x + cos(i * tau / n) * w * r.uniform(0.75, 1.15), y + sin(i * tau / n) * w * r.uniform(0.5, 0.8), z)
                for i in range(n)
            ]
            g.panel(ring, color, uv=[(0, 0)] * n)
        return g.finish("Bare earth")

    def ridge(self, y0=-97, slope=92, top=40):
        """A green bank rising behind him, for guns on the skyline. Returns its height function."""
        bank = lambda x, y: top * max(0, min(1, (-y + y0 - 2) / slope)) ** 0.92
        nx, ny = 60, 60
        vs = [(-140 + i * 4.6, y0 - j * 1.8, bank(0, y0 - j * 1.8) - 0.05) for j in range(ny) for i in range(nx)]
        fs = [
            (j * nx + i, (j + 1) * nx + i, (j + 1) * nx + i + 1, j * nx + i + 1)
            for j in range(ny - 1)
            for i in range(nx - 1)
        ]
        me = bpy.data.meshes.new("Ridge")
        me.from_pydata(vs, [], [f[::-1] for f in fs])
        m = bpy.data.materials.new("Ridge grass")
        m.use_nodes = True
        nt = m.node_tree
        b = nt.nodes["Principled BSDF"]
        b.inputs["Roughness"].default_value = 0.95
        nz = nt.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 0.05
        co = nt.nodes.new("ShaderNodeTexCoord")
        mix = nt.nodes.new("ShaderNodeValToRGB")
        mix.color_ramp.elements[0].color = (0.10, 0.24, 0.035, 1)
        mix.color_ramp.elements[1].color = (0.27, 0.42, 0.07, 1)
        nt.links.new(co.outputs["Object"], nz.inputs[0])
        nt.links.new(nz.outputs[0], mix.inputs[0])
        nt.links.new(mix.outputs[0], b.inputs["Base Color"])
        me.materials.append(m)
        me.polygons.foreach_set("use_smooth", [True] * len(me.polygons))
        object_in("The ridge behind him", me)
        return bank

    def mudfield(
        self,
        box=(-26, 26, -16, 34),
        calm=(),
        amp=0.42,
        seed=3,
        cell=0.34,
        mud=(0.115, 0.058, 0.026),
        water=(0.05, 0.032, 0.022),
    ):
        """Churned wet earth: faceted ridges with water lying in the hollows. calm: (x, y, rx, ry) spots kept low."""
        for o in self.s.objects:
            if o.name.split(".")[0] in ("Standing water", "Ripple edges", "Churned mud"):
                o.hide_render = True
        x0, x1, y0, y1 = box
        nx, ny = int((x1 - x0) / cell), int((y1 - y0) / cell)
        vs, fs, tone = [], [], []
        for j in range(ny + 1):
            for i in range(nx + 1):
                x = x0 + i * cell + 0.13 * noise.noise(V((i * 1.7, j * 1.3, seed)))
                y = y0 + j * cell + 0.13 * noise.noise(V((j * 1.9, i * 1.1, seed + 9)))
                a = noise.noise(V((x * 0.20, y * 0.26, seed)))
                b = 1 - 2 * abs(noise.noise(V((x * 0.62, y * 0.85, seed + 4))))
                c = noise.noise(V((x * 1.9, y * 1.9, seed + 7)))
                h = amp * (0.75 * a + 0.52 * (b - 0.45) + 0.24 * c)
                for cx, cy, rx, ry in calm:
                    q = ((x - cx) / rx) ** 2 + ((y - cy) / ry) ** 2
                    if q < 1:
                        k = min(1, (1 - q) * 2.2)
                        h = h * (1 - k) + (0.035 + 0.06 * c) * k
                e = min(1, min(x - x0, x1 - x, y - y0, y1 - y) / 4)
                h = h * e + 0.05 * (1 - e)
                vs.append((x, y, h))
                tone.append(min(1, max(0, 0.35 + h / amp * 0.9)))
        for j in range(ny):
            for i in range(nx):
                p = j * (nx + 1) + i
                q = p + nx + 1
                fs += [(p, p + 1, q + 1), (p, q + 1, q)] if (i + j) % 2 else [(p, p + 1, q), (p + 1, q + 1, q)]
        me = bpy.data.meshes.new("Mud")
        me.from_pydata(vs, [], fs)
        me.update()
        at = me.color_attributes.new("Tone", "FLOAT_COLOR", "POINT")
        for i, t in enumerate(tone):
            k = 0.45 + 0.95 * t
            at.data[i].color = (mud[0] * k, mud[1] * k, mud[2] * k, 1)
        m = bpy.data.materials.new("Wet mud")
        m.use_nodes = True
        n = m.node_tree.nodes
        b = next(x for x in n if x.type == "BSDF_PRINCIPLED")
        t = n.new("ShaderNodeVertexColor")
        t.layer_name = "Tone"
        m.node_tree.links.new(t.outputs[0], b.inputs["Base Color"])
        b.inputs["Roughness"].default_value = 0.38
        b.inputs["Specular IOR Level"].default_value = 0.55
        me.materials.append(m)
        o = object_in("Mud", me)
        w = bpy.data.meshes.new("Puddle water")
        r = 1.0
        w.from_pydata(
            [(x0 + r, y0 + r, 0), (x1 - r, y0 + r, 0), (x1 - r, y1 - r, 0), (x0 + r, y1 - r, 0)], [], [(0, 1, 2, 3)]
        )
        w.update()
        m = bpy.data.materials.new("Muddy water")
        m.use_nodes = True
        b = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
        b.inputs["Base Color"].default_value = (*water, 1)
        b.inputs["Roughness"].default_value = 0.06
        b.inputs["Specular IOR Level"].default_value = 0.7
        nz = m.node_tree.nodes.new("ShaderNodeTexNoise")
        nz.inputs["Scale"].default_value = 2.2
        nz.inputs["Detail"].default_value = 3
        bp = m.node_tree.nodes.new("ShaderNodeBump")
        bp.inputs["Strength"].default_value = 0.16
        bp.inputs["Distance"].default_value = 0.4
        m.node_tree.links.new(m.node_tree.nodes.new("ShaderNodeNewGeometry").outputs["Position"], nz.inputs["Vector"])
        m.node_tree.links.new(nz.outputs[0], bp.inputs["Height"])
        m.node_tree.links.new(bp.outputs[0], b.inputs["Normal"])
        w.materials.append(m)
        object_in("Puddle water", w)
        return o
