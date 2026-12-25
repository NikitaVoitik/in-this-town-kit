"""The viking: horned helmet (pure fantasy), fur, and a round wooden shield."""

import random
from math import cos, pi, sin

from mathutils import Vector as V

from library.people.commanders.smith import SIDES, circle, curve, steps
from library.people.commanders.tailoring import beard, belt, boots, disk, hair, star, stud


def helm(g):
    g.place("Head", "Spangenhelm")
    g.bands(
        "iron",
        [
            (0, 0, 2.921, 0.834, 0.792),
            (0, 0, 3.102, 0.828, 0.785),
            (0, 0, 3.316, 0.744, 0.712),
            (0, 0, 3.523, 0.548, 0.526),
            (0, 0, 3.648, 0.256, 0.234),
            (0, 0, 3.672, 0.024, 0.021),
        ],
        p=2.3,
    )
    for i in range(6):
        a = i * pi / 3
        f = (abs(sin(a)) ** 2.3 + abs(cos(a)) ** 2.3) ** (-1 / 2.3)
        p = [
            (sin(a) * w * f, -cos(a) * w * f * 0.957, z)
            for w, z in (
                (0.845, 3.023),
                (0.849, 3.098),
                (0.76, 3.336),
                (0.561, 3.544),
                (0.272, 3.682),
                (0.005, 3.693),
            )
        ]
        g.strip("steel", p, 0.152, 0.075, (sin(a), -cos(a), 1), 0.012)
        for q in p[2:4]:
            g.ball("gun", q, (0.034,) * 3, n=12)
    g.badge("gold", (0, 0, 3.726), 0.141, 0.089, axis=(0, 0, 1))
    for z, col, w, d, h in (
        (2.904, "gun", 0.868, 0.847, 0.17),
        (2.901, "gold", 0.886, 0.867, 0.049),
        (3.043, "steel", 0.871, 0.85, 0.042),
    ):
        g.bands(col, [(0, 0, z, w, d), (0, 0, z + h, w, d)], p=2.49, b=0.013)
    for j in range(22):
        a = j * pi / 11
        r = 0.873 / (abs(sin(a)) ** 2.49 + abs(cos(a)) ** 2.49) ** (1 / 2.49)
        g.ball("gold", (sin(a) * r, -cos(a) * r * 0.975, 2.995), (0.04,) * 3, n=12)
    g.plate(
        "steel",
        -0.884,
        [(-0.136, 3.107), (0, 3.231), (0.136, 3.107), (0.088, 2.91), (0, 2.787), (-0.088, 2.91)],
        0.126,
        0.019,
    )
    g.plate("gold", -0.911, [(0, 3.154), (0.07, 3.039), (0, 2.879), (-0.07, 3.039)], 0.041, 0.009)
    for s in (-1, 1):
        a = V((0.706 * s, 0, 3.273))
        path = curve(
            a,
            (1.177 * s, 0, 3.236),
            (1.528 * s, 0.022, 3.434),
            (1.592 * s, -0.136, 3.874),
            (1.374 * s, -0.217, 4.267),
            n=38,
        )
        g.tube("bone", path, lambda t: 0.278 * (1 - t**1.54) + 0.006, normal=(0, -1, 0), n=26)
        for j in range(3):
            p = path[j * 2]
            q = path[j * 2 + 2]
            g.rod(("gold", "dark", "gold")[j], p, q, 0.342 - 0.011 * j, 0.016, n=28)
        for j in range(9, 24, 4):
            n = (path[j + 1] - path[j - 1]).normalized()
            g.rim("rope", path[j], 0.278 * (1 - (j / 38) ** 1.54), 0.012, n)
        g.ball("steel", (0.887 * s, -0.298, 3.311), (0.071,) * 3)


def fur(g):
    # Pointed underfur, then overlapping combed tufts, in two lengths
    rng = random.Random(12)
    g.place("UpperTorso", "Fur mantle")
    for s in (-1, 1):
        for i in range(15):
            u = i / 14
            x = s * (0.39 + u * 1.567)
            h = 2.139 + 0.11 * sin(pi * u) - 0.062 * u
            g.lock(
                rng.choice(("fur", "fur", "fur2", "fur3")),
                [
                    (x, 0.48, 1.882),
                    (x, 0.055, h + 0.183),
                    (x, -0.587, h + 0.157),
                    (x + s * 0.165, -0.665, h - 0.393 - rng.uniform(0.018, 0.158)),
                ],
                0.154,
                0.95,
                (0, -1, 0.64),
            )
            g.lock(
                rng.choice(("fur", "fur3", "fur3")),
                [
                    (x, 0.16, h - 0.011),
                    (x, -0.395, h + 0.221),
                    (x, -0.69, h + 0.011),
                    (x + s * 0.117, -0.702, h - 0.158 - rng.uniform(0.018, 0.148)),
                ],
                0.126,
                0.88,
                (0, -1, 0.63),
            )
            g.lock(
                "fur2" if i % 2 else "fur",
                [
                    (x, 0.19, h),
                    (x, 0.513, h + 0.063),
                    (x, 0.666, h - 0.134),
                    (x + s * 0.157, 0.678, h - 0.476 - rng.uniform(0.018, 0.107)),
                ],
                0.14,
                0.91,
                (0, 1, 0.62),
            )
        for i in range(7):
            y = (i - 3) * 0.153
            g.lock(
                "fur" if i % 2 else "fur2",
                [
                    (1.761 * s, y, 2.109),
                    (2.05 * s, y, 2.217),
                    (2.155 * s, y, 1.986),
                    (2.168 * s, y + 0.043, 1.751 - rng.uniform(0, 0.204)),
                ],
                0.156,
                0.94,
                (s, 0, 0.4),
            )


