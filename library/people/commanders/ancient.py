"""Caesar (laurel wreath, embossed cuirass) and Hannibal (horsehair crest, bronze bands)."""

import random
from math import cos, pi, sin
from math import radians as rad

from mathutils import Vector as V

from library.people.commanders.smith import SIDES, curve, mix, steps
from library.people.commanders.tailoring import beard, belt, boots, cape, disk, hair, star, stud


def laurel(g):
    g.place("Head", "Corona triumphalis")

    def at(a):
        u = sin(a)
        v = -cos(a)
        r = 0.751 / (u**4 + v**4) ** 0.25
        return V((r * u, r * v, 3.008 + 0.097 * cos(a) + 0.056 * sin(a * 2) ** 2))

    for s in (-1, 1):
        g.tube("shade", [at(s * (0.19 + 3.01 * t)) for t in steps(42)], 0.046, normal=(0, 0, 1))
        g.tube("gold", [at(s * (0.19 + 3.01 * t)) + V((0, 0, 0.027)) for t in steps(42)], 0.034, normal=(0, 0, 1))
        for i in range(10):
            a = s * (0.476 + 0.282 * i)
            normal = V((sin(a), -cos(a), 0))
            for j in (1, -1):
                root = at(a)
                point = at(a - s * (0.328 if j == 1 else 0.275)) + V((0, 0, 0.206 if j == 1 else -0.117))
                if i == 0:
                    point.z += 0.072
                tangent = (point - root).normalized()
                u = tangent.cross(normal).normalized()
                v = u.cross(tangent).normalized()
                rings = []
                mid = []
                for t in steps(9):
                    p = mix(root, point, t) + normal * (0.077 * sin(t * pi) + 0.052 * t)
                    w = (0.093 if j == 1 else 0.071) * (0.037 + sin(t * pi) ** 0.86)
                    rings.append([p - u * w, p + v * w * 0.438, p + u * w, p - v * w * 0.285])
                    mid.append(p + v * w * 0.407)
                g.loft("gold" if (j == 1 or i % 2 == 0) else "sun", rings, sharp=24)
                g.tube("sun", mid, 0.008)
            if i % 2 == 0:
                g.ball("gold", at(a) + normal * 0.078, (0.059,) * 3)
    g.ball("gold", (0, 0.762, 2.95), (0.135, 0.112, 0.117))
    for s in (-1, 1):
        g.strip(
            "red",
            curve((0, 0.776, 2.94), (s * 0.194, 0.827, 2.707), (s * 0.104, 0.772, 2.433), (s * 0.212, 0.806, 2.19)),
            0.115,
            normal=(0, 1, 0),
        )


def pteruges(g, roman=True):
    # Split the apron at the hips. Each half follows the thigh in a saddle.
    for s, side in SIDES:
        g.place(side + "UpperLeg", "Pteruges")
        x = s * 0.50
        if roman:
            g.box("wine", (x, 0, -0.205), (1.004, 1.052, 0.781), 0.052)
        else:
            g.box("deep", (x, -0.128, -0.134), (1.004, 0.798, 0.638), 0.051)
        if roman:
            g.box("red", (x, 0, -0.468), (1.02, 1.088, 0.321), 0.038)
            g.box("sun", (x, 0, -0.586), (1.028, 1.096, 0.036), 0.009)
        for j in range(4):
            cx = s * (0.134 + 0.255 * j)
            h = -0.44 + 0.042 * j if roman else -0.383 + 0.036 * j
            col = ("ox", "hide") if roman else ("patina", "hide")
            for k, (w, z, y) in enumerate(((0.121, h - 0.083, -0.589), (0.107, h + 0.166, -0.662))):
                g.plate(
                    col[k] if roman or not k else "brass",
                    y,
                    [(cx - w, 0.258), (cx + w, 0.258), (cx + w, z + 0.059), (cx, z), (cx - w, z + 0.059)],
                    0.085,
                    0.014,
                )
                g.tube(
                    "gold" if roman else "copper",
                    [
                        (cx - w + 0.012, y - 0.006, z + 0.086),
                        (cx, y - 0.006, z + 0.037),
                        (cx + w - 0.012, y - 0.006, z + 0.086),
                    ],
                    0.012,
                )
                stud(g, cx, y - 0.012, z + 0.139, 0.033 if not k else 0.046, "gold" if roman else "copper")
        for u in (-0.41, -0.14, 0.14, 0.41):
            g.box("hide" if roman else "patina", (1.032 * s, u, -0.084), (0.094, 0.246, 0.765), 0.031)
            g.badge("gold", (1.092 * s, u, -0.344), 0.043, 0.032, axis=(s, 0, 0))


