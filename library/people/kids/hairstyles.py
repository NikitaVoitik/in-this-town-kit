"""The haircut of every kid, round the middle of the head."""

import random
from math import cos, pi, radians, sin

from mathutils import Vector

from library.people.kids.character import material
from library.people.kids.forms import Form, arc, bez

# shadow, body, light, reflected streak
DYES = {
    "Hero": ("301C24", "49242A", "633329", "834331"),
    "Max": ("A74D1D", "E88626", "FFBA41", "FFE481"),
    "Leo": ("1D111A", "2D1B25", "412331", "593334"),
    "Ivy": ("25152E", "3E2248", "583063", "864882"),
    "Finn": ("78281C", "B03B17", "DC5A23", "FF8C36"),
    "Zoe": ("1B101E", "29192E", "43233A", "62374A"),
    "Kai": ("0C1229", "151F3C", "253960", "375487"),
}


def polar(deg, z, extra=0.0):
    a = radians(deg)
    r = 0.625 / (sin(a) ** 4 + cos(a) ** 4) ** 0.25 + extra
    return Vector((r * sin(a), -r * cos(a), z))


class Cut:
    def __init__(self, a, style):
        self.a = a
        self.style = style
        self.rng = random.Random(list(DYES).index(style) + 191)
        self.m = [
            material(a.name + " · hair " + str(i), c, 0.46 + 0.03 * (2 - i), 0, 0.29) for i, c in enumerate(DYES[style])
        ]
        self.f = Form(a, "Hair · base", "Head", a.HC)
        self.base()
        self.f.finish()
        self.f = Form(a, "Hair · locks", "Head", a.HC)
        getattr(self, style.lower())()
        self.f.finish()

    def base(self):
        # A rounded superellipse under the locks, with a much lower nape.
        def edge(deg):
            d = abs(deg)
            a = min(1.0, max(0.0, (d - 39) / 27))
            b = min(1.0, max(0.0, (d - 86) / 40))
            return 0.34 - 0.48 * a - 0.145 * b + 0.025 * cos(radians(deg * 7))

        rings = []
        for rad, h, t in [
            (0.09, 0.65, 0),
            (0.55, 0.65, 0),
            (0.81, 0.598, 0),
            (0.935, 0.51, 0),
            (0.987, 0.398, 0),
            (1.0, 0.345, 0),
            (1.0, 0.345, 0.55),
            (1.0, 0.345, 0.94),
            (0.98, 0.345, 1),
            (0.75, 0.345, 0.9),
        ]:
            row = []
            for j in range(72):
                d = -180 + 5 * j
                x, y, _ = polar(d, 0)
                row.append((x * rad, y * rad, h + (edge(d) - h) * t))
            rings.append(row)
        self.f.rings(rings, self.m[0])

    def lock(self, p, q, r, e, width, tone=1, axis=(1, 0, 0), depth=0.58, twist=0, streak=False, round_tip=0.0):
        """A clump has a convex cross-section and a fine crest on its lit side."""
        path = bez(p, q, r, e, 16)

        def taper(t):
            return width * (0.55 + 0.45 * min(1.0, t * 4) ** 0.75) * max(0.012, 1 - (t**2.5)) ** 0.81 + round_tip * t**3

        self.f.tube(path, taper, self.m[tone], n=10, axis=axis, depth=depth, twist=twist)
        if streak:
            lo = self.rng.choice((4, 5, 6))
            hi = self.rng.choice((11, 12, 13, 14))
            shine = []
            for k in range(lo, hi + 1):
                t = k / 16
                T = (path[k + 1] - path[k - 1]).normalized()
                u = Vector(axis)
                u = (u - T * T.dot(u)).normalized()
                v = T.cross(u)
                if v.y > 0.05:
                    v = -v
                shine.append(path[k] + (v * depth * 0.938 - u * 0.24) * taper(t))
            self.f.tube(shine, lambda t: (0.03 + sin(pi * t) ** 0.82) * width * 0.091, self.m[min(tone + 1, 3)], n=7)

    def back(self, length=0.38, puff=0.11, step=12, sweep=9, short=False):
        for s in (-1, 1):
            for _j, d in enumerate(range(49, 180, step)):
                a = d * s
                tip = min(1.0, (d - 43) / 47) * length + self.rng.uniform(-0.06, 0.035)
                axis = (cos(radians(a)), sin(radians(a)), 0)
                extra = puff * self.rng.uniform(0.86, 1.27)
                bend = a + s * sweep
                t = self.rng.choice([0, 1, 1, 1, 2])
                self.lock(
                    polar(a - 10 * s, 0.53, -0.26),
                    polar(a, 0.66, extra * 0.74),
                    polar(bend * 0.45 + a * 0.55, 0.202, extra),
                    polar(bend, -tip, 0.018 if short else extra * 0.74),
                    0.123 if step < 14 else 0.168,
                    t,
                    axis,
                    0.56,
                )
                if not short:
                    self.lock(
                        polar(a, 0.66, -0.42),
                        polar(a, 0.77, -0.064),
                        polar(a + s * 4, 0.58, extra * 1.35),
                        polar(bend, 0.06 - tip * 0.48, extra * 1.36),
                        0.17,
                        self.rng.choice((1, 1, 2)),
                        axis,
                        0.60,
                    )

    def hero(self):
        self.back(0.345, 0.101, 13, 8)
        # Choppy fringe with a small break above the raised eyebrow.
        for x, z, bend, w, tone in [
            (-0.68, 0.016, -0.68, 0.132, 1),
            (-0.49, 0.147, -0.565, 0.151, 2),
            (-0.343, 0.239, -0.337, 0.153, 1),
            (-0.165, 0.187, -0.197, 0.168, 1),
            (0.103, 0.227, -0.039, 0.158, 2),
            (0.355, 0.265, 0.182, 0.148, 1),
            (0.592, 0.122, 0.49, 0.171, 2),
            (0.728, -0.016, 0.677, 0.142, 1),
        ]:
            y = -0.735 + 0.27 * abs(x) ** 2.1
            self.lock(
                (x * 0.55 - 0.085, 0.14, 0.56),
                (x * 0.78 - 0.135, -0.421, 0.95),
                (bend, -0.876 + 0.32 * abs(x) ** 2, 0.58),
                (x, y, z),
                w,
                tone,
                streak=True,
            )
        for x, z, ext, t in [
            (-0.802, 0.309, -0.56, 1),
            (-0.57, 0.356, -0.38, 2),
            (-0.369, 0.276, -0.28, 1),
            (-0.013, 0.253, -0.21, 2),
            (0.31, 0.336, 0.043, 1),
            (0.57, 0.438, 0.23, 2),
            (0.84, 0.24, 0.601, 1),
        ]:
            self.lock(
                (-0.15 + 0.48 * x, 0.19, 0.54),
                (ext - 0.18, -0.33, 1.14 + 0.095 * sin(x * 8)),
                (ext, -0.935 + 0.20 * abs(x), 0.59),
                (x, -0.831 + 0.34 * x * x, z),
                0.134,
                t,
                streak=True,
            )
        for x, z, d in [
            (-0.72, 0.538, -0.39),
            (-0.502, 0.309, -0.13),
            (-0.117, 0.428, -0.07),
            (0.236, 0.503, -0.04),
            (0.703, 0.31, 0.254),
            (0.773, 0.61, 0.41),
        ]:
            self.lock(
                (d, 0.22, 0.52),
                (d - 0.122, -0.246, 1.025),
                (d + 0.014, -0.754, 0.797),
                (x, -0.755 + 0.377 * x * x, z),
                0.122,
                self.rng.choice((1, 2)),
                streak=True,
            )
        for x, z in [(-0.555, 0.08), (-0.279, 0.251), (0.207, 0.243), (0.462, 0.201)]:
            self.lock(
                (x - 0.125, -0.33, 0.672),
                (x - 0.158, -0.791, 0.71),
                (x - 0.061, -0.789, 0.419),
                (x, -0.720 + 0.19 * x * x, z),
                0.057,
                1,
                streak=True,
            )
        for x, z, d in [
            (-0.765, 0.519, -0.357),
            (-0.49, 0.309, -0.09),
            (-0.218, 0.389, 0.102),
            (0.172, 0.296, 0.113),
            (0.676, 0.448, 0.037),
        ]:
            # Fine over-locks break up the part and the squared off crown.
            self.lock(
                (0.049, 0.16, 0.51),
                (d - 0.046, -0.258, 1.22),
                (x * 0.71, -0.886 + 0.239 * x * x, 0.77),
                (x, -0.838 + 0.266 * x * x, z),
                0.095,
                1 if x < 0 else 2,
                streak=True,
            )
        # Two bent tufts form an asymmetric cowlick, visible above the silhouette.
        self.lock(
            (-0.1, 0.18, 0.52),
            (-0.06, -0.11, 0.96),
            (0.328, 0.04, 1.13),
            (0.507, 0.09, 0.957),
            0.105,
            1,
            (0, 1, 0),
            0.7,
        )
        self.lock(
            (-0.1, 0.15, 0.57),
            (-0.17, 0.08, 0.966),
            (-0.425, 0.042, 1.04),
            (-0.481, 0.08, 0.929),
            0.086,
            2,
            (0, 1, 0),
            0.7,
        )
        for s in (-1, 1):
            self.lock(
                (s * 0.44, -0.13, 0.53),
                (s * 0.781, -0.346, 0.601),
                (s * 0.672, -0.475, 0.09),
                (s * 0.584, -0.452, -0.224),
                0.105,
                1,
                (0, 1, 0),
            )
            self.lock(
                (s * 0.55, -0.11, 0.38),
                (s * 0.742, -0.281, 0.22),
                (s * 0.763, -0.24, 0.03),
                (s * 0.858, -0.267, 0.067),
                0.084,
                1,
                (0, 1, 0),
            )

    def max(self):
        self.back(0.217, 0.03, 12, 17, True)
        # Combed sides. The quiff is swept back in a continuous S from the widow's peak.
        for s in (-1, 1):
            for j in range(5):
                self.lock(
                    (0.46 * s, -0.446, 0.28 + 0.06 * j),
                    (0.76 * s, -0.492, 0.47 + 0.036 * j),
                    (0.696 * s, 0.054, 0.17 + 0.094 * j),
                    (0.602 * s, 0.548, 0.02 + 0.11 * j),
                    0.098,
                    1 + j % 2,
                    (0, 0, 1),
                    0.6,
                )
            self.lock(
                (s * 0.5, -0.35, 0.46),
                (s * 0.694, -0.39, 0.345),
                (s * 0.60, -0.515, 0.03),
                (s * 0.603, -0.402, -0.113),
                0.091,
                1,
                (0, 1, 0),
            )
        # Swept pomp, with a streak breaking over the left temple.
        for j in range(8):
            x = (j - 3.5) * 0.136
            rise = 1.006 - 0.42 * (x - 0.06) ** 2
            self.lock(
                (x, -0.437, 0.387),
                (x - 0.098, -0.93 + 0.37 * x * x, rise),
                (x + 0.26, 0.045, rise + 0.008),
                (x * 0.90 + 0.076, 0.676, 0.353),
                0.162,
                2 if j % 3 else 1,
                (1, 0, 0),
                0.78,
                streak=True,
            )
        for j in range(-3, 4):
            x = 0.134 * j
            self.lock(
                (x - 0.093, 0.023, 0.738),
                (x + 0.15, 0.382, 0.906),
                (x + 0.048, 0.728, 0.623),
                (x - 0.004, 0.651, 0.204 - 0.08 * cos(j * 1.62)),
                0.129,
                1 if j % 3 == 0 else 2,
                (1, 0, 0),
                0.593,
            )
        for j in range(6):
            y = 0.10 * j
            self.lock(
                (0.5, 0.36 - y, 0.318),
                (0.91, 0.17 - y, 0.861),
                (0.01, 0.012 - y * 1.35, 1.251),
                (-0.681, -0.163 - y * 0.861, 0.468 + 0.036 * j),
                0.172,
                2 if j % 4 else 1,
                (0, 1, 0),
                0.75,
            )
        for j in range(5):
            x = 0.584 - 0.147 * j
            self.lock(
                (x, -0.446, 0.30 + 0.032 * j),
                (x + 0.057, -0.885, 0.611),
                (-0.269, -0.927, 1.093 - 0.089 * j),
                (-0.661 + 0.058 * j, -0.576, 0.593 - 0.052 * j),
                0.118,
                2 if j != 3 else 1,
                (0, 0, 1),
                0.7,
                streak=True,
            )
        self.lock(
            (0.136, -0.667, 0.675),
            (-0.398, -1.029, 0.964),
            (-0.699, -0.738, 0.453),
            (-0.344, -0.671, 0.185),
            0.141,
            2,
            streak=True,
        )
        self.lock(
            (0.304, -0.53, 0.614),
            (-0.16, -0.933, 0.874),
            (-0.51, -0.873, 0.527),
            (-0.324, -0.691, 0.293),
            0.083,
            2,
            streak=True,
        )
        self.lock(
            (0.34, -0.53, 0.615),
            (0.139, -0.78, 0.59),
            (-0.011, -0.773, 0.336),
            (0.114, -0.64, 0.279),
            0.058,
            2,
            streak=True,
        )

    def curl(self, c, r, tone, angle=0):
        """One short, offset spiral above a soft root."""
        x, y, z = c
        self.f.ball(c, (1.93 * r, 1.85 * r, 1.82 * r), self.m[tone], n=13)
        a = Vector((cos(angle), sin(angle), 0))
        b = Vector((0, 0, 1))
        n = Vector((sin(angle), -cos(angle), 0))
        path = []
        phase = self.rng.uniform(-1.88, 2.4)
        for j in range(18):
            t = j / 17
            v = phase + 1.79 * pi * t
            path.append(
                Vector(c) + (a * cos(v) + b * sin(v)) * (0.84 - 0.5 * t) * r + n * r * (0.29 + 0.59 * sin(t * pi / 2))
            )
        self.f.tube(
            path,
            lambda t: r * (0.39 + 0.17 * sin(t * pi)) * (1 - 0.83 * t**4),
            self.m[tone + (tone < 2 and self.rng.random() < 0.54)],
            8,
        )

    def leo(self):
        self.back(0.235, 0.02, 14, 2, True)
        for ring, count, z, r, offset in [
            (0, 18, 0.309, 0.163, -0.009),
            (1, 15, 0.53, 0.213, -0.045),
            (2, 12, 0.724, 0.201, -0.202),
            (3, 6, 0.789, 0.20, -0.39),
        ]:
            for j in range(count):
                d = (j + 0.45 * (ring % 2)) * 360 / count
                angle = radians(d)
                h = z - 0.23 * (1 - cos(angle)) * 0.65 + self.rng.uniform(-0.062, 0.062)
                if ring == 0 and cos(angle) > 0.695:
                    h += 0.154
                p = polar(d, h, offset + self.rng.uniform(-0.044, 0.009))
                self.curl(p, r * self.rng.uniform(0.9, 1.1), self.rng.choice((0, 0, 1, 1, 1, 1, 2)), angle)
        self.curl((0.03, 0.024, 0.783), 0.237, 1)
        for s in (-1, 1):
            self.curl((s * 0.595, -0.351, 0.145), 0.133, 1, s * 0.57)
            self.curl((s * 0.605, -0.257, 0.0), 0.103, 0, s * 0.97)
        self.curl((-0.117, -0.643, 0.398), 0.155, 1, -0.17)

    def ivy(self):
        # Rounded bob, a fan of short bangs, two daisy barrettes.
        for s in (-1, 1):
            for j, d in enumerate(range(44, 181, 11)):
                a = s * d
                axis = (cos(radians(a)), sin(radians(a)), 0)
                end = -0.502 + 0.066 * cos(radians(a)) + 0.018 * sin(j * 3.1)
                self.lock(
                    (s * 0.028, 0.081, 0.65),
                    polar(a, 0.939, -0.005),
                    polar(a, 0.154, 0.18),
                    polar(a + 3 * s, end, 0.053),
                    0.18,
                    1 if j % 3 else 2,
                    axis,
                    0.65,
                    round_tip=0.104,
                )
                self.lock(
                    polar(a, 0.63, -0.31),
                    polar(a, 0.704, 0.058),
                    polar(a, 0.014, 0.235),
                    polar(a + 5 * s, end + 0.008, 0.12),
                    0.108,
                    1 + j % 2,
                    axis,
                    0.53,
                    round_tip=0.033,
                )
            self.lock(
                (0.30 * s, -0.219, 0.632),
                (0.69 * s, -0.55, 0.429),
                (0.569 * s, -0.56, -0.24),
                (0.641 * s, -0.485, -0.555),
                0.122,
                1,
                streak=True,
            )
        for i in range(-4, 5):
            x = i * 0.124
            self.lock(
                (x * 0.38, 0.159, 0.64),
                (x * 0.64, -0.594, 0.906),
                (x - 0.076, -0.807 + 0.32 * x * x, 0.509),
                (x - 0.035, -0.663 + 0.32 * x * x, 0.232 + 0.123 * abs(x) + (0.029 if i % 2 else 0)),
                0.117,
                1 if i % 3 else 2,
                streak=True,
                round_tip=0.043,
            )
        self.f.finish()
        self.f = Form(self.a, "Daisy clips", "Head", self.a.HC)
        cream = material("Porcelain petals", "FFF9ED", 0.5)
        honey = material("Pollen", "FFA222", 0.4, 0.15)
        for x, y, z, r in [(0.527, -0.696, 0.326, 0.148), (0.674, -0.607, 0.153, 0.102)]:
            self.f.box((x, y + 0.067, z), (0.11, 0.149, 0.063), honey, 0.025)
            for i in range(6):
                a = i * pi / 3
                self.f.ball(
                    (x + cos(a) * r * 0.625, y, z + sin(a) * r * 0.625),
                    (r * 0.91, r * 0.48, r * 0.66),
                    cream,
                    (0, -a, 0),
                    n=14,
                )
            self.f.ball((x, y - 0.027, z), (r * 0.86, r * 0.56, r * 0.86), honey)

    def finn(self):
        self.back(0.35, 0.061, 12, 8, True)
        for s in (-1, 1):
            for j in range(4):
                self.lock(
                    (s * 0.49, -0.41 + j * 0.23, 0.456),
                    (s * 0.644, -0.37 + j * 0.23, 0.321),
                    (s * 0.729, -0.465 + j * 0.23, -0.131),
                    (s * (0.627 + 0.154 * (j % 2)), -0.452 + j * 0.26, -0.252 + 0.06 * (j % 2)),
                    0.144,
                    j % 2 + 1,
                    (0, 1, 0),
                )
        for j in range(-4, 5):
            x = j * 0.138
            self.lock(
                (x * 0.78 + 0.11, -0.376, 0.457),
                (x + 0.196, -0.723 + 0.38 * x * x, 0.54),
                (x + 0.098, -0.714 + 0.28 * x * x, 0.336),
                (x - 0.086, -0.685 + 0.30 * x * x, 0.175 + 0.068 * cos(7 * x)),
                0.111,
                1 + j % 2,
                streak=True,
            )
        # Keep every lock under the folded ribbing above its lower edge.
        for v in self.f.bm.verts:
            p = v.co - self.a.HC
            if p.z > 0.203:
                bound = 0.744 - 0.058 * min(1, (p.z - 0.203) / 0.094)
                k = min(1.0, bound / max(0.001, (p.x**4 + p.y**4) ** 0.25))
                v.co.x *= k
                v.co.y *= k
        self.f.finish()
        self.f = Form(self.a, "Ribbed watch cap", "Head", self.a.HC)
        pine = material("Pine wool", "176252", 0.8)
        rib = material("Pine ribbing", "24836A", 0.8)
        seam = material("Pine welt", "125144", 0.8)
        tag = material("Canvas tag", "FFF1C7")
        patch = material("Mountain stitch", "E66B30")
        levels = [
            (0.28, 0.99),
            (0.44, 1),
            (0.62, 0.95),
            (0.80, 0.84),
            (0.913, 0.69),
            (0.986, 0.465),
            (1.023, 0.21),
            (1.028, 0.018),
        ]

        def stitch(a, z, r):
            v = polar(a, 0, 0.117) * r
            return v + Vector((0.109 * max(0, z - 0.53), 0.14 * max(0, z - 0.53), z + 0.025 * v.y))

        self.f.rings([[stitch(a, z, r) for a in range(0, 360, 5)] for z, r in levels], pine)
        for a in range(0, 360, 10):
            self.f.tube([stitch(a, z, r) for z, r in levels[:-1]], 0.009, seam, 7)
        self.f.rings(
            [
                [stitch(a, z, r) for a in range(0, 360, 5)]
                for z, r in [
                    (0.297, 0.976),
                    (0.297, 1.014),
                    (0.316, 1.046),
                    (0.528, 1.043),
                    (0.555, 1.017),
                    (0.55, 0.925),
                ]
            ],
            rib,
        )
        for a in range(0, 360, 4):
            self.f.tube([stitch(a, 0.314, 1.037), stitch(a, 0.415, 1.043), stitch(a, 0.54, 1.038)], 0.0097, pine, 6)
        self.f.box((-0.25, -0.781, 0.406), (0.256, 0.046, 0.16), tag, 0.019, (0, 0, -0.045))
        self.f.patch(
            [(-0.35, 0.37), (-0.28, 0.455), (-0.234, 0.402), (-0.206, 0.437), (-0.156, 0.37)], -0.807, 0.008, patch
        )

    def zoe(self):
        for s in (-1, 1):
            for j in range(12):
                a = s * (51 + j * 11.7)
                self.lock(
                    polar(a, -0.127 - 0.162 * min(1, abs(a) / 110), -0.037),
                    polar(a, 0.295, 0.176),
                    (s * 0.531, 0.132 - 0.608 * cos(radians(a)), 0.63),
                    (s * 0.672, 0.068, 0.524),
                    0.162,
                    1 if j % 3 else 2,
                    (cos(radians(a)), sin(radians(a)), 0),
                    0.48,
                )
            # Locks drape down either side of the part and tuck behind the curls.
            for j in range(7):
                t = j / 6
                self.lock(
                    (s * 0.036, 0.176 - 0.459 * t, 0.581),
                    (s * (0.052 + 0.094 * t), -0.369 - 0.519 * t, 0.927 - 0.196 * t),
                    (s * (0.485 + 0.101 * t), -0.859 + 0.14 * t, 0.587 - 0.429 * t),
                    (s * 0.682, -0.34 + 0.084 * t, 0.429 - 0.487 * t),
                    0.147,
                    1 if j % 3 != 1 else 2,
                    (1, 0, 0),
                    0.69,
                    streak=(j % 3 == 0),
                )
            for j in range(5):
                self.lock(
                    (s * 0.048, 0.45 - j * 0.125, 0.53),
                    (s * 0.058, 0.47 - j * 0.125, 0.832),
                    (s * 0.32, 0.421 - j * 0.13, 0.776),
                    (s * 0.59, 0.147 - j * 0.102, 0.506),
                    0.106,
                    1 + j % 2,
                    (0, 1, 0),
                    0.62,
                )
            for j in range(3):
                self.lock(
                    (s * 0.024, 0.542, 0.043 + 0.112 * j),
                    (s * 0.038, 0.79, 0.407),
                    (s * 0.434, 0.716, 0.495),
                    (s * 0.59, 0.154, 0.565),
                    0.14,
                    1 + (j == 2),
                    (0, 0, 1),
                    0.638,
                )
            self.lock(
                (s * 0.055, -0.441, 0.603),
                (s * 0.093, -0.731, 0.483),
                (s * 0.274, -0.735, 0.164),
                (s * 0.562, -0.556, 0.245),
                0.112,
                1,
                (0, 0, 1),
                0.55,
                streak=True,
            )
            self.lock(
                (s * 0.479, -0.377, 0.388),
                (s * 0.732, -0.545, 0.166),
                (s * 0.437, -0.586, -0.057),
                (s * 0.649, -0.467, -0.186),
                0.074,
                1,
                (1, 0, 0),
                0.86,
            )
            center = Vector((s * 0.706, 0.041, 0.684))
            self.f.ball(center, (0.705, 0.734, 0.701), self.m[0])
            for i in range(13):
                angle = 2 * pi * i / 13
                c = center + Vector((sin(angle) * 0.245, cos(angle) * 0.241, 0.077 * sin(angle * 3)))
                self.curl(c, 0.171, 1 if i % 3 else 0, pi - angle)
            for i in range(6):
                self.curl(center + Vector((0.16 * sin(i * pi / 3), 0.15 * cos(i * pi / 3), 0.206)), 0.155, 1, i)
            band = material(self.a.name + " · hair elastic", "FF7772", 0.45)
            self.f.tube(arc((s * 0.58, 0.07, 0.513), (0.227 * s, 0, -0.16), (0, 0.317, 0)), 0.053, band)

    def kai(self):
        self.back(0.312, 0.115, 14, 16)
        for j in range(-4, 5):
            x = 0.14 * j
            self.lock(
                (x * 0.62 - 0.115, 0.21, 0.56),
                (x - 0.16, -0.491, 0.914),
                (x - 0.166, -0.874 + 0.32 * x * x, 0.47),
                (x + 0.104, -0.699 + 0.426 * x * x, 0.202 + 0.124 * abs(sin(x * 7))),
                0.164,
                1 + j % 2,
                streak=True,
            )
        for j in range(-4, 5):
            x = 0.163 * j
            self.lock(
                (x * 0.52 - 0.186, 0.157, 0.457),
                (x - 0.25, -0.24, 0.992),
                (x - 0.15, -0.59, 0.732),
                (x + 0.31, -0.633 + 0.20 * x * x, 0.372 + 0.196 * sin(j * 0.91)),
                0.15,
                1 + (j % 3 == 0),
                streak=True,
            )
        for i in range(7):
            x = 0.178 * i - 0.573
            self.lock(
                (x * 0.66 - 0.079, -0.04, 0.452),
                (x - 0.17, -0.364, 0.921),
                (x + 0.017, -0.39, 0.872),
                (x + 0.347, -0.37, 0.961 - 0.24 * abs(x) + 0.09 * sin(2 * i)),
                0.173,
                i % 2 + 1,
                (0, 1, 0),
                0.795,
            )
        for i in range(6):
            x = 0.20 * i - 0.545
            self.lock(
                (x - 0.08, -0.13, 0.53),
                (x - 0.14, -0.443, 0.891),
                (x - 0.001, -0.843, 0.732),
                (x + 0.267, -0.737 + 0.268 * x * x, 0.349 + 0.135 * sin(i * 2.7)),
                0.119,
                1 + i % 2,
                streak=True,
            )
        for s in (-1, 1):
            self.lock(
                (s * 0.412, -0.251, 0.46),
                (s * 0.766, -0.459, 0.376),
                (s * 0.586, -0.528, -0.046),
                (s * 0.56, -0.481, -0.277),
                0.131,
                1,
            )
        self.f.finish()
        self.f = Form(self.a, "Headphones", "Head", self.a.HC)
        rubber = material("Foam pads", "11132B", 0.81)
        shell = material("Cobalt ABS", "2F54CA", 0.28, 0.14)
        neon = material("Ice inlay", "5DEBF9", 0.33, 0.16)
        for width, h, r, m in [(0.869, 0.902, 0.101, rubber), (0.902, 0.944, 0.082, shell)]:
            p = bez((-width, 0.062, 0.109), (-width, 0.062, 0.761), (-0.676, 0.062, h), (0, 0.062, h), 22)
            path = p + [Vector((-v.x, v.y, v.z)) for v in reversed(p[:-1])]
            self.f.tube(path, r, m, 12, (0, 1, 0), 0.44)

        for s in (-1, 1):
            self.f.ball((s * 0.746, 0, -0.046), (0.29, 0.626, 0.626), rubber)
            self.f.ball((s * 0.852, 0, -0.046), (0.247, 0.58, 0.58), shell)
            self.f.tube(arc((s * 0.936, 0, -0.046), (0, 0.207, 0), (0, 0, 0.207)), 0.023, neon)
            self.f.ball((s * 0.963, 0, -0.046), (0.057, 0.307, 0.307), rubber)
            for j in range(3):
                self.f.box(
                    (s * 0.994, (j - 1) * 0.056, -0.046), (0.013, 0.025, 0.146 if j == 1 else 0.083), neon, 0.006
                )