def shield(g):
    # Planks are clipped to a true circle. Board, handle and boss are a single left forearm accessory.
    g.place("LeftLowerArm", "Round shield")
    x, y, z = 1.844, -0.891, 0.676
    g.box("hide", (x, -0.671, z), (0.235, 0.382, 0.861), 0.06)
    g.badge("wood", (x, y + 0.042, z), 1.319, 0.148, 72)
    r = 1.274
    for i in range(9):
        a = -1 + 2 * i / 9 + 0.008
        b = -1 + 2 * (i + 1) / 9 - 0.008
        outline = [
            (x + r * (a + (b - a) * t), z + s * r * (1 - (a + (b - a) * t) ** 2) ** 0.5)
            for s in (-1, 1)
            for t in (steps(12) if s == 1 else steps(12)[::-1])
        ]
        g.plate("sea" if i % 2 == 0 else "blue", y - 0.011, outline, 0.071, 0.008)
    for radius, col, w, dy in (
        (1.302, "steel", 0.092, 0.007),
        (1.203, "gold", 0.032, 0.049),
        (0.997, "rope", 0.021, 0.031),
        (0.475, "gold", 0.031, 0.057),
    ):
        g.rim(col, (x, y - dy, z), radius, w, n=80)
    for a in circle(24):
        stud(g, x + 1.303 * sin(a), y - 0.098, z + 1.303 * cos(a), 0.047, "gun")
        for s in (-1, 1):
            b = a + s * pi / 24
            g.tube(
                "gold",
                [
                    (x + 1.156 * sin(a), y - 0.031, z + 1.156 * cos(a)),
                    (x + 1.027 * sin(b), y - 0.031, z + 1.027 * cos(b)),
                ],
                0.017,
            )
    for i, a in enumerate(circle(8)):
        u, v = V((sin(a), 0, cos(a))), V((cos(a), 0, -sin(a)))

        def p(j, k):
            return V((x, y - 0.048, z)) + u * j + v * k

        g.panel(
            "pearl" if i % 2 == 0 else "gold",
            [
                p(0.409, -0.149),
                p(0.721, -0.121),
                p(0.954 if i % 2 == 0 else 0.834, 0),
                p(0.721, 0.121),
                p(0.409, 0.149),
                p(0.636, 0),
            ],
            0.04,
            0.011,
        )
    g.badge("iron", (x, y - 0.091, z), 0.437, 0.102, 40)
    for a in circle(12):
        stud(g, x + 0.394 * sin(a), y - 0.097, z + 0.394 * cos(a), 0.036, "gold")
    g.ball("steel", (x, y - 0.088, z), (0.343, 0.251, 0.343), n=36)
    g.rim("gun", (x, y - 0.121, z), 0.329, 0.028)
    g.rim("gold", (x, y - 0.289, z), 0.203, 0.024)
    stud(g, x, y - 0.34, z, 0.084, "gold")


