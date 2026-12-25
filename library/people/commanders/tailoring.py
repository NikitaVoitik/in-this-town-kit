"""Hair, beards, belts, boots and capes of the commanders."""

import random
from math import cos, pi, sin

from mathutils import Vector as V

from library.people.commanders.smith import circle, curve, ring, steps


def roman_crop(g):
    """Short forward-combed locks with a high temple and a greying, clipped nape."""
    rng = random.Random(30)
    g.palette("temple", "856f61", 0.63)
    g.palette("silver", "b49f89", 0.62)
    g.place("Head", "Hair")

    # Scalp wraps the upper head and narrows around the base of the skull.
    def scalp(a, t):
        side = min(1, max(0, (0.808 - cos(a)) * 1.65))
        z0 = 3.018 - 0.33 * side - 0.195 * max(0, -cos(a)) - 0.10 * max(0, 1 - abs(abs(a) - 1.075) * 5)
        z = z0 + (3.308 - z0) * t
        r = 0.648 - 0.038 * (1 - t) ** 5 - 0.607 * max(0, (z - 2.946) / 0.362) ** 6
        f = r / (sin(a) ** 4 + cos(a) ** 4) ** 0.25
        return V((sin(a) * f, -cos(a) * f, z))

    g.loft("hair3", [[scalp(a - pi, t) for a in circle(80)] for t in steps(19)])
    for s in (-1, 1):
        for i in range(24):
            u = i / 23
            a = s * (0.89 + 2.29 * u)
            n = V((sin(a), -cos(a), 0))
            tip = scalp(a, 0) + V((0, 0, rng.uniform(-0.078, -0.02)))
            pts = [
                scalp(a + 0.19 * s, 0.87),
                scalp(a + 0.15 * s, 0.64) + n * 0.051,
                scalp(a + 0.06 * s, 0.32) + n * 0.034,
                tip,
            ]
            g.lock(("hair0", "hair1", "hair0", "hair3")[i % 4], pts, 0.085, 0.55, n)
            # Fine salt-and-pepper strands gathered at the temples.
            if i < 10:
                g.lock(
                    "silver" if i in (2, 4, 7) else "temple",
                    [p + n * d for p, d in zip(pts, (0.009, 0.041, 0.039, 0.008))],
                    0.028,
                    0.45,
                    n,
                )
    # Rows overlap toward the forehead. Make the fringe slightly uneven and blunt.
    for j in range(3):
        for i in range(12):
            x = (i - 5.5) * 0.099
            y = 0.62 - j * 0.302
            z = 3.351 - 0.42 * x * x + rng.uniform(-0.027, 0.023)
            dx = 0.068 - 0.157 * x
            tip = (x + dx, y - 0.534, z - 0.065)
            mid = (x - 0.077, y - 0.263, z + 0.086)
            if j == 2:
                tip = (x + dx, -0.639 + 0.31 * x * x, 2.973 + 0.112 * abs(x) + rng.uniform(-0.045, 0.036))
                mid = (x - 0.01, -0.664 + 0.3 * x * x, z + 0.018)
            pts = [(x, y, z - 0.27), (x - 0.083, y - 0.132, z + 0.118), mid, tip]
            normal = (0, -0.76, 1) if j == 2 else (0, 0, 1)
            g.lock(("hair1", "hair0", "hair3", "hair0")[i % 4], pts, 0.112, 0.65, normal, 0.17)
            g.lock("hair2", [V(p) + V((0.016, -0.032 if j == 2 else 0, 0.043)) for p in pts], 0.03, 0.5, normal)