def arms(g, roman):
    metal, edge, lining = ("gold", "sun", "red") if roman else ("brass", "copper", "deep")
    for s, side in SIDES:
        x = 1.5 * s
        g.place(side + "UpperArm", "Shoulder lames")
        g.box(lining, (x, 0, 1.639), (1.024, 1.043, 0.653), 0.073)
        if roman:
            g.box("red", (x, 0, 1.94), (1.066, 1.131, 0.23), 0.102)
            g.box("gold", (x, 0, 1.887), (1.078, 1.142, 0.054), 0.02)
            for i in range(5):
                cx = x + (i - 2) * 0.204
                z = 1.41 - 0.057 * cos(i * pi * 0.5 - pi)
                g.plate(
                    "ox",
                    -0.553,
                    [(cx - 0.096, 1.902), (cx + 0.096, 1.902), (cx + 0.096, z), (cx, z - 0.047), (cx - 0.096, z)],
                    0.108,
                    0.019,
                )
                stud(g, cx, -0.561, z + 0.077, 0.037, "gold")
                g.box("ox", (s * 2.013, (i - 2) * 0.209, 1.654), (0.078, 0.186, 0.454), 0.028)
        else:
            for j in range(3):
                z = 1.453 + 0.21 * j
                w = 1.035 + 0.035 * j
                g.box("patina", (x, 0, z), (w, 1.095 + j * 0.024, 0.279), 0.067)
                g.box(metal, (x, 0, z + 0.022), (w + 0.019, 1.114 + j * 0.024, 0.228), 0.068)
                g.box(edge, (x, 0, z - 0.073), (w + 0.022, 1.122 + j * 0.024, 0.042), 0.018)
                for k in (-1, 1):
                    stud(g, x + k * 0.392, -0.562 - j * 0.012, z + 0.025, 0.036, edge)
        g.box(lining, (x, 0, 1.309), (1.043, 1.076, 0.105), 0.024)
        g.box(edge, (x, 0, 1.313), (1.05, 1.089, 0.041), 0.016)
        g.place(side + "LowerArm", "Vambrace")
        g.box("ox" if roman else "patina", (x, 0, 0.609), (1.048, 1.045, 0.59), 0.051)
        for i in (-1, 1):
            g.box(metal, (x, 0, 0.607 + i * 0.247), (1.073, 1.079, 0.115), 0.036)
            g.box(edge, (x, 0, 0.605 + i * 0.215), (1.083, 1.083, 0.029), 0.009)
        for i in range(3):
            cx = x + (i - 1) * 0.233
            g.plate(
                metal,
                -0.54,
                [(cx - 0.101, 0.774), (cx + 0.101, 0.774), (cx + 0.101, 0.45), (cx - 0.101, 0.45)],
                0.041,
                0.014,
            )
            if i == 1:
                g.plate(
                    "ruby" if roman else "jade",
                    -0.565,
                    [(cx, 0.723), (cx + 0.073, 0.611), (cx, 0.498), (cx - 0.073, 0.611)],
                    0.038,
                    0.009,
                )
            else:
                for z in (0.506, 0.706):
                    stud(g, cx, -0.552, z, 0.025, edge)


def sandals(g):
    for s, side in SIDES:
        x = 0.5 * s
        g.place(side + "Foot", "Caliga")
        g.box("dark", (x, -0.047, -1.991), (1.034, 1.194, 0.126), 0.047)
        g.box("hide2", (x, -0.043, -1.923), (1.03, 1.181, 0.065), 0.027)
        g.box("skin", (x, -0.033, -1.806), (1.006, 1.136, 0.247), 0.067)
        for j in (-1, 0, 1):
            g.box("hide", (x + 0.315 * j, -0.574, -1.803), (0.118, 0.115, 0.244), 0.032)
            stud(g, x + 0.315 * j, -0.636, -1.86, 0.025, "gold")
        g.box("hide", (x, 0, -1.71), (1.024, 1.057, 0.128), 0.036)
        g.place(side + "LowerLeg", "Leg bindings")
        for z in (-1.677, -0.951):
            g.box("hide", (x, 0, z), (1.025, 1.04, 0.134), 0.031)
            g.box("gold", (x, 0, z + 0.012), (1.035, 1.055, 0.035), 0.01)
        for j in (-1, 1):
            g.strip(
                "hide2" if j == 1 else "hide",
                [(x - 0.488 * j, -0.539 - j * 0.012, -1.682), (x + 0.488 * j, -0.539 - j * 0.012, -0.96)],
                0.118,
                0.043,
            )
            g.strip("hide", [(x + j * 0.51, -0.47, -1.67), (x + j * 0.51, 0.47, -0.958)], 0.114, 0.035, (j, 0, 0))
        disk(g, x, -0.588, -1.311, 0.121, "gold", "shade")


