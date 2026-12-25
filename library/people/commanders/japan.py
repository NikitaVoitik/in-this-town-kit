"""The samurai: lacquered armour and a helmet with a crescent."""

from math import cos, pi, sin
from math import radians as rad

from mathutils import Vector as V

from library.people.commanders.smith import SIDES, circle, curve, rot, steps
from library.people.commanders.tailoring import belt, boots, disk, hair, stud


def mon(g, x, y, z, r):
    g.badge("black", (x, y, z), r, 0.083)
    g.rim("gold", (x, y - 0.008, z), r * 0.864, max(0.012, r * 0.054))
    for a in circle(5):
        g.ball(
            "gold",
            (x + sin(a) * r * 0.392, y - 0.004, z + cos(a) * r * 0.392),
            (r * 0.185, r * 0.056, r * 0.299),
            rot(0, a * 180 / pi),
            n=14,
        )
    stud(g, x, y - r * 0.046, z, r * 0.143, "sun")


def kabuto(g):
    g.place("Head", "Shikoro")
    # Flared overlapping neck plates, open at the front
    for j in range(4):
        z = 2.327 + 0.165 * j
        w = 1.148 - 0.082 * j
        rows = []
        for t in steps(48):
            a = rad(57 + t * 246)
            rows.append(
                [
                    V((sin(a) * r, -cos(a) * r * 0.863, h))
                    for r, h in ((w - 0.065, z), (w, z), (w - 0.052, z + 0.203), (w - 0.14, z + 0.203))
                ]
            )
        g.loft("lacquer" if j % 2 == 0 else "blood", rows, b=0.018)
        g.tube("gold" if j == 0 else "black", [row[1] for row in rows], 0.023, normal=(0, 0, 1))
        for i in range(1, 48, 3):
            p = rows[i][1]
            g.ball("gold", p + V((0, 0, 0.088)), (0.034,) * 3, n=10)
    g.place("Head", "Kabuto")

    def at(a, t):
        w = 0.877 * cos(t * 1.506)
        return V((sin(a) * w, -cos(a) * w * 0.958, 2.964 + 0.686 * sin(t * 1.506)))

    g.loft("black", [[at(a, t) for a in circle(64)] for t in steps(14)])
    for a in circle(14):
        path = [at(a, t) for t in steps(14)]
        g.tube("lacquer", path, 0.038, normal=(cos(a), sin(a), 0), n=12)
        for t in (0.205, 0.42):
            g.ball("gold", at(a, t), (0.047,) * 3, n=10)
    for w, z, c in ((0.196, 3.636, "gold"), (0.148, 3.691, "black"), (0.09, 3.734, "gold")):
        g.badge(c, (0, 0, z), w, 0.063, axis=(0, 0, 1))
    g.bands("lacquer", [(0, 0, 2.942, 0.917, 0.867), (0, 0, 3.073, 0.885, 0.852)], b=0.02)
    g.bands("gold", [(0, 0, 3.037, 0.898, 0.862), (0, 0, 3.071, 0.894, 0.862)], b=0.01)
    # Projecting visor with a dipped center, rolled black lip, gilt line.
    rows = []
    for t in steps(38):
        x = 2 * t - 1
        z = 2.924 + 0.071 * x * x
        rows.append(
            [
                (0.829 * x, y, h)
                for y, h in (
                    (-0.805 + 0.53 * x * x, z + 0.16),
                    (-1.003 + 0.496 * x * x, z),
                    (-1.003 + 0.496 * x * x, z - 0.052),
                    (-0.577 + 0.331 * x * x, z - 0.026),
                )
            ]
        )
    g.loft("lacquer", rows, b=0.021)
    g.tube("black", [r[2] for r in rows], 0.036)
    g.tube("gold", [r[1] for r in rows], 0.015)
    for s in (-1, 1):
        outline = [
            (s * x, z) for x, z in ((0.64, 2.961), (0.81, 3.003), (1.149, 3.162), (1.073, 2.728), (0.819, 2.595))
        ]
        g.plate("black", -0.57, outline, 0.213, 0.041)
        g.tube("gold", [(x, -0.572, z) for x, z in outline[1:]], 0.022)
        mon(g, s * 0.922, -0.596, 2.86, 0.139)
        g.strip("ox", [(s * 0.645, -0.379, 2.913), (s * 0.598, -0.428, 2.386), (s * 0.457, -0.49, 2.106)], 0.125, 0.079)
        for t in steps(6):
            p = (s * (0.621 - 0.054 * t), -0.489, 2.757 - 0.472 * t)
            g.ball("vermilion", p, (0.035, 0.037, 0.06), rot(0, 37 * s), n=10)
        # One continuous concave gold blade on each side.
        rows = []
        for t in steps(23):
            p = V((s * (0.02 + 1.123 * sin(t * 1.411)), -0.941 + 0.345 * t * t, 3.111 + 1.073 * t**1.859))
            w = 0.156 * (1 - t**2) + 0.005
            u = V((-s * sin(1.34 * t), 0, cos(1.34 * t)))
            rows.append([p + w * u, p + V((0, -0.52 * w, 0)), p - u * w, p + V((0, 0.39 * w, 0))])
        g.loft("gold", rows, sharp=26)
        g.tube("sun", [r[0] for r in rows], lambda t: 0.018 * (1 - t) + 0.003)
    mon(g, 0, -1.053, 3.136, 0.193)


