"""The clothes of every kid, sewn onto the blocks of the standard body."""

from math import cos, pi, sin

from mathutils import Vector

from library.people.kids.character import material
from library.people.kids.forms import Form, arc, bez

# Shell, shade, lighter binding, graphic, jeans, seam, tread, sneaker leather.
COLORS = {
    "Hero": ("00A4A3", "006D77", "25CEBB", "FF873B", "293850", "405370", "152037", "008A96"),
    "Max": ("FFBA10", "352049", "FFDA3B", "8543A8", "261E39", "493958", "281D39", "FFD037"),
    "Leo": ("EC5332", "A63024", "FF9152", "FFC436", "354C6D", "586F89", "73372E", "DF4928"),
    "Ivy": ("A478DC", "68419F", "DEB8FF", "FFC13F", "423258", "635080", "3F2544", "A36AD5"),
    "Finn": ("208361", "145044", "7BC792", "F77931", "A37048", "C38C57", "462B29", "225B49"),
    "Zoe": ("E82D60", "A21746", "FD7A80", "FFC349", "402346", "713259", "4D1430", "E72A5C"),
    "Kai": ("2345AD", "162963", "4163E2", "6AE0FA", "1C243D", "354769", "121927", "2846A5"),
}
SIDES = ((-1, "Right"), (1, "Left"))


def star(f, x, y, z, r, m, n=5, ratio=0.46):
    def pt(i):
        a = i * pi / n
        d = r * (ratio if i % 2 else 1)
        return x + sin(a) * d, z + cos(a) * d

    f.patch([pt(i) for i in range(2 * n)], y, 0.014, m, 0.003)


def cord(f, points, r, m):
    f.tube(bez(*points), r, m, n=10)


def panel(f, points, y, m, depth=0.038, bevel=0.009):
    f.patch(points, y, depth, m, bevel)


def band(f, x, z, width, depth, h, m, r=0.026):
    f.box((x, 0, z), (width, depth, h), m, r)