def viking(g):
    hair(g, "norse")
    beard(g, True)
    helm(g)
    fur(g)
    g.place("UpperTorso", "Harness")
    g.box("sea", (0, 0, 1.106), (2.016, 1.069, 1.642), 0.076)
    for s in (-1, 1):
        g.strip("dark", [(s * 0.933, 0.581, 1.989), (-s * 0.579, 0.581, 0.327)], 0.305, 0.076, (0, 1, 0))
        g.strip("hide", [(s * 0.933, 0.589, 1.989), (-s * 0.579, 0.589, 0.327)], 0.248, 0.053, (0, 1, 0))
        for j in range(3):
            g.badge("gold", (s * (0.554 - 0.117 * j), 0.601, 1.549 - 0.129 * j), 0.03, 0.026, axis=(0, 1, 0))
        g.strip("dark", [(s * 0.933, -0.596, 1.989), (-s * 0.579, -0.596, 0.327)], 0.305, 0.076)
        g.strip("hide", [(s * 0.933, -0.61, 1.989), (-s * 0.579, -0.61, 0.327)], 0.248, 0.053)
        for j in range(4):
            stud(g, s * (0.554 - 0.117 * j), -0.617, 1.549 - 0.129 * j, 0.026, "gold")
        disk(g, s * 0.794, -0.816, 1.741, 0.202, "gold", "iron")
        star(g, s * 0.794, -0.875, 1.741, 0.085, "sun", 4)
    for i in range(25):
        t = i / 24
        x = -0.77 + 1.54 * t
        z = 1.67 - 0.388 * sin(t * pi)
        g.rim("gold", (x, -0.793, z), 0.061, 0.017, (0.793 if i % 2 else 0, -1, 0), n=14)
    g.plate(
        "steel",
        -0.786,
        [
            (-0.063, 1.287),
            (0.063, 1.287),
            (0.063, 1.047),
            (0.234, 1.047),
            (0.267, 0.847),
            (0, 0.772),
            (-0.267, 0.847),
            (-0.234, 1.047),
            (-0.063, 1.047),
        ],
        0.169,
        0.022,
    )
    g.plate("gold", -0.806, [(-0.155, 0.995), (0.155, 0.995), (0.184, 0.891), (0, 0.836), (-0.184, 0.891)], 0.04, 0.014)
    stud(g, 0, -0.829, 0.927, 0.065, "iron")
    g.place("LowerTorso", "Belt")
    belt(g, 0.429, "hide", "dark", 0.33, 0.612)
    g.box("gold", (0, -0.652, 0.418), (0.544, 0.117, 0.354), 0.049)
    g.box("dark", (0, -0.708, 0.418), (0.413, 0.056, 0.239), 0.037)
    g.box("gold", (0.145, -0.742, 0.418), (0.303, 0.039, 0.068), 0.012)
    for s, side in SIDES:
        x = 1.5 * s
        g.place(side + "UpperArm", "Mail")
        g.box("iron", (x, 0, 1.56), (1.06, 1.077, 0.632), 0.062)
        g.box("gun", (x, 0, 1.261), (1.071, 1.089, 0.119), 0.035)
        for i in range(3):
            for j in range(7):
                a = x + (j - 3) * 0.137
                z = 1.404 + 0.121 * i
                g.tube(
                    "steel",
                    [(a - 0.06, -0.55, z + 0.033), (a, -0.55, z - 0.034), (a + 0.06, -0.55, z + 0.033)],
                    0.019,
                )
        g.place(side + "LowerArm", "Leather cuff")
        for j in range(3):
            g.box("hide2" if j == 1 else "dark", (x, 0, 0.427 + j * 0.19), (1.051, 1.072, 0.174), 0.021)
            for k in (-1, 1):
                stud(g, x + 0.396 * k, -0.546, 0.427 + j * 0.19, 0.043, "gold")
        g.plate(
            "iron",
            -0.585,
            [(x - 0.208, 0.87), (x + 0.208, 0.87), (x + 0.208, 0.522), (x, 0.379), (x - 0.208, 0.522)],
            0.078,
            0.017,
        )
        star(g, x, -0.608, 0.67, 0.147, "gold", 4)
        g.place(side + "UpperLeg", "Tunic skirt")
        g.box("sea", (0.5 * s, 0, -0.02), (1.021, 1.109, 0.62), 0.041)
        for j in range(2):
            g.box("rope", (0.5 * s, 0, -0.265 + 0.086 * j), (1.03, 1.119, 0.037), 0.013)
        boots(g, side, s, "dark", "hide")
        g.place(side + "LowerLeg", "Winingas")
        for j in (-1, 1):
            g.strip(
                "dark",
                [
                    (0.5 * s - 0.496 * j, -0.568 - 0.024 * j, -0.922),
                    (0.5 * s + 0.496 * j, -0.568 - 0.024 * j, -1.689),
                ],
                0.128,
                0.054,
            )
        disk(g, 0.5 * s, -0.63, -1.303, 0.14, "gold", "iron")
        for j in range(9):
            q = 0.5 * s + (j - 4) * 0.117
            g.lock(
                "fur" if j % 2 else "fur2",
                [(q, 0.46, -0.826), (q, 0.667, -0.878), (q + 0.061 * s, 0.551, -1.077 - 0.065 * cos(j * 2.7))],
                0.095,
                0.92,
                (0, 1, 0),
            )
            g.lock(
                "fur" if j % 2 else "fur2",
                [(q, -0.46, -0.826), (q, -0.667, -0.878), (q + 0.061 * s, -0.551, -1.077 - 0.065 * cos(j * 2.7))],
                0.095,
                0.92,
            )
        for i in (-1, 1):
            for j in range(7):
                q = (j - 3) * 0.143
                g.lock(
                    "fur" if j % 2 else "fur2",
                    [
                        (0.5 * s + i * 0.43, q, -0.826),
                        (0.5 * s + i * 0.62, q, -0.893),
                        (0.5 * s + i * 0.565, q - 0.03, -1.061 - 0.035 * sin(j * 3)),
                    ],
                    0.099,
                    0.92,
                    (i, 0, 0),
                )
    shield(g)