def roman_plate(g):
    g.place("UpperTorso", "Lorica musculata")
    g.box("shade", (0, 0, 1.165), (2.018, 1.065, 1.601), 0.068)
    g.box("gold", (0, -0.069, 1.171), (2.016, 1.095, 1.582), 0.068)
    for s in (-1, 1):
        # Embossed, paired muscles with curved lower edges and a central groove.
        for j in range(3):
            u = 0.369 - 0.026 * j
            z = 0.615 + 0.205 * j
            g.plate(
                "gold",
                -0.709,
                [(s * 0.008, z - 0.093), (s * u, z - 0.069), (s * (u + 0.092), z + 0.124), (s * 0.015, z + 0.097)],
                0.148,
                0.057,
            )
            g.tube("shade", [(s * 0.463, -0.636, z + 0.048), (s * 0.873, -0.636, z + 0.183)], 0.024)
            g.tube("sun", [(s * 0.463, -0.639, z + 0.074), (s * 0.873, -0.639, z + 0.209)], 0.017)
        rows = []
        for t in steps(27):
            x = 0.009 + 0.937 * t
            z = 1.145 + 0.133 * t**4 + 0.046 * (1 - t) ** 4
            d = sin(pi * t) ** 0.66
            rows.append(
                [
                    (s * x, y, w)
                    for y, w in (
                        (-0.573, z),
                        (-0.661 - 0.067 * d, z),
                        (-0.692 - 0.096 * d, z + 0.077),
                        (-0.694 - 0.106 * d, 1.599),
                        (-0.641 - 0.08 * d, 1.83),
                        (-0.58, 1.897),
                    )
                ]
            )
        g.loft("gold", rows, 0.019, sharp=43)
        g.tube(
            "sun",
            [
                (
                    s * (0.009 + 0.937 * t),
                    -0.692 - 0.069 * sin(pi * t) ** 0.66,
                    1.16 + 0.133 * t**4 + 0.046 * (1 - t) ** 4,
                )
                for t in steps(32)
            ],
            0.019,
        )
        # Wing feathers of the legion's eagle
        for j in range(4):
            z = 1.635 - 0.089 * j
            x = 0.681 - 0.094 * j
            g.plate(
                "sun" if j % 2 == 0 else "shade",
                -0.809,
                [(s * 0.076, z - 0.057), (s * x, z + 0.098), (s * (x - 0.091), z - 0.006), (s * 0.057, z - 0.16)],
                0.049,
                0.011,
            )
    g.plate("shade", -0.843, [(-0.16, 1.313), (0, 1.674), (0.16, 1.313), (0, 1.207)])
    star(g, 0, -0.865, 1.505, 0.201, "sun", 8, 0.55)
    disk(g, 0, -0.92, 1.525, 0.101)
    g.tube("sun", curve((-0.734, -0.765, 1.876), (0, -0.866, 1.62), (0.734, -0.765, 1.876)), 0.041)


def caesar(g):
    hair(g, "roman")
    laurel(g)
    cape(g, "red", "gold")
    roman_plate(g)
    arms(g, True)
    pteruges(g)
    sandals(g)
    g.place("UpperTorso", "Paludamentum")
    for s in (-1, 1):
        path = curve(
            (s * 1.292, 0.615, 1.875),
            (s * 1.092, 0.294, 2.38),
            (s * 0.924, -0.806, 2.143),
            (s * 0.784, -0.807, 1.773),
        )
        rings, cord = [], []
        for i, p in enumerate(path):
            tangent = path[min(len(path) - 1, i + 1)] - path[max(0, i - 1)]
            n = tangent.cross(V((1, 0, 0))).normalized()
            rings.append(
                [p + V((q, 0, 0)) + n * d for q, d in ((-0.23, 0), (0.23, 0), (0.23, -0.121), (-0.23, -0.121))]
            )
            cord.append(p + V((s * 0.139, 0, 0)) + n * 0.008)
        g.loft("red", rings, 0.021)
        g.tube("royal", cord, 0.024, normal=(1, 0, 0))
        disk(g, s * 0.817, -0.857, 1.771, 0.2)
        g.box("red", (s * 0.59, -0.555, 1.952), (0.592, 0.261, 0.155), 0.069)
    g.place("LowerTorso", "Cingulum")
    belt(g, 0.381, "ox", "gold", 0.255, 0.73, 0.542)
    g.box("red", (0, -0.756, 0.38), (1.991, 0.051, 0.131), 0.021)
    for s in (-1, 1):
        for j in range(4):
            stud(g, s * (0.317 + 0.186 * j), -0.793, 0.38, 0.032)
    disk(g, 0, -0.823, 0.381, 0.196)
    star(g, 0, -0.902, 0.381, 0.079, "sun", 5)