def hair(g, style):
    palettes = {
        "roman": ("3f2826", "5a392e", "885a42", "271b21"),
        "duke": ("54322d", "714334", "96593a", "34222a"),
        "punic": ("211720", "34232a", "4c3030", "171323"),
        "norse": ("9c391e", "c65521", "e27c34", "65241b"),
        "ronin": ("181525", "262038", "373149", "121020"),
    }
    for i, c in enumerate(palettes[style]):
        g.palette("hair" + str(i), c, 0.58)
    if style == "roman":
        return roman_crop(g)
    rng = random.Random(13)
    g.place("Head", "Hair")
    # A swept shell, curled under on the nape, high hairline at the temples.
    layers = []
    for t in steps(12):
        row = []
        for i, p in enumerate(ring(0, 0, 0, 0.638, 0.638, 64, 3.8)):
            a = i * pi / 32
            drop = max(0, min(1, (0.83 - cos(a)) * 1.36))
            low = 2.965 - 0.53 * drop - 0.159 * max(0, -cos(a))
            u = 0.04 + 0.96 * min(1, sin(min(t * 4, pi / 2)))
            row.append((p.x * u, p.y * u, 3.266 - (3.266 - low) * t**1.5))
        layers.append(row)
    g.loft("hair3", layers)
    for s in (-1, 1):
        for i in range(19):
            u = i / 18
            a = s * (0.87 + u * 2.35)

            def p(q, z, d):
                f = d / (sin(q) ** 4 + cos(q) ** 4) ** 0.25
                return V((sin(q) * f, -cos(q) * f, z))

            z = 2.5 - min(0.34, u * 0.78) + rng.uniform(-0.08, 0.08)
            if style == "norse":
                z -= 0.25
            if style == "duke":
                z += 0.04
            if style == "ronin":
                z -= 0.11
            start = 3.01 if style not in ("punic", "ronin", "norse") else 2.93
            pts = [
                p(a, start, 0.56),
                p(a - 0.12 * s, 2.83, 0.718),
                p(a + 0.06 * s, z + 0.11, 0.7),
                p(a + 0.16 * s, z, 0.652),
            ]
            n = (sin(a), -cos(a), 0)
            g.lock("hair" + str(rng.choice((0, 0, 1, 1, 3))), pts, 0.096, 0.68, n)
            if i % 2 == 0:
                g.lock("hair2", [q + V(n) * 0.055 for q in pts], 0.026, 0.6, n)
    if style == "duke":
        # Short asymmetric forelocks.
        for i in range(14):
            u = i / 13
            x = (-0.55 + 1.1 * u) * 0.81
            z = 2.89 + 0.083 * sin(3 * u) + rng.uniform(-0.06, 0.04)
            dx = -0.111
            pts = [
                (x - dx, 0.04, 3.25),
                (x - 0.8 * dx, -0.53, 3.25),
                (x - 0.7 * dx, -0.695 + 0.13 * abs(x), 3.065),
                (x, -0.659 + 0.19 * abs(x) ** 2, z),
            ]
            g.lock("hair" + str((1, 0, 0, 1)[i % 4]), pts, 0.111, 0.8, (0, -1, 0.76))
            g.lock("hair2", [(a + 0.025, b - 0.05, c + 0.034) for a, b, c in pts], 0.029, 0.6, (0, -1, 0.76))
    else:
        for i in range(8):
            x = -0.44 + i * 0.12
            g.lock(
                "hair1",
                [(x - 0.08, -0.48, 3.1), (x - 0.12, -0.67, 2.96), (x, -0.616, 2.882 + rng.uniform(-0.03, 0.06))],
                0.092,
            )