class Clothes:
    def __init__(self, a, style):
        self.a = a
        self.style = style

        def dye(label, c, rough=0.67, metal=0, spec=0.28):
            return material(a.name + " · " + label, c, rough, metal, spec)

        self.body, self.dark, self.light, self.pop, self.jean, self.seam, self.sole, self.shoe = [
            dye(label, c, 0.66 if i < 6 else 0.5)
            for i, (label, c) in enumerate(
                zip(("Shell", "Rib", "Binding", "Accent", "Denim", "Topstitch", "Rubber", "Leather"), COLORS[style])
            )
        ]
        self.white = dye("Milk", "FFF5E3")
        self.grey = dye("Stone", "C9CDDB")
        self.ink = dye("Ink", "1D2032")
        self.gold = dye("Gold", "FFB929", 0.28, 0.62, 0.48)
        self.steel = dye("Nickel", "BAC3CE", 0.31, 0.62, 0.42)
        self.skin = dye("Hands", a.skin, 0.62, 0, 0.5)
        for part in ("UpperTorso", "LowerTorso"):
            a.paint(part, self.body)
        for sign, side in SIDES:
            for part in ("UpperLeg", "LowerLeg"):
                a.paint(side + part, self.jean)
            a.paint(side + "Foot", self.shoe)
            a.paint(side + "Hand", self.skin)
            a.paint(side + "UpperArm", self.body)
            a.paint(side + "LowerArm", self.white if style == "Kai" else self.body)
            self.pants(sign, side)
            self.sneakers(sign, side)
            self.sleeves(sign, side)
        self.hem()
        getattr(self, style.lower())()

    def pants(self, s, side):
        x = s * 0.5
        f = Form(self.a, side + " trouser pockets", side + "UpperLeg")
        # Welt, short pocket slash and tack. Back pocket and side seam.
        cord(
            f,
            [
                (x + s * 0.035, -0.505, -0.019),
                (x + s * 0.107, -0.514, -0.163),
                (x + s * 0.239, -0.514, -0.212),
                (x + s * 0.433, -0.5, -0.232),
            ],
            0.012,
            self.seam,
        )
        f.ball(
            (x + s * 0.383, -0.515, -0.227),
            (0.056, 0.026, 0.056),
            self.gold if self.style == "Max" else self.steel,
            n=12,
        )
        panel(
            f,
            [(x - 0.311, -0.094), (x + 0.311, -0.094), (x + 0.29, -0.463), (x, -0.556), (x - 0.29, -0.463)],
            0.506,
            self.seam,
            0.02,
            0.005,
        )
        panel(
            f,
            [(x - 0.293, -0.127), (x + 0.293, -0.127), (x + 0.271, -0.448), (x, -0.537), (x - 0.271, -0.448)],
            0.517,
            self.jean,
            0.012,
            0.003,
        )
        f.box((x, 0.529, -0.165), (0.548, 0.012, 0.017), self.seam, 0.004)
        f.finish()
        for limb, hi, lo in [("UpperLeg", 0.011, -0.84), ("LowerLeg", -0.812, -1.553)]:
            f = Form(self.a, side + " " + limb + " piping", side + limb)
            if self.style in ("Max", "Zoe", "Kai"):
                stripe = self.body if self.style != "Kai" else self.light
                f.box((x + s * 0.501, 0, (hi + lo) / 2), (0.013, 0.113, hi - lo), stripe, 0.006)
                f.box((x + s * 0.502, -0.126, (hi + lo) / 2), (0.016, 0.038, hi - lo), self.white, 0.005)
            else:
                f.box((x + s * 0.501, 0.014, (hi + lo) / 2), (0.012, 0.026, hi - lo), self.seam, 0.005)
            if limb == "LowerLeg":
                if self.style in ("Hero", "Leo", "Finn", "Ivy"):
                    band(f, x, -1.373, 1.039, 1.041, 0.161, self.seam)
                    band(f, x, -1.442, 1.046, 1.049, 0.03, self.jean, 0.01)
                if self.style in ("Kai", "Finn"):
                    f.box((x + s * 0.506, -0.04, -1.076), (0.082, 0.689, 0.409), self.jean, 0.034)
                    f.box((x + s * 0.548, -0.046, -0.940), (0.039, 0.704, 0.148), self.seam, 0.015)
                    for y in (-0.263, 0.182):
                        f.box((x + s * 0.571, y, -0.951), (0.022, 0.082, 0.135), self.sole, 0.009)
            f.finish()

    def boots(self, s, side, x, f):
        # Officer boot for Ivy, treaded trail boot for Finn.
        trail = self.style == "Finn"
        leather = material(self.a.name + " · boot upper", "935032" if trail else "443048", 0.49)
        binding = material(self.a.name + " · welt", "DFA456" if trail else "926698", 0.61)
        lining = self.shoe if trail else self.sole
        f.box((x, -0.053, -2.015), (1.095, 1.29, 0.103), self.sole, 0.044, steps=4)
        f.box((x, -0.052, -1.947), (1.094, 1.286, 0.072), binding, 0.026)
        f.box((x, -0.052, -1.815), (1.081, 1.267, 0.226), leather, 0.082, steps=5)
        f.box((x, -0.049, -1.633), (1.046, 1.17, 0.423), leather, 0.092, steps=4)
        f.box((x, 0.547, -1.549), (0.128, 0.078, 0.364), lining, 0.028)
        if trail:
            band(f, x, -1.479, 1.083, 1.134, 0.148, lining, 0.064)
            f.box((x, -0.585, -1.797), (1.065, 0.259, 0.194), self.sole, 0.077)
            for i in range(-4, 5):
                f.box((x + i * 0.105, -0.695, -2.014), (0.056, 0.026, 0.067), self.sole, 0.008)
            for j in range(3):
                z = -1.52 - 0.071 * j
                for sign in (-1, 1):
                    f.ball((x + 0.313 * sign, -0.651, z), (0.078, 0.039, 0.078), self.gold, n=12)
                    if j < 2:
                        f.tube(
                            [
                                (x + 0.313 * sign, -0.675, z),
                                (x, -0.70, z - 0.038 + 0.007 * sign),
                                (x - 0.313 * sign, -0.675, z - 0.071),
                            ],
                            0.016,
                            self.white,
                            7,
                        )
        else:
            f.box((x, -0.566, -1.796), (1.061, 0.267, 0.211), lining, 0.081, steps=5)
            for j in range(2):
                z = -1.515 - 0.135 * j
                f.box((x, -0.619, z), (1.022, 0.114, 0.104), lining, 0.033)
                f.box((x + s * 0.274, -0.685, z), (0.194, 0.041, 0.129), self.gold, 0.019)
                f.box((x + s * 0.274, -0.707, z), (0.14, 0.015, 0.075), leather, 0.005)
                f.box((x + s * 0.327, -0.719, z), (0.098, 0.014, 0.021), self.gold, 0.006)
        f.finish()

    def sneakers(self, s, side):
        x = 0.50 * s
        f = Form(self.a, side + " court shoes", side + "Foot")
        if self.style in ("Ivy", "Finn"):
            return self.boots(s, side, x, f)
        sole = self.sole
        upper = self.shoe
        base = self.white if self.style not in ("Max", "Kai") else self.ink
        # Slightly projecting rounded toe, cupsole, moulded heel counter.
        f.box((x, -0.053, -2.015), (1.095, 1.29, 0.103), sole, 0.044, steps=4)
        f.box((x, -0.055, -1.933), (1.092, 1.288, 0.142), self.white, 0.052, steps=4)
        f.box((x, -0.049, -1.749), (1.04, 1.174, 0.329), base, 0.092, steps=5)
        f.box((x, -0.123, -1.812), (1.054, 1.132, 0.173), upper, 0.069, steps=4)
        f.box((x, 0.483, -1.727), (1.054, 0.151, 0.323), upper, 0.051)
        f.box((x, 0.567, -1.693), (0.235, 0.028, 0.309), self.sole, 0.014)
        f.box((x, 0.589, -1.63), (0.128, 0.025, 0.225), self.pop, 0.011)
        band(f, x, -1.549, 1.049, 1.055, 0.186, upper, 0.054)
        band(f, x, -1.48, 1.059, 1.067, 0.05, base, 0.021)
        f.box((x, -0.575, -1.617), (0.493, 0.159, 0.355), upper, 0.061)
        f.box((x, -0.657, -1.497), (0.218, 0.02, 0.073), self.pop, 0.01)
        if self.style in ("Leo", "Kai", "Zoe"):
            for j in range(2):
                z = -1.58 - 0.104 * j
                dy = (-0.018 + 0.006 * j) * s
                f.box(
                    (x, -0.665, z),
                    (0.781, 0.059, 0.089),
                    self.shoe if self.style == "Kai" else self.white,
                    0.023,
                    (0, dy, 0),
                )
                f.box((x + s * 0.29, -0.695, z + dy), (0.126, 0.024, 0.061), self.pop, 0.011)
            if self.style == "Zoe":
                star(f, x, -0.695, -1.81, 0.074, self.white, 4)
            for j in range(2):
                f.box(
                    (x + 0.527 * s, -0.045 + j * 0.221, -1.668),
                    (0.031, 0.126, 0.184),
                    self.pop if j == 0 else upper,
                    0.013,
                    (-0.514, 0, 0),
                )
            return f.finish()
        for i in (-1, 1):
            f.box((x + i * 0.298, -0.608, -1.622), (0.135, 0.095, 0.269), upper, 0.04, (0, i * 0.135, 0))
        for i in range(3):
            z = -1.569 - i * 0.069
            w = 0.253 + i * 0.022
            for sign in (-1, 1):
                f.ball((x + w * sign, -0.661, z), (0.066, 0.022, 0.066), self.sole, n=12)
            cord(
                f,
                [
                    (x - w, -0.666, z),
                    (x - w * 0.5, -0.717, z + 0.021),
                    (x + w * 0.5, -0.717, z - 0.012),
                    (x + w, -0.666, z),
                ],
                0.021,
                self.white,
            )
        if self.style == "Max":
            star(f, x, -0.692, -1.81, 0.074, self.dark)
        for i in range(2):
            f.box((x + 0.524 * s, -0.056 + i * 0.177, -1.678), (0.035, 0.076, 0.212), upper, 0.015, (-0.48, 0, 0))
        f.finish()

    def sleeves(self, s, side):
        x = s * 1.50
        f = Form(self.a, side + " cuff", side + "LowerArm")
        m = self.dark if self.style not in ("Kai", "Leo") else self.grey if self.style == "Kai" else self.light
        band(f, x, 0.387, 1.042, 1.063, 0.226, m, 0.043)
        if self.style == "Hero":
            band(f, x, 0.448, 1.054, 1.075, 0.029, self.body, 0.012)
            band(f, x, 0.485, 1.054, 1.075, 0.019, self.light, 0.008)
        elif self.style in ("Max", "Ivy", "Zoe", "Finn"):
            for z in (0.348, 0.427):
                band(f, x, z, 1.057, 1.076, 0.038, self.white if self.style != "Ivy" else self.light, 0.013)
        elif self.style == "Leo":
            band(f, x, 0.548, 1.067, 1.085, 0.137, self.dark, 0.034)
            band(f, x, 0.639, 1.048, 1.054, 0.086, self.light, 0.021)
            f.box((x + s * 0.54, 0, 0.592), (0.026, 0.178, 0.234), self.body, 0.012)
            f.ball((x + s * 0.558, 0, 0.612), (0.032, 0.077, 0.077), self.gold, n=12)
        elif self.style == "Kai":
            band(f, x, 0.45, 1.057, 1.071, 0.041, self.ink, 0.015)
        if self.style == "Max" and s == 1:
            # Faceted sports watch with inset dial, applied baton indices and hands.
            band(f, x, 0.594, 1.055, 1.076, 0.174, self.gold, 0.026)
            for i in (-1, 1):
                band(f, x, 0.594 + i * 0.074, 1.067, 1.089, 0.027, self.sole, 0.009)
            for i in range(-5, 6):
                f.box((x + i * 0.081, -0.548, 0.594), (0.068, 0.034, 0.124), self.gold, 0.011)
            f.ball((x, -0.58, 0.59), (0.426, 0.144, 0.426), self.gold, n=32)
            f.ball((x, -0.63, 0.59), (0.349, 0.081, 0.349), self.ink, n=32)
            for j in range(12):
                a = j * pi / 6
                f.box(
                    (x + sin(a) * 0.136, -0.664, 0.59 + cos(a) * 0.136),
                    (0.012, 0.021, 0.031),
                    self.gold,
                    0.004,
                    (0, a, 0),
                )
            for a in (0.96, -1.1):
                f.box(
                    (x + sin(a) * 0.05, -0.679, 0.59 + cos(a) * 0.05),
                    (0.015, 0.016, 0.119),
                    self.white,
                    0.005,
                    (0, a, 0),
                )
        if self.style in ("Finn", "Kai"):
            band(f, x, 0.779, 1.016, 1.019, 0.136, self.white if self.style == "Finn" else self.grey)
        if self.style == "Zoe":
            f.box((s * 2.002, 0, 0.763), (0.024, 0.188, 0.603), self.white, 0.009)
        f.finish()
        f = Form(self.a, side + " sleeve trims", side + "UpperArm")
        if self.style == "Hero":
            if s == -1:
                f.box((s * 2.006, -0.007, 1.55), (0.055, 0.512, 0.391), self.dark, 0.026)
                for j in range(3):
                    f.box(
                        (s * 2.04, -0.118 + j * 0.121, 1.55),
                        (0.021, 0.065, 0.201),
                        self.pop if j == 2 else self.white,
                        0.009,
                        (-0.39, 0, 0),
                    )
            for z, h, m in [(1.273, 0.069, self.dark), (1.349, 0.027, self.light)]:
                band(f, x, z, 1.023, 1.026, h, m, 0.011)
        if self.style == "Max":
            for z, h, m in [(1.289, 0.043, self.dark), (1.421, 0.163, self.dark), (1.55, 0.042, self.white)]:
                band(f, x, z, 1.034, 1.035, h, m, 0.017)
            for j in range(3):
                star(f, x + (j - 1) * 0.201, -0.524, 1.423, 0.074, self.light)
        if self.style == "Leo":
            band(f, x, 1.735, 1.026, 1.026, 0.129, self.pop)
            band(f, x, 1.608, 1.028, 1.028, 0.051, self.white, 0.017)
            band(f, x, 1.526, 1.024, 1.024, 0.042, self.light, 0.015)
        if self.style == "Ivy":
            band(f, x, 1.289, 1.037, 1.04, 0.073, self.light)
            band(f, x, 1.401, 1.025, 1.027, 0.034, self.dark, 0.014)
        if self.style == "Finn":
            band(f, x, 1.557, 1.027, 1.031, 0.235, self.white)
            band(f, x, 1.347, 1.027, 1.031, 0.084, self.light)
        if self.style == "Zoe":
            f.box((s * 2.002, 0, 1.49), (0.024, 0.188, 0.888), self.white, 0.009)
            band(f, x, 1.841, 1.026, 1.029, 0.185, self.light, 0.043)
            panel(
                f,
                [(x - 0.468, 1.774), (x + 0.468, 1.774), (x + 0.468, 1.648), (x - 0.468, 1.648)],
                -0.508,
                self.white,
                0.027,
            )
        if self.style == "Kai":
            band(f, x, 1.217, 1.051, 1.067, 0.14, self.dark)
            band(f, x, 1.164, 1.057, 1.073, 0.028, self.pop, 0.01)
            if s == 1:
                f.box((x + 0.31, -0.521, 1.254), (0.143, 0.039, 0.192), self.white, 0.016)
                f.box((x + 0.31, -0.542, 1.263), (0.083, 0.012, 0.081), self.pop, 0.005)
        f.finish()

    def hem(self):
        f = Form(self.a, "Ribbed waist", "LowerTorso")
        m = self.dark
        band(f, 0, 0.104, 2.025, 1.055, 0.221, m, 0.041)
        if self.style in ("Ivy", "Max", "Zoe"):
            for z in (0.067, 0.151):
                band(f, 0, z, 2.036, 1.066, 0.033, self.light if self.style == "Ivy" else self.white, 0.012)
        elif self.style == "Hero":
            band(f, 0, 0.162, 2.042, 1.071, 0.023, self.body, 0.009)
            f.box((0.659, -0.539, 0.131), (0.173, 0.025, 0.159), self.pop, 0.011)
            f.box((0.664, -0.554, 0.121), (0.099, 0.012, 0.029), self.white, 0.005)
        elif self.style in ("Finn", "Kai", "Leo"):
            band(f, 0, 0.034, 2.036, 1.065, 0.047, self.white, 0.014)
        f.finish()

    def hero(self):
        a = self.a
        f = Form(a, "Pullover · hood")
        # Continuous fold over the nape, wrapping into a dropped V.
        f.ball((0, 0.426, 1.821), (1.568, 0.59, 0.572), self.dark)

        def half(s):
            p = bez((0, 0.63, 2.096), (s * 0.514, 0.63, 2.096), (s * 0.736, 0.485, 2.109), (s * 0.724, 0.059, 2.058))
            p += bez(p[-1], (s * 0.714, -0.343, 2.01), (s * 0.571, -0.486, 1.951), (s * 0.342, -0.547, 1.851))[1:]
            p += bez(p[-1], (s * 0.174, -0.595, 1.782), (s * 0.064, -0.551, 1.775), (0, -0.551, 1.775))[1:]
            return p

        path = half(-1) + list(reversed(half(1)))[1:-1]
        # Three yarn colours share one closed surface. The piping follows its weave.
        n = 32
        verts = []
        for i, p in enumerate(path):
            tangent = (path[(i + 1) % len(path)] - path[i - 1]).normalized()
            up = Vector((0, 0, 1))
            outer = tangent.cross(up).normalized()
            sky = outer.cross(tangent)
            r = 0.139 + 0.024 * cos(2 * pi * i / len(path))
            for j in range(n):
                theta = 2 * pi * j / n
                verts.append(p + r * (sky * cos(theta) + outer * sin(theta)))
        rings = [[f.bm.verts.new(p) for p in verts[i : i + n]] for i in range(0, len(verts), n)]
        for i, row in enumerate(rings):
            last = rings[i - 1]
            for j in range(n):
                face = f.bm.faces.new((last[j - 1], last[j], row[j], row[j - 1]))
                face.smooth = True
                face.material_index = f.shade(self.light if j == 4 else self.dark if 11 <= j <= 21 else self.body)
        f.finish()
        f = Form(a, "Pullover · drawcord")
        for s in (-1, 1):
            x = s * 0.252
            z = 1.744
            f.ball((x, -0.601, z), (0.124, 0.07, 0.124), self.dark)
            f.tube(arc((x, -0.638, z), (0.044, 0, 0), (0, 0, 0.044), 22), 0.013, self.steel)
            y = 1.188 + 0.053 * s
            cord(
                f,
                [(x, -0.65, z), (x * 1.14, -0.692, 1.63), (x * 0.95, -0.57, 1.377), (x * 1.09, -0.557, y)],
                0.027,
                self.white,
            )
            f.box((x * 1.09, -0.56, y - 0.031), (0.068, 0.063, 0.133), self.pop, 0.024)
            f.box((x * 1.09, -0.56, y - 0.074), (0.072, 0.067, 0.024), self.ink, 0.009)
        f.finish()
        f = Form(a, "Pullover · kangaroo pouch")
        points = [(-0.695, 0.226), (0.695, 0.226), (0.695, 0.425), (0.46, 0.778), (-0.46, 0.778), (-0.695, 0.425)]
        panel(f, points, -0.526, self.dark, 0.076, 0.02)
        panel(f, [(x * 0.98, 0.482 + (z - 0.482) * 0.944) for x, z in points], -0.567, self.body, 0.037, 0.016)
        for s in (-1, 1):
            f.box((s * 0.56, -0.581, 0.589), (0.059, 0.046, 0.446), self.light, 0.015, (0, -s * 0.59, 0))
        for z, w in [(0.283, 1.253), (0.72, 0.778)]:
            f.box((0, -0.59, z), (w, 0.009, 0.012), self.dark, 0.003)
        f.finish()
        f = Form(a, "Pullover · paper plane")

        def plane(f, x, y, z, w, back=False):
            def tri(points, m):
                offset = 0 if m == self.light else 0.004 if m == self.dark else 0.009
                f.patch([(x + i * w, z + j * w) for i, j in points], y, (0.037 if not back else 0.021) + offset, m)

            tri([(-0.52, 0.045), (0.5, 0.376), (-0.208, -0.111)], self.white)
            tri([(-0.148, -0.152), (0.5, 0.376), (0.108, -0.317)], self.white)
            tri([(-0.205, -0.128), (0.324, 0.242), (-0.167, -0.305)], self.light)
            tri([(-0.165, -0.313), (-0.123, -0.193), (-0.057, -0.236)], self.dark)

        plane(f, 0.014, -0.515, 1.101, 0.436)
        path = bez((-0.375, -0.516, 0.995), (-0.50, -0.517, 0.783), (-0.227, -0.517, 0.88), (-0.099, -0.517, 1.01), 27)
        for j in range(0, 27, 5):
            f.tube(path[j : j + 3], 0.009, self.white, n=7)
        f.finish()
        f = Form(a, "Book bag · straps")
        blue = material("Bag · indigo", "24314D")
        storm = material("Bag · storm", "3B5175")
        web = material("Bag · webbing", "162037", 0.79)
        for s in (-1, 1):
            x = s * 0.773
            # Padded loops over both shoulders, wrapping to the top of the case.
            pts = bez((x, 0.673, 1.671), (x, 0.595, 2.248), (x, -0.619, 2.207), (x, -0.581, 1.831))
            pts += bez(pts[-1], (x * 0.976, -0.583, 1.636), (x * 0.882, -0.573, 1.20), (x * 0.97, -0.568, 0.961))[1:]
            f.tube(pts, 0.137, web, 16, axis=(1, 0, 0), depth=0.51)
            for k in (-1, 1):
                f.tube([p + Vector((k * 0.094, 0, 0)) for p in pts], 0.018, storm)
            f.box((x * 0.967, -0.583, 1.383), (0.194, 0.11, 0.737), blue, 0.049, (0, s * 0.029, 0))
            f.box((x * 0.98, -0.53, 0.783), (0.14, 0.08, 0.598), web, 0.027, (0, -s * 0.137, 0))
            f.box((x * 0.957, -0.604, 1.079), (0.27, 0.114, 0.197), self.ink, 0.043)
            f.box((x * 0.957, -0.664, 1.079), (0.203, 0.023, 0.131), self.steel, 0.01)
            f.box((x * 0.957, -0.684, 1.079), (0.122, 0.032, 0.144), web, 0.009)
            f.box((x * 0.978, -0.601, 0.873), (0.125, 0.051, 0.172), blue, 0.018)
            f.box((x * 0.978, -0.618, 0.812), (0.131, 0.048, 0.053), self.pop, 0.014)
            for j in range(5):
                f.box((x * 0.965 + s * 0.066, -0.64, 1.225 + j * 0.087), (0.014, 0.007, 0.042), storm, 0.003)
        f.finish()
        f = Form(a, "Book bag · main case")
        f.box((0, 0.783, 1.01), (1.866, 0.824, 1.99), blue, 0.253, steps=6)
        f.box((0, 0.902, 1.016), (1.874, 0.591, 1.916), web, 0.231, steps=6)
        f.box((0, 0.944, 1.016), (1.862, 0.571, 1.907), storm, 0.217, steps=6)
        f.box((0, 0.937, 0.203), (1.869, 0.591, 0.36), blue, 0.147, steps=5)
        f.box((0, 1.197, 0.658), (1.589, 0.376, 0.913), blue, 0.16, steps=5)
        f.box((0, 1.269, 0.607), (1.531, 0.288, 0.765), storm, 0.122, steps=5)
        f.box((0, 1.41, 0.84), (1.379, 0.032, 0.056), web, 0.014)
        f.box((0, 1.415, 0.89), (1.376, 0.043, 0.039), self.body, 0.018)
        for x, y, z in [(-0.483, 1.45, 0.84), (0.955, 0.93, 1.54)]:
            f.box((x, y, z), (0.098, 0.067, 0.092), self.steel, 0.02)
            f.box((x + 0.014, y + 0.026, z - 0.106), (0.084, 0.049, 0.183), self.pop, 0.016, (0, -0.099, 0))
        f.box((0, 1.228, 1.481), (0.562, 0.051, 0.485), blue, 0.024, (0, 0.785, 0))
        plane(f, 0.0, 1.259, 1.488, 0.453, True)
        f.box((0.0, 1.422, 0.573), (0.523, 0.027, 0.161), self.pop, 0.013)
        for k in (-1, 1):
            f.box((k * 0.117, 1.442, 0.57), (0.029, 0.011, 0.106), blue, 0.005, (0, 0.264, 0))
        cord(
            f,
            [(-0.331, 0.827, 1.826), (-0.325, 0.864, 2.314), (0.325, 0.864, 2.314), (0.331, 0.827, 1.826)],
            0.05,
            web,
        )
        f.finish()

    def max(self):
        f = Form(self.a, "Varsity jacket")
        # Purple knit collar and V inset, gold-edged placket, offset slant pockets.
        panel(f, [(-0.611, 1.966), (0.611, 1.966), (0, 1.161)], -0.516, self.dark, 0.043)
        panel(f, [(-0.49, 1.952), (0.49, 1.952), (0, 1.291)], -0.541, self.ink, 0.026)
        f.box((0, -0.522, 0.752), (0.161, 0.069, 1.115), self.light, 0.024)
        for s in (-1, 1):
            f.tube(
                bez(
                    (s * 0.543, 0.389, 1.951),
                    (s * 0.783, 0.283, 2.085),
                    (s * 0.729, -0.346, 2.115),
                    (s * 0.523, -0.536, 1.909),
                ),
                0.099,
                self.dark,
                n=14,
            )
            for dx, w, m, y in [(0, 0.106, self.dark, -0.543), (0.017, 0.036, self.white, -0.572)]:
                f.box((s * (0.299 + dx), y, 1.566), (w, 0.046, 0.905), m, 0.014, (0, s * 0.644, 0))
            f.box((s * 0.643, -0.526, 0.611), (0.133, 0.061, 0.571), self.dark, 0.019, (0, s * 0.52, 0))
            f.box((s * 0.653, -0.558, 0.608), (0.046, 0.021, 0.527), self.white, 0.009, (0, s * 0.52, 0))
        for j in range(4):
            z = 0.314 + j * 0.241
            f.ball((0, -0.566, z), (0.081, 0.037, 0.081), self.gold, n=16)
        f.finish()
        f = Form(self.a, "Varsity · monogram")
        letter = [
            (-0.22, -0.18),
            (-0.22, 0.19),
            (-0.104, 0.19),
            (0, 0.039),
            (0.104, 0.19),
            (0.22, 0.19),
            (0.22, -0.18),
            (0.094, -0.18),
            (0.094, -0.016),
            (0, -0.135),
            (-0.094, -0.016),
            (-0.094, -0.18),
        ]
        for size, y, m in [(1.135, -0.521, self.white), (1, -0.545, self.dark)]:
            panel(f, [(0.606 + x * size, 1.316 + z * size) for x, z in letter], y, m, 0.029, 0.006)
        panel(
            f,
            [
                (0.474, 1.581),
                (0.435, 1.726),
                (0.539, 1.663),
                (0.606, 1.779),
                (0.681, 1.663),
                (0.776, 1.726),
                (0.74, 1.581),
            ],
            -0.521,
            self.dark,
        )
        for j in (-1, 0, 1):
            star(f, -0.649 + j * 0.165, -0.516, 1.35 + 0.057 * (j == 0), 0.088 if j else 0.107, self.dark)
        # Back has a large double appliqué crown.
        points = [
            (-0.59, 1.459),
            (-0.259, 1.208),
            (0, 1.608),
            (0.259, 1.208),
            (0.59, 1.459),
            (0.472, 0.817),
            (-0.472, 0.817),
        ]
        for k, y, m in [(1, 0.521, self.dark), (0.789, 0.544, self.light)]:
            panel(f, [(x * k, 1.143 + (z - 1.143) * k) for x, z in points], y, m, 0.027)
        f.box((0, 0.521, 0.733), (0.921, 0.049, 0.071), self.dark, 0.019)
        star(f, 0, 0.565, 1.081, 0.146, self.dark)
        f.finish()
        f = Form(self.a, "Number one · chain")
        for s in (-1, 1):
            # Seat the end link in the inner neck facing.
            f.tube(
                bez(
                    (s * 0.404, -0.541, 1.955),
                    (s * 0.449, -0.514, 1.985),
                    (s * 0.536, -0.438, 2.01),
                    (s * 0.566, -0.336, 1.979),
                ),
                0.023,
                self.gold,
            )
            path = bez(
                (s * 0.404, -0.541, 1.955),
                (s * 0.375, -0.635, 1.653),
                (s * 0.19, -0.652, 1.486),
                (0, -0.652, 1.398),
                13,
            )
            for i, (p, q) in enumerate(zip(path, path[1:])):
                axis = (q - p).normalized()
                side = Vector((axis.z, 0, -axis.x)).normalized()
                f.tube(
                    arc((p + q) * 0.5, axis * 0.044, (side if i % 2 else Vector((0, 1, 0))) * 0.026, 14),
                    0.012,
                    self.gold,
                    7,
                )
        f.ball((0, -0.647, 1.278), (0.283, 0.091, 0.283), self.gold, n=28)
        f.ball((0, -0.683, 1.278), (0.219, 0.048, 0.219), self.dark, n=26)
        star(f, 0, -0.712, 1.278, 0.113, self.light)
        f.finish()

    def leo(self):
        f = Form(self.a, "Sunrise · undershirt")
        f.box((0, -0.508, 1.069), (0.919, 0.042, 1.859), self.white, 0.018)
        f.tube(arc((0, -0.542, 1.964), (0.423, 0, 0), (0, 0, 0.214), 28, pi, 2 * pi), 0.029, self.pop)
        # A woven sunset patch with three bands across the water.
        panel(
            f,
            [(0.313 * cos(i * pi / 32), 1.014 + 0.313 * sin(i * pi / 32)) for i in range(33)],
            -0.541,
            self.pop,
            0.016,
            0.005,
        )
        for i in range(7):
            a = pi * (i + 1) / 8
            f.box(
                (0.369 * cos(a), -0.544, 1.014 + 0.369 * sin(a)),
                (0.027, 0.016, 0.077),
                self.light,
                0.007,
                (0, pi / 2 - a, 0),
            )
        for i, (w, m) in enumerate([(0.689, self.body), (0.557, self.light), (0.311, self.dark)]):
            f.box((0, -0.546, 0.954 - i * 0.088), (w, 0.021, 0.056), m, 0.01)
        f.finish()
        f = Form(self.a, "Camp shirt · collar and plackets")
        for s in (-1, 1):
            f.box((s * 0.448, -0.554, 1.064), (0.107, 0.099, 1.807), self.dark, 0.03)
            f.box((s * 0.474, -0.596, 1.053), (0.078, 0.042, 1.762), self.body, 0.016)
            for i in range(6):
                f.ball(
                    (s * 0.475, -0.62, 0.324 + 0.235 * i),
                    (0.061, 0.026, 0.061),
                    self.gold if s == -1 else self.dark,
                    n=12,
                )
            pts = [(0.287, 1.955), (0.612, 2.039), (0.891, 1.728), (0.632, 1.768), (0.675, 1.578), (0.482, 1.637)]
            panel(f, [(x * s, z) for x, z in pts], -0.579, self.dark, 0.082, 0.021)
            panel(f, [(x * s, z + 0.026) for x, z in pts], -0.62, self.light, 0.046, 0.015)
            f.box((s * 0.729, -0.519, 1.187), (0.337, 0.051, 0.364), self.dark, 0.025)
            f.box((s * 0.729, -0.545, 1.166), (0.309, 0.041, 0.305), self.body, 0.019)
            f.box((s * 0.729, -0.573, 1.341), (0.359, 0.049, 0.095), self.light, 0.023)
            f.ball((s * 0.729, -0.602, 1.328), (0.051, 0.023, 0.051), self.gold, n=12)
        for z, h, m in [(1.77, 0.126, self.pop), (1.64, 0.044, self.white), (1.547, 0.05, self.light)]:
            f.box((0, 0.507, z), (1.931, 0.025, h), m, 0.011)
        f.finish()

    def ivy(self):
        f = Form(self.a, "School cardigan · collar")
        panel(f, [(-0.647, 1.96), (0.647, 1.96), (0, 0.973)], -0.519, self.white, 0.052)
        for s in (-1, 1):
            for dx, w, y, m in [(0, 0.179, -0.551, self.dark), (0.008, 0.066, -0.579, self.light)]:
                f.box(((0.348 + dx) * s, y, 1.416), (w, 0.048, 1.257), m, 0.021, (0, 0.567 * s, 0))
            panel(
                f,
                [(x * s, z) for x, z in [(0.016, 1.926), (0.391, 2.016), (0.596, 1.754), (0.257, 1.536)]],
                -0.562,
                self.white,
                0.097,
            )
            # Folded ribbon and tails.
            panel(
                f,
                [
                    (x * s, z)
                    for x, z in [(0.04, 1.743), (0.261, 1.392), (0.139, 1.404), (0.061, 1.308), (0.021, 1.579)]
                ],
                -0.618,
                self.dark,
            )
            f.ball((s * 0.139, -0.652, 1.679), (0.337, 0.102, 0.196), self.body, (0, s * -0.384, 0))
            f.ball((s * 0.162, -0.69, 1.679), (0.213, 0.042, 0.084), self.dark, (0, s * -0.384, 0))
        f.box((0, -0.726, 1.668), (0.146, 0.138, 0.152), self.dark, 0.044)
        f.ball((0, -0.794, 1.665), (0.099, 0.046, 0.1), self.gold)
        f.box((0, -0.521, 0.568), (0.177, 0.065, 0.742), self.dark, 0.023)
        for j in range(3):
            f.ball((0, -0.564, 0.335 + 0.235 * j), (0.099, 0.052, 0.099), self.gold)
        # Embroidered diamonds.
        for j in range(6):
            x = (j - 2.5) * 0.303
            m = self.light if j % 2 == 0 else self.dark
            panel(f, [(x - 0.15, 0.746), (x, 1.01), (x + 0.15, 0.746), (x, 0.482)], -0.512, m, 0.018, 0.004)
            for s in (-1, 1):
                f.box((x, -0.531, 0.755), (0.012, 0.008, 0.552), self.white, 0.003, (0, s * 0.508, 0))
        f.finish()

    def finn(self):
        f = Form(self.a, "Rugby shirt")
        for z, h, m in [(1.557, 0.234, self.white), (1.347, 0.083, self.light), (0.779, 0.134, self.white)]:
            band(f, 0, z, 2.017, 1.03, h, m, 0.016)
        f.box((0, -0.542, 1.685), (0.20, 0.045, 0.528), self.dark, 0.021)
        for j in range(3):
            f.ball((0.007, -0.571, 1.49 + j * 0.144), (0.062, 0.029, 0.062), self.white, n=14)
        for s in (-1, 1):
            panel(
                f,
                [(s * x, z) for x, z in [(0.029, 1.85), (0.445, 2.031), (0.701, 1.847), (0.255, 1.67)]],
                -0.548,
                self.white,
                0.123,
                0.026,
            )
        f.box((0.622, -0.553, 1.511), (0.401, 0.074, 0.425), self.dark, 0.032)
        f.box((0.622, -0.598, 1.511), (0.334, 0.039, 0.334), self.body, 0.016)
        f.ball((0.707, -0.627, 1.594), (0.09, 0.034, 0.09), self.pop)
        panel(
            f,
            [(0.471, 1.418), (0.575, 1.591), (0.65, 1.486), (0.695, 1.543), (0.776, 1.418)],
            -0.633,
            self.white,
            0.022,
        )
        f.finish()

    def zoe(self):
        f = Form(self.a, "Track top · yoke")
        for s in (-1, 1):
            panel(f, [(s * x, z) for x, z in [(0, 1.467), (0.93, 1.84), (0.93, 1.932), (0, 1.93)]], -0.513, self.light)
            for dz, h, m in [(0, 0.143, self.white), (-0.143, 0.047, self.dark)]:
                panel(
                    f,
                    [(s * x, z + dz) for x, z in [(0, 1.277), (0.958, 1.639), (0.958, 1.639 + h), (0, 1.277 + h)]],
                    -0.541,
                    m,
                )
            panel(
                f,
                [(s * x, z) for x, z in [(0, 1.30), (0.958, 1.639), (0.958, 1.79), (0, 1.451)]],
                0.517,
                self.white,
            )
            panel(
                f,
                [(s * x, z) for x, z in [(0, 1.451), (0.958, 1.79), (0.958, 1.934), (0, 1.934)]],
                0.516,
                self.light,
            )
            f.box((s * 0.563, -0.526, 0.653), (0.089, 0.053, 0.541), self.dark, 0.021, (0, s * 0.664, 0))
            f.box((s * 0.575, -0.551, 0.655), (0.022, 0.022, 0.508), self.light, 0.009, (0, s * 0.664, 0))
        band(f, 0, 1.945, 1.346, 1.149, 0.233, self.dark, 0.091)
        band(f, 0, 2.021, 1.366, 1.178, 0.059, self.white, 0.025)
        f.box((0, -0.562, 1.076), (0.097, 0.066, 1.926), self.dark, 0.031)
        f.box((0, -0.604, 1.076), (0.032, 0.024, 1.913), self.white, 0.01)
        for j in range(28):
            f.box((0.006 * (-1) ** j, -0.621, 0.242 + j * 0.06), (0.052, 0.019, 0.018), self.steel, 0.007)
        f.box((0, -0.64, 1.846), (0.105, 0.092, 0.112), self.gold, 0.033)
        f.tube(arc((0, -0.675, 1.737), (0.077, 0, 0), (0, 0, 0.077), 22), 0.021, self.gold)
        # Heart crest.
        for s in (-1, 1):
            f.ball((0.577 + 0.069 * s, -0.546, 1.263), (0.198, 0.062, 0.197), self.white)
        panel(f, [(0.414, 1.235), (0.741, 1.235), (0.577, 1.067)], -0.545, self.white)
        star(f, 0.577, -0.585, 1.238, 0.087, self.pop, 4)
        f.finish()

    def kai(self):
        f = Form(self.a, "Orbit tee")
        f.tube(arc((0, -0.5, 1.972), (0.635, 0, 0), (0, 0, 0.293), 40, pi, 2 * pi), 0.068, self.dark)
        f.tube(arc((0, -0.555, 1.972), (0.624, 0, 0), (0, 0, 0.267), 40, pi, 2 * pi), 0.018, self.pop)
        f.tube(arc((0, 0.50, 1.965), (0.605, 0, 0), (0, 0, 0.105), 28, pi, 2 * pi), 0.048, self.dark)
        star(f, 0, 0.514, 1.587, 0.148, self.pop, 4, 0.28)
        # Inlaid ringed planet, tilted rings split in depth across the disc.
        f.ball((-0.028, -0.516, 1.027), (0.868, 0.062, 0.868), self.dark, n=42)
        f.ball((0.009, -0.544, 1.056), (0.784, 0.049, 0.784), self.light, n=42)
        f.tube(arc((0, -0.573, 1.056), (0.634, 0, 0.227), (-0.063, -0.034, 0.177), 60), 0.04, self.pop, 12)
        f.tube(arc((0, -0.579, 1.056), (0.681, 0, 0.242), (-0.078, -0.041, 0.217), 60, 0, pi * 1.23), 0.009, self.white)
        f.ball((0.145, -0.579, 1.263), (0.139, 0.021, 0.081), self.pop, (0, -0.39, 0))
        for x, z, r in [
            (-0.533, 1.417, 0.102),
            (-0.728, 1.276, 0.041),
            (0.559, 0.679, 0.092),
            (0.699, 0.82, 0.039),
            (-0.488, 0.56, 0.052),
        ]:
            star(f, x, -0.526, z, r, self.white, 4, 0.296)
        f.finish()


def outfit(a, style):
    Clothes(a, style)