def punic_helm(g):
    g.place("Head", "Punic helmet")
    g.bands(
        "brass",
        [
            (0, 0, 2.911, 0.81, 0.785),
            (0, 0, 3.043, 0.822, 0.792),
            (0, 0, 3.23, 0.739, 0.717),
            (0, 0, 3.407, 0.547, 0.528),
            (0, 0, 3.515, 0.278, 0.267),
            (0, 0, 3.555, 0.055, 0.051),
        ],
        p=2.57,
    )
    for z, col, w, d, h in (
        (2.886, "patina", 0.832, 0.806, 0.134),
        (2.876, "copper", 0.849, 0.829, 0.046),
        (2.983, "gold", 0.844, 0.815, 0.047),
    ):
        g.bands(col, [(0, 0, z, w, d), (0, 0, z + h, w, d)], p=2.7, b=0.012)
    for j in range(24):
        a = j * pi / 12
        r = 0.842 / (abs(sin(a)) ** 2.7 + abs(cos(a)) ** 2.7) ** (1 / 2.7)
        g.ball("gold", (sin(a) * r, -cos(a) * r * 0.972, 2.953), (0.023,) * 3, n=10)
    for s in (-1, 1):
        outline = [
            (s * x, -0.658 + 0.41 * (x - 0.54), z)
            for x, z in (
                (0.53, 2.923),
                (0.826, 2.946),
                (0.882, 2.451),
                (0.698, 2.164),
                (0.607, 2.268),
                (0.661, 2.495),
            )
        ]
        g.panel("brass", outline, 0.203, 0.031, (s * 0.31, -0.951, 0))
        g.tube("copper", [V(p) + V((0, -0.013, 0)) for p in outline[1:]], 0.021, normal=(s, 0, 0))
        disk(g, s * 0.714, -0.631, 2.764, 0.104, "copper", "patina")
        g.tube(
            "gold",
            curve(
                (s * 0.115, -0.786, 3.03),
                (s * 0.356, -0.632, 3.205),
                (s * 0.155, -0.39, 3.64),
                (s * 0.124, 0.124, 3.54),
            ),
            0.031,
        )
        g.tube(
            "copper",
            [
                (s * 0.826, 0, 2.996),
                (s * 0.748, 0, 3.235),
                (s * 0.553, 0, 3.413),
                (s * 0.269, 0, 3.522),
                (s * 0.108, 0, 3.55),
            ],
            0.034,
        )
        g.strip(
            "patina",
            [
                (s * 0.816, -0.271, 2.927),
                (s * 0.758, -0.301, 2.457),
                (s * 0.612, -0.284, 2.12),
                (s * 0.342, -0.369, 2.054),
            ],
            0.162,
            0.094,
            (s, 0, 0),
        )
        g.ball("gold", (s * 0.766, -0.028, 3.208), (0.063,) * 3)
    # Crescent and turquoise above the brow
    g.plate(
        "gold",
        -0.848,
        [
            (-0.255, 3.195),
            (-0.109, 3.102),
            (0, 3.083),
            (0.109, 3.102),
            (0.255, 3.195),
            (0.193, 3.019),
            (0, 2.891),
            (-0.193, 3.019),
        ],
        0.159,
        0.013,
    )
    disk(g, 0, -0.854, 3.188, 0.106, "gold", "jade")
    # Crest follows an arched bronze socket, flaring into a fan in profile.
    g.place("Head", "Horsehair crest")

    def at(t, u):
        a = rad(-61 + 156 * t)
        r = 0.657 + 0.624 * u
        return V((0, 0.02 + r * sin(a) + u * 0.16, 2.954 + r * cos(a) - 0.123 * u * t))

    path = [at(t, 0) for t in steps(40)]
    g.tube("patina", path, 0.116, 0.156, normal=(1, 0, 0))
    for s in (-1, 1):
        g.tube("copper", [p + V((s * 0.139, 0, 0)) for p in path], 0.044, normal=(1, 0, 0))
        for t in steps(10):
            g.ball("gold", at(t, 0) + V((s * 0.18, 0, 0)), (0.022,) * 3, n=10)
    rng = random.Random(44)
    g.palette("crest", "11444c", 0.67)
    g.palette("crestLit", "19838a", 0.58)
    for i in range(43):
        t = i / 42
        for j in (-1, 0, 1):
            h = rng.uniform(0.945, 1.052)
            x = j * 0.078
            c = rng.choice(("crest", "teal", "teal", "crestLit"))
            g.tube(
                c,
                [at(t, k * h) + V((x * (1 + 0.479 * sin(k * 2)), 0.037 * k * k, 0)) for k in steps(14)],
                lambda k: (0.048 + 0.025 * sin(k * 2.35)) * (1 - 0.89 * k**18),
                lambda k: (0.065 + 0.023 * sin(k * 2.9)) * (1 - 0.84 * k**19),
                (1, 0, 0),
                n=9,
            )