def beard(g, norse=False):
    g.place("Head", "Beard")
    rng = random.Random(9)
    # Layered sideburns sweep in under the jaw. Mouth is open at z 2.30.
    for s in (-1, 1):
        for i in range(8):
            u = i / 7
            x = s * (0.24 + 0.32 * u)
            pts = [
                (s * (0.47 + 0.114 * u), -0.29 + 0.19 * u, 2.62 + 0.13 * u),
                (s * (0.46 + 0.22 * u), -0.59 + 0.15 * u, 2.44),
                (s * (0.32 + 0.29 * u), -0.644 + 0.12 * u, 2.24),
                (s * (0.08 + 0.28 * u), -0.58 + 0.11 * u, 1.96 - 0.10 * u if norse else 2.02 + 0.11 * u),
            ]
            g.lock("hair" + str((0, 1, 3, 1)[i % 4]), pts, 0.117, 0.88, (s * 0.5, -1, 0))
        for i in range(5):
            x = 0.24 + i * 0.067
            g.lock(
                "hair1" if i % 2 else "hair0",
                [
                    (s * x, -0.5 + 0.15 * i / 4, 2.34 + 0.055 * i),
                    (s * (x + 0.035), -0.66 + 0.085 * i / 4, 2.29),
                    (s * (x - 0.065), -0.612, 2.02 + 0.012 * i),
                ],
                0.088,
                0.88,
            )
    for i in range(15):
        u = (i - 7) / 7
        z = (1.61 if norse else 1.947) + (0.36 if norse else 0.17) * abs(u) + rng.uniform(-0.019, 0.024)
        pts = [
            (0.42 * u, -0.472 + 0.09 * u * u, 2.149 + 0.186 * u * u),
            (0.466 * u, -0.74 + 0.12 * u * u, 2.125 + 0.132 * u * u),
            (0.334 * u, -0.722 + 0.08 * u * u, z + 0.082),
            (0.32 * u, -0.676 + 0.075 * u * u, z),
        ]
        g.lock("hair" + str((1, 0, 1, 3)[i % 4]), pts, 0.085, 0.85)
        if i % 2 == 1:
            g.lock("hair2", [(x, y - 0.046, w) for x, y, w in pts], 0.028, 0.77)
    for s in (-1, 1):
        for i in range(4):
            q = 0.017 * i
            pts = [
                (s * 0.01, -0.592, 2.406 + q * 0.5),
                (s * 0.155, -0.747, 2.426 + q),
                (s * 0.32, -0.715, 2.341 + q),
                (s * (0.456 if norse else 0.35), -0.676, 2.17 + q),
            ]
            g.lock("hair" + str((0, 1, 1, 2)[i]), pts, 0.044, 0.98)
        if norse:
            for i in range(3):
                g.lock(
                    ("hair1", "hair0", "hair2")[i],
                    [
                        (s * (0.4 + i * 0.04), -0.516, 2.295),
                        (s * (0.53 + i * 0.06), -0.735, 2.02),
                        (s * (0.49 + i * 0.04), -0.79, 1.68),
                    ],
                    0.081,
                    0.94,
                )
            g.badge("gold", (s * 0.536, -0.746, 1.87), 0.117, 0.145, axis=(0, 0, 1))
            for z in (1.75, 1.845):
                g.rim("sun", (s * 0.536, -0.746, z), 0.116, 0.012, (0, 0, 1))


def star(g, x, y, z, r, c="sun", n=8, r2=0.52):
    g.plate(
        c,
        y,
        [
            (x + r * sin(a) * (r2 if i % 2 else 1), z + r * cos(a) * (r2 if i % 2 else 1))
            for i, a in enumerate(circle(2 * n))
        ],
        0.028,
        0.004,
    )


def stud(g, x, y, z, r=0.035, c="sun"):
    g.ball(c, (x, y, z), (r, 0.54 * r, r), n=12)


def disk(g, x, y, z, r, metal="gold", accent="ruby"):
    g.badge("shade", (x, y + 0.023, z), r * 1.04, 0.073)
    g.badge(metal, (x, y, z), r, 0.036)
    g.rim("sun", (x, y - 0.006, z), r * 0.81, 0.014)
    g.badge(accent, (x, y - 0.024, z), r * 0.54, 0.044, 12)
    stud(g, x, y - 0.024, z, r * 0.38, accent)


def belt(g, z, base, trim, width=0.246, y=0.584, back=None):
    rear = back or y
    mid = (rear - y) / 2
    g.box(base, (0, mid, z), (2.07, y + rear, width), 0.037)
    for s in (-1, 1):
        g.box(trim, (0, mid, z + s * (width * 0.5 - 0.021)), (2.079, y + rear + 0.022, 0.034), 0.011)


def boots(g, side, s, lining="gold", leather="boot", top=-0.915):
    x = 0.5 * s
    g.place(side + "LowerLeg", "Boot shaft")
    g.box(leather, (x, 0, (top - 1.812) / 2), (1.028, 1.045, 1.812 + top), 0.058)
    g.box(leather, (x, 0, top - 0.084), (1.06, 1.087, 0.187), 0.04)
    g.box(lining, (x, 0, top - 0.027), (1.065, 1.095, 0.045), 0.014)
    g.box("sole", (x, 0, -1.689), (1.052, 1.075, 0.094), 0.026)
    g.place(side + "Foot", "Boot")
    g.box(leather, (x, -0.068, -1.869), (1.041, 1.186, 0.322), 0.099)
    g.box("sole", (x, -0.065, -2.015), (1.067, 1.233, 0.134), 0.041)
    g.box("sole", (x, 0.309, -2.067), (1.025, 0.435, 0.076), 0.019)


