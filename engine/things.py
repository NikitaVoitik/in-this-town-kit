"""Things to put on the set: props of the library, flags, exam papers, elephants."""

import math

import bpy
from mathutils import Vector as V

from library.armies import soldiers

from .anim import empty, fcurves, key, linear, object_in
from .mesh import Mesh
from .project import FONT_BOLD

GOLD = "#ffc93c"


class Things:
    def prop(self, name, pos=(0, 0, 0), yaw=0, parent=None):
        return self.instance(self.append("props", name), pos, yaw, parent)

    def army_prop(self, name, pos, yaw=0, parent=None):
        return self.instance(self.append("army", name), pos, yaw, parent)

    def fx(self, name, pos, yaw=0, size=1, parent=None):
        obj = self.instance(self.append("fx", "FX " + name), pos, yaw, parent)
        obj.scale = (size,) * 3
        return obj

    def standard(self, army, at, yaw=0, height=11, width=5, phase=0):
        """A flag on a pole. Returns the object, base at the origin."""
        g = soldiers.banner(army, height, width, width * 0.66, phase)
        o = g.finish(army + " flag")
        o.location = at
        o.rotation_euler.z = yaw
        return o

    def gladius(self):
        g = Mesh()
        g.box((0, 0, 1.75), (0.36, 0.09, 2.5), "#e8edf7", 0.03)
        g.box((0, 0, 3.12), (0.25, 0.075, 0.35), "#e8edf7", 0.02)
        g.box((0, 0, 0.44), (0.86, 0.34, 0.2), GOLD, 0.05)
        g.tube((0, 0, -0.3), (0, 0, 0.36), 0.14, "#6b2b1c", 8)
        g.ball((0, 0, -0.42), (0.23, 0.23, 0.21), GOLD)
        return g.finish("Gladius")

    def paper(
        self, title="MATH", lines=("7 x 8 =", "x + 4 = 9", "Area of a circle?"), grade=None, folds=False, bar="#14255a"
    ):
        """An exam sheet, face up (+Z), reader at -Y. Returns its root empty."""
        root = empty("Paper")
        g = Mesh()
        if folds:  # still creased from the plane it once was
            for h in (-1, 1):
                g.panel([(0, -1.5, 0.0), (h * 1.08, -1.5, 0.12), (h * 1.08, 1.5, 0.12), (0, 1.5, 0.0)], "#fff7e2")
                g.beam((0, 1.5, 0.012), (h * 1.08, 0.42, 0.13), 0.022, 0.004, "#cfc4a8")
                g.beam((0, 1.5, 0.012), (h * 0.45, -1.5, 0.062), 0.022, 0.004, "#cfc4a8")
            g.beam((0, -1.5, 0.004), (0, 1.5, 0.004), 0.03, 0.004, "#cfc4a8")
        else:
            g.box((0, 0, 0.009), (2.17, 2.99, 0.018), "#fff7e2", 0.006)
        sheet = g.finish("Sheet")
        sheet.parent = root
        font = bpy.data.fonts.load(str(FONT_BOLD), check_existing=True)

        def ink(name, c):
            m = bpy.data.materials.get(name)
            if not m:
                m = bpy.data.materials.new(name)
                m.use_nodes = True
                m.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (*c, 1)
                m.node_tree.nodes["Principled BSDF"].inputs["Roughness"].default_value = 0.8
            return m

        def text(s, p, size, m, align="LEFT", bold=0.0):
            d = bpy.data.curves.new("ink", "FONT")
            d.body, d.size, d.align_x, d.align_y, d.font, d.offset = s, size, align, "CENTER", font, bold
            d.materials.append(m)
            o = object_in("ink", d)
            o.location = p
            o.parent = root
            return o

        z = 0.14 if folds else 0.024
        g2 = Mesh()
        g2.box((0, 1.12, z - 0.004), (1.9, 0.5, 0.004), bar)
        b = g2.finish("Bar")
        b.parent = root
        text(title, (0, 1.12, z + 0.004), 0.36, ink("Paper white", (1, 1, 1)), "CENTER")
        dark = ink("Paper ink", (0.02, 0.03, 0.08))
        text("FINAL EXAM", (-0.92, 0.72, z), 0.13, dark)
        for i, l in enumerate(lines):
            text(f"{i + 1}.  {l}", (-0.92, 0.36 - i * 0.56, z), 0.17, dark)
            g3 = Mesh()
            g3.box((0, 0.09 - i * 0.56, z - 0.004), (1.84, 0.012, 0.003), "#8aa0bd")
            k = g3.finish("rule")
            k.parent = root
        if grade:
            o = text(grade, (0.62, -1.02, z + 0.01), 0.85, ink("Red pen", (0.75, 0.01, 0.03)), "CENTER", 0.01)
            o.rotation_euler.z = 0.2
        return root

    def plane(self, size=1.0):
        """The Math exam, folded. Nose is -Y."""
        g = Mesh()
        W_, S_ = "#fff8e8", "#e4dcc9"
        for h in (-1, 1):
            g.panel([(0, -1.5, 0.02), (h * 0.95, 1.25, 0.24), (h * 0.12, 1.25, 0.05)], W_)
            g.panel([(0, -1.5, 0), (h * 0.12, 1.25, 0.03), (0, 1.25, -0.45)], S_)
            for i in range(4):
                y = 0.05 + i * 0.3
                a = 0.16 + 0.02 * i
                b = 0.95 * (y + 1.5) / 2.75 - 0.08
                z = lambda x: 0.06 + 0.19 * x / 0.95 * 1.0 + 0.02
                g.panel(
                    [(h * a, y, z(a)), (h * b, y, z(b)), (h * b, y + 0.05, z(b)), (h * a, y + 0.05, z(a))],
                    "#3d63c9" if i else "#d02434",
                )
        o = g.finish("Folded exam")
        o.scale = (size,) * 3
        return o

    def teaset(self):
        """Returns the pot (spout to -X, handle to +X), the cup and the saucer."""
        W_, G_ = "#fbf6ea", GOLD
        p = Mesh()
        p.turned(
            [(-0.62, 0.02), (-0.62, 0.42), (-0.45, 0.66), (0.0, 0.78), (0.35, 0.62), (0.52, 0.36), (0.52, 0.02)], W_, 24
        )
        p.turned([(0.52, 0.38), (0.62, 0.33), (0.74, 0.12), (0.74, 0.02)], "#c93a3a", 24)
        p.ball((0, 0, 0.82), (0.11, 0.11, 0.11), G_, 10)
        p.turned([(0.04, 0.80), (0.12, 0.80)], G_, 24)
        p.tube((-0.60, 0, -0.18), (-1.16, 0, 0.36), 0.16, W_, 12, 0.10)
        for a, b in (
            ((0.62, 0, 0.30), (1.08, 0, 0.26)),
            ((1.08, 0, 0.30), (1.08, 0, -0.32)),
            ((1.08, 0, -0.28), (0.66, 0, -0.30)),
        ):
            p.tube(a, b, 0.075, G_, 10)
        pot = p.finish("Teapot")
        c = Mesh()
        c.turned(
            [
                (0.0, 0.02),
                (0.0, 0.24),
                (0.10, 0.34),
                (0.42, 0.50),
                (0.62, 0.53),
                (0.62, 0.48),
                (0.40, 0.44),
                (0.12, 0.28),
                (0.12, 0.02),
            ],
            W_,
            28,
        )
        c.turned([(0.50, 0.522), (0.56, 0.532)], "#c93a3a", 28, True, False)
        for a, b in (
            ((0.50, 0, 0.48), (0.76, 0, 0.44)),
            ((0.76, 0, 0.46), (0.74, 0, 0.18)),
            ((0.74, 0, 0.20), (0.42, 0, 0.16)),
        ):
            c.tube(a, b, 0.045, G_, 8)
        cup = c.finish("Teacup")
        d = Mesh()
        d.turned([(-0.06, 0.02), (-0.06, 0.4), (0.04, 0.82), (0.07, 0.80), (0.0, 0.38), (0.0, 0.02)], W_, 28)
        d.turned([(0.056, 0.74), (0.070, 0.80)], G_, 28, True, False)
        sa = d.finish("Saucer")
        t = Mesh()
        t.turned([(0.47, 0.468), (0.47, 0.0)], "#8a3a12", 28, False, False)
        tea = t.finish("Tea")
        tea.parent = cup
        return pot, cup, sa

    def stampede(self, speed=2.9, bounce=3.2):
        """Retime the walking elephants into a run once per file."""
        for i, n in enumerate(("07 Jade", "07 Saffron", "07 Citadel")):
            col = self.append("props", n)
            for o in col.all_objects:
                if not (o.animation_data and o.animation_data.action):
                    continue
                foot = "foot" in o.name
                for fc in fcurves(o):
                    amp = 1
                    if fc.data_path == "location":
                        amp = (1.7 if fc.array_index == 1 else 2.1) if foot else bounce
                    if fc.data_path == "rotation_euler":
                        amp = bounce
                    for p in fc.keyframe_points:
                        x, y = p.co
                        p.co = (1 + (x - 1) / speed + i * 3.7, y * amp)
                    for p in fc.keyframe_points:
                        p.interpolation = "LINEAR"
                    fc.update()

    def elephant(self, kind, path, tilt=0):
        """path(f) -> x,y world. Follows the ground, nose along the path."""
        e = self.instance(self.append("props", "07 " + kind))
        for f in range(1, self.n + 1):
            x, y = path(f)
            x1, y1 = path(f + 1)
            d = V((x1 - x, y1 - y))
            if d.length < 1e-4:
                d = V((0, -1))
            d.normalize()
            a, b = V((x, y)) + d * 3.59, V((x, y)) - d * 3.59
            za, zb = self.z(*a), self.z(*b)
            key(
                e,
                f,
                location=(x, y, (za + zb) / 2),
                rotation_euler=(-math.atan2(za - zb, 7.18), 0, math.atan2(d.x, -d.y)),
            )
        linear(e)
        return e

    def round_wreath(self, me):
        """Caesar's wreath is shaped to a square head. Lying loose it should read as a laurel ring."""
        for v in me.vertices:
            q = (v.co.x**2 + v.co.y**2) ** 0.5
            if q > 1e-4:
                k = ((v.co.x / q) ** 4 + (v.co.y / q) ** 4) ** 0.25
                v.co.x *= k * 1.08
                v.co.y *= k * 1.08