def hannibal(g):
    hair(g, "punic")
    beard(g)
    punic_helm(g)
    cape(g, "teal", "gold", True)
    arms(g, False)
    pteruges(g, False)
    g.place("UpperTorso", "Bronze cuirass")
    g.box("patina", (0, 0, 1.187), (2.02, 1.126, 1.604), 0.084)
    for j in range(4):
        z = 0.53 + j * 0.277
        g.plate(
            "brass",
            -0.639,
            [(x, z + t) for x, t in ((-0.998, 0.489), (0.998, 0.489), (0.986, 0.166), (0, -0.018), (-0.986, 0.166))],
            0.11,
            0.043,
        )
        g.tube("copper", [(-0.957, -0.654, z + 0.196), (0, -0.654, z + 0.026), (0.957, -0.654, z + 0.196)], 0.023)
        for s in (-1, 1):
            stud(g, s * 0.838, -0.651, z + 0.257, 0.034, "gold")
    g.plate(
        "teal", -0.725, [(-0.748, 1.952), (0.748, 1.952), (0.469, 1.255), (0, 0.887), (-0.469, 1.255)], 0.139, 0.037
    )
    for s in (-1, 1):
        g.tube("copper", [(s * 0.73, -0.741, 1.911), (s * 0.449, -0.741, 1.276), (0, -0.741, 0.931)], 0.037)
        g.tube("gold", [(s * 0.627, -0.743, 1.911), (s * 0.378, -0.743, 1.342), (0, -0.743, 1.032)], 0.014)
        disk(g, s * 0.801, -0.753, 1.792, 0.177, "copper", "jade")
    # Sign of Tanit
    g.plate("gold", -0.772, [(-0.212, 1.202), (0, 1.593), (0.212, 1.202)], 0.049, 0.009)
    g.tube(
        "sun",
        [(-0.284, -0.795, 1.636), (-0.247, -0.795, 1.531), (0.247, -0.795, 1.531), (0.284, -0.795, 1.636)],
        0.035,
    )
    disk(g, 0, -0.811, 1.694, 0.122, "gold", "jade")
    g.place("LowerTorso", "Bronze belt")
    belt(g, 0.4, "deep", "copper", 0.243, 0.759, 0.546)
    for s in (-1, 1):
        for j in range(4):
            x = s * (0.332 + 0.18 * j)
            g.plate(
                "brass",
                -0.78,
                [(x - 0.082, 0.32), (x + 0.082, 0.32), (x + 0.082, 0.483), (x - 0.082, 0.483)],
                0.05,
                0.021,
            )
            stud(g, x, -0.795, 0.402, 0.031)
    disk(g, 0, -0.805, 0.404, 0.205, "copper", "jade")
    for s, side in SIDES:
        boots(g, side, s, "copper", "dark", -0.842)
        g.place(side + "LowerLeg", "Greaves")
        x = s * 0.5
        g.plate(
            "brass",
            -0.581,
            [
                (x - 0.458, -0.963),
                (x, -0.818),
                (x + 0.458, -0.963),
                (x + 0.391, -1.597),
                (x, -1.733),
                (x - 0.391, -1.597),
            ],
            0.095,
            0.045,
        )
        g.tube("copper", [(x - 0.43, -0.591, -0.986), (x, -0.591, -0.865), (x + 0.43, -0.591, -0.986)], 0.021)
        g.plate("copper", -0.607, [(x - 0.115, -1.132), (x, -0.922), (x + 0.115, -1.132), (x, -1.665)], 0.04, 0.012)
        for j in (-1, 1):
            for z in (-1.077, -1.485):
                stud(g, x + 0.301 * j, -0.589, z, 0.035, "gold")