def cape(g, c, trim, short=False):
    g.place("UpperTorso", "Cloak")

    def at(u, t, d=0):
        width = 1.27 + t * 0.51 if short else 1.28 + t * 0.648
        folds = 0.08 * sin(4 * pi * u + 0.72 * t) + 0.06 * cos(3 * pi * u + 0.8)
        return V(
            (
                u * width + 0.13 * t * t,
                0.647 + (0.55 if short else 0.79) * t * t + (0.075 + 0.85 * t) * folds - 0.09 * u * u + d,
                1.969 - (2.46 if short else 3.64) * t + (0.128 * u * u + 0.058 * cos(4 * pi * u)) * t**4,
            )
        )

    for j, k, col, dy in ((0, 1, c, 0), (0.944, 0.965, trim, 0.012), (0.974, 0.984, trim, 0.012)):
        rows = []
        for t in steps(18 if j == 0 else 2):
            rows.append(
                [at(2 * u - 1, j + (k - j) * t, dy) for u in steps(64)]
                + [at(2 * u - 1, j + (k - j) * t, -0.08 - dy) for u in steps(64)[::-1]]
            )
        # Let both gold bands wrap the narrow side of the cloth.
        if dy:
            for row in rows:
                for i in (0, -1):
                    row[i].x -= 0.008
                for i in (len(row) // 2 - 1, len(row) // 2):
                    row[i].x += 0.008
        # Stitch the two folded hems with quads. A single cap polygon would
        # triangulate through the valleys of the cloth in a side view.
        n = len(rows[0])
        verts = [p for row in rows for p in row]
        faces = []
        for i in range(len(rows) - 1):
            k = i * n
            for index in range(n):
                j = (index + 1) % n
                faces.append((k + index, k + j, k + j + n, k + index + n))
        for end in (0, len(verts) - n):
            for j in range(n // 2 - 1):
                faces.append((end + j, end + j + 1, end + n - 2 - j, end + n - 1 - j))
        g.emit(col, verts, faces, sharp=42)
    for s in (-1, 1):
        for face in (0, -0.08):
            g.tube(trim, [at(s * 0.973, t, face) for t in steps(24)], 0.021)
        if short:
            g.strip(
                c,
                curve(
                    (s * 1.16, 0.65, 1.71),
                    (s * 1.027, 0.61, 2.22),
                    (s * 0.8, -0.52, 2.16),
                    (s * 0.79, -0.652, 1.686),
                ),
                0.442,
                0.101,
                (0, -1, 1),
                0.027,
            )

    # Woven devices follow the folds. A diamond sun over paired wings on Caesar,
    # and the same sign of Tanit as the bronze chest medallion on Hannibal.
    def braid(points, w, col="gold"):
        path = []
        for a, b in zip(points, points[1:]):
            for t in steps(16)[:-1]:
                path.append(at(a[0] + t * (b[0] - a[0]), a[1] + t * (b[1] - a[1]), 0.009))
        path.append(at(*points[-1], 0.009))
        g.strip(col, path, w, 0.034, (0, 1, 0), 0.002)

    if short:
        braid([(0.105 * sin(t * 2 * pi), 0.333 + 0.066 * cos(t * 2 * pi)) for t in steps(20)], 0.045)
        braid([(-0.29, 0.349), (-0.241, 0.425), (0.241, 0.425), (0.29, 0.349)], 0.054)
        braid([(-0.21, 0.641), (0, 0.425), (0.21, 0.641), (-0.21, 0.641)], 0.045)
        braid([(-0.129, 0.596), (0.129, 0.596)], 0.026)
    else:
        for s in (-1, 1):
            for j in range(3):
                q = 0.391 + 0.052 * j
                braid(
                    [
                        (s * 0.067, q),
                        (s * (0.589 - 0.129 * j), q - 0.087),
                        (s * (0.498 - 0.129 * j), q - 0.035),
                        (s * 0.066, q + 0.022),
                    ],
                    0.039,
                )
            braid([(0, 0.275), (s * 0.076, 0.378), (0, 0.54), (s * 0.167, 0.648)], 0.038)
        braid([(0, 0.367), (0, 0.696)], 0.044)