def laces(g, x, y, z, col):
    for i in (-1, 1):
        g.rod(col, (x - 0.036, y - 0.003, z + i * 0.051), (x + 0.036, y - 0.003, z - i * 0.051), 0.015, n=9)


def samurai(g):
    hair(g, "ronin")
    kabuto(g)
    g.place("UpperTorso", "Dō")
    for i in range(5):
        z = 0.665 + 0.266 * i
        w = 1.004 - 0.013 * sin(i)
        g.box("black", (0, 0, z), (2 * w, 1.128, 0.311), 0.053)
        g.box("lacquer", (0, 0, z + 0.023), (2 * w + 0.018, 1.169, 0.223), 0.048)
        g.box("vermilion", (0, 0, z + 0.095), (2 * w + 0.024, 1.176, 0.041), 0.016)
        for x in (-0.87, -0.697, 0.697, 0.87):
            laces(g, x, -0.595, z, "gold" if i in (0, 4) else "rope")
    for s in (-1, 1):
        g.strip(
            "black",
            curve(
                (s * 0.779, 0.603, 1.654),
                (s * 0.779, 0.38, 2.344),
                (s * 0.615, -0.629, 2.162),
                (s * 0.521, -0.679, 1.622),
            ),
            0.202,
            0.112,
            (0, -1, 0.487),
            0.023,
        )
        g.tube("gold", [(s * 0.673, -0.672, 1.987), (s * 0.525, -0.714, 1.632)], 0.024)
        g.tube(
            "rope",
            curve(
                (s * 0.558, -0.702, 1.692),
                (s * 0.791, -0.715, 1.372),
                (s * 0.372, -0.671, 1.207),
                (0, -0.645, 1.197),
            ),
            0.042,
        )
        disk(g, s * 0.543, -0.731, 1.664, 0.117, "gold", "black")
    mon(g, 0, -0.776, 1.367, 0.424)
    g.place("LowerTorso", "Obi")
    belt(g, 0.429, "black", "gold", 0.264, 0.667)
    for t in (-1, 1):
        g.tube(
            "vermilion",
            curve(
                (-1.033, -0.68, 0.434 + 0.046 * t),
                (0.219, -0.742, 0.389 + 0.046 * t),
                (1.03, -0.68, 0.434 + 0.046 * t),
            ),
            0.036,
        )
        g.tube(
            "royal",
            curve((0, -0.757, 0.414), (t * 0.55, -0.836, 0.71), (t * 0.508, -0.789, 0.241), (0, -0.776, 0.423)),
            0.038,
        )
        g.tube("vermilion", curve((0, -0.765, 0.429), (t * 0.244, -0.839, 0.275), (t * 0.165, -0.842, 0.077)), 0.037)
        g.badge("gold", (t * 0.165, -0.842, 0.124), 0.062, 0.081, axis=(0, 0, 1))
        for j in range(6):
            a = j * pi / 3
            g.lock(
                "red",
                [
                    (t * 0.165, -0.842, 0.082),
                    (t * 0.165 + 0.062 * sin(a), -0.842 + 0.063 * cos(a), 0.024),
                    (t * 0.165 + 0.072 * sin(a), -0.842 + 0.074 * cos(a), -0.157),
                ],
                0.037,
            )
    disk(g, 0, -0.842, 0.414, 0.123, "gold", "black")
    for s, side in SIDES:
        x = 1.5 * s
        g.place(side + "UpperArm", "Sode")
        for i in range(4):
            z = 1.207 + 0.221 * i
            cx = x + s * (0.163 - 0.047 * i)
            w = 1.17 - 0.037 * i
            g.box("black", (cx, 0, z), (w, 1.131, 0.262), 0.059)
            g.box("lacquer", (cx, 0, z + 0.017), (w + 0.027, 1.188, 0.192), 0.051)
            g.box("gold" if i in (0, 3) else "vermilion", (cx, 0, z - 0.058), (w + 0.034, 1.196, 0.036), 0.013)
            for dx in (-0.372, -0.194, 0.194, 0.372):
                laces(g, cx + dx, -0.59, z + 0.015, "rope")
        g.box("black", (x, 0, 2.005), (1.121, 1.233, 0.172), 0.055)
        g.box("gold", (x, 0, 2.058), (1.124, 1.238, 0.033), 0.009)
        for j in range(5):
            stud(g, x + (j - 2) * 0.201, -0.627, 1.986, 0.033, "gold")
        g.place(side + "LowerArm", "Kote")
        for j in (-1, 1):
            g.box("lacquer", (x, 0, 0.601 + j * 0.231), (1.048, 1.056, 0.139), 0.038)
            g.box("gold", (x, 0, 0.601 + j * 0.261), (1.061, 1.069, 0.029), 0.009)
        for j in range(5):
            g.box("iron", (x + (j - 2) * 0.164, -0.516, 0.615), (0.123, 0.069, 0.327), 0.031)
        mon(g, x, -0.614, 0.607, 0.184)
        g.place(side + "UpperLeg", "Kusazuri")
        for i in range(4):
            z = 0.176 - i * 0.225
            cx = s * (0.516 + 0.032 * i)
            g.box("black", (cx, 0, z), (0.992 + 0.032 * i, 1.199 + 0.059 * i, 0.27), 0.038)
            g.box(
                "blood" if i % 2 else "lacquer",
                (cx, 0, z + 0.01),
                (0.996 + 0.032 * i, 1.217 + 0.059 * i, 0.2),
                0.042,
            )
            g.box(
                "gold" if i == 3 else "vermilion",
                (cx, 0, z - 0.063),
                (1.014 + 0.032 * i, 1.223 + 0.059 * i, 0.029),
                0.011,
            )
            for j in (-1, 1):
                laces(g, cx + 0.355 * j, -0.611 - 0.03 * i, z + 0.02, "rope")
        boots(g, side, s, "gold", "black")
        g.place(side + "LowerLeg", "Suneate")
        for j in range(-2, 3):
            g.box("lacquer", (0.5 * s + 0.161 * j, -0.548, -1.313), (0.146, 0.093, 0.615 - 0.06 * abs(j)), 0.036)
        for z in (-1.125, -1.496):
            g.box("night", (0.5 * s, 0, z), (1.074, 1.211, 0.065), 0.023)
        stud(g, 0.5 * s, -0.617, -1.341, 0.061)
