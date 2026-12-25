"""Wellington: cocked hat, Order of the Garter, blue sash and sabre."""

from math import cos, pi, sin

from mathutils import Vector as V

from library.people.commanders.smith import SIDES, curve, rot, steps
from library.people.commanders.tailoring import belt, boots, hair, star, stud


def bicorne(g):
    g.place("Head", "Cocked hat")
    g.bands(
        "night",
        [
            (0, 0, 2.967, 0.74, 0.766),
            (0, 0, 3.126, 0.751, 0.77),
            (0, 0.014, 3.387, 0.62, 0.666),
            (0, 0.047, 3.48, 0.519, 0.589),
        ],
        p=2.67,
        b=0.023,
    )
    for s in (-1, 1):

        def at(t, u):
            a = abs(t)
            # Unequal front and trailing peak. The raised flaps follow the crown.
            y = t * (1.337 + 0.115 * t)
            spread = (1 - t * t) ** 0.66
            w = (0.024 + 0.856 * spread) * (1 - u) + (0.028 + 0.159 * spread) * u
            z = 3.034 - 0.141 * a**2 + (0.119 + 0.812 * (1 - a**2.25) ** 0.84 + 0.047 * t) * u
            return V((s * w, y, z))

        ts = [sin((t - 0.5) * pi) for t in steps(58)]
        g.loft(
            "night",
            [
                [
                    at(t, u) + V((s * dx, 0, dz))
                    for u, dx, dz in (
                        (0, -0.116, 0),
                        (0, 0, -0.004),
                        (0.048, 0.011, 0),
                        (1, 0.006, 0),
                        (1, -0.08, 0),
                    )
                ]
                for t in ts
            ],
            0.016,
        )
        for u, w, c in ((0.93, 0.042, "gold"), (1, 0.019, "sun"), (0.115, 0.015, "iron")):
            g.tube(c, [at(t, u) + V((s * 0.014, 0, 0)) for t in ts], w, normal=(s, 0, 0.4))
        for end in (-1, 1) if s == 1 else ():
            # Bullion knots at both ends of the brim
            a = at(1 * end, 0.5)
            a.x = 0
            g.ball("gold", a, (0.081, 0.089, 0.092))
            for j in range(4):
                p = a + V((s * 0.01, (j - 1.5) * 0.034, 0))
                g.tube("sun" if j % 2 else "gold", [p, p + V((s * 0.018, end * 0.037, -0.107))], 0.021)
    # Black silk rosette, silver loop, central gilt button. Red-over-white hackle.
    axis = V((-0.827, -0.405, 0.389)).normalized()
    c = V((-0.644, -0.537, 3.36))
    for k, r, w, col in (
        (0, 0.248, 0.082, "boot"),
        (0.052, 0.181, 0.076, "iron"),
        (0.091, 0.136, 0.054, "black"),
        (0.131, 0.072, 0.062, "gold"),
    ):
        g.badge(col, c + axis * k, r, w, 36, axis)
    for k, r, col in ((0.036, 0.208, "sole"), (0.076, 0.171, "steel"), (0.137, 0.067, "sun")):
        g.rim(col, c + axis * k, r, 0.013, axis)
    for k in (-1, 1):
        g.tube(
            "sun",
            curve(
                c + axis * 0.09 + V((0, 0.026 * k, 0)),
                (-0.439, -0.48 + 0.058 * k, 3.624),
                (-0.19, -0.427 + 0.038 * k, 3.88),
            ),
            0.021,
        )
    for i in range(17):
        t = i / 17 * pi * 2
        a = V((-0.537, -0.47, 3.411))
        mid = V((-0.644 + 0.12 * cos(t), -0.449 + 0.113 * sin(t), 3.76 + 0.056 * sin(3 * t)))
        g.lock(
            "pearl" if i % 2 else "cream",
            [a, mid, (-0.629 + 0.112 * cos(t), -0.42 + 0.1 * sin(t), 3.885 + 0.057 * sin(3 * t))],
            0.057,
            0.81,
        )
        g.tube(
            "royal" if i % 3 else "blood",
            curve(
                mid,
                (-0.619 + 0.127 * cos(t), -0.32 + 0.139 * sin(t), 4.037),
                (-0.522 + 0.067 * cos(t), -0.206 + 0.098 * sin(t), 4.077 + 0.065 * cos(t)),
            ),
            lambda k: 0.065 * (0.2 + 0.8 * sin(pi * k) ** 0.68),
            n=9,
        )


def sabre(g):
    g.place("UpperTorso", "Sabre")

    # A pair of leather slings hang from the belt, with the grip angled forward.
    def p(t):
        return V((0.927 + 0.56 * t, -0.782 + 0.067 * t, 0.518 - 2.186 * t + 0.194 * t * t))

    path = [p(t) for t in steps(32)]
    g.tube("boot", path, 0.096, 0.073)
    g.tube("iron", [v + V((-0.065, -0.047, 0)) for v in path], 0.013)
    for t, w in ((0.018, 0.048), (0.152, 0.028), (0.209, 0.025), (0.958, 0.032)):
        g.rod("gold", p(t - w / 2), p(t + w / 2), 0.107, 0.01)
    g.ball("gold", p(1), (0.101, 0.078, 0.115))
    g.strip("ox", [(0.998, -0.018, 0.422), (0.985, -0.518, 0.409), (0.888, -0.694, 0.397)], 0.101, 0.082, (1, 0, 0))
    for t in (0.155, 0.21):
        a = p(t) + V((-0.083, 0, 0.012))
        g.rim("gold", a, 0.056, 0.014)
        g.strip("ox", [a + V((-0.03, 0.01, 0)), (0.63 + (t - 0.15) * 4, -0.64, 0.42)], 0.069)
    g.rod("night", p(-0.244), p(0), 0.077, 0.014)
    for t in range(7):
        a = -0.22 + 0.029 * t
        g.rod("gold", p(a), p(a + 0.006), 0.079)
    g.ball("gold", p(-0.248), (0.101, 0.098, 0.086))
    g.rod("gold", p(0) + V((-0.235, 0, -0.061)), p(0) + V((0.309, 0, 0.08)), 0.046, 0.012)
    g.tube("sun", curve(p(0) + V((0.236, 0, 0.055)), (1.235, -0.799, 0.934), (0.947, -0.799, 1.101), p(-0.244)), 0.034)
    g.ball("gold", p(0), (0.163, 0.121, 0.071), rot(0, -14, 0))


def wellington(g):
    hair(g, "duke")
    bicorne(g)
    g.place("UpperTorso", "Scarlet tunic")
    g.box("red", (0, 0, 1.018), (2.015, 1.029, 1.975), 0.063)
    g.box("navy", (0, 0, 1.965), (1.426, 1.106, 0.198), 0.05)
    g.box("gold", (0, 0, 2.04), (1.439, 1.119, 0.03), 0.009)
    g.plate("cream", -0.552, [(-0.464, 2.022), (0.464, 2.022), (0.228, 1.57), (0, 1.346), (-0.228, 1.57)])
    g.plate("navy", -0.583, [(-0.376, 1.95), (0.376, 1.95), (0.15, 1.754), (0, 1.734), (-0.15, 1.754)])
    for s, side in SIDES:
        g.plate(
            "navy",
            -0.575,
            [
                (s * x, z)
                for x, z in (
                    (0.725, 1.965),
                    (0.379, 2.013),
                    (0.062, 1.49),
                    (0.062, 0.515),
                    (0.386, 0.469),
                    (0.433, 1.28),
                    (0.685, 1.746),
                    (0.578, 1.765),
                )
            ],
            0.068,
            0.016,
        )
        g.tube("gold", [(s * x, -0.587, z) for x, z in ((0.385, 1.998), (0.062, 1.49), (0.062, 0.449))], 0.021)
        g.tube("gold", [(s * x, -0.587, z) for x, z in ((0.55, 1.726), (0.422, 1.28), (0.372, 0.48))], 0.015)
        for j in range(6):
            z = 0.641 + 0.195 * j
            x = 0.31 + 0.111 * max(0, (z - 1.232) * 3)
            g.strip("gold", [(s * (x - 0.142), -0.592, z - 0.015), (s * x, -0.592, z)], 0.032)
            stud(g, s * x, -0.607, z, 0.057, "gold")
    g.box("gold", (0, -0.586, 1.26), (0.026, 0.028, 0.525), 0.007)
    # The Garter sash crosses the chest behind the star.
    g.strip("navy", [(0.88, -0.657, 1.98), (-0.64, -0.657, 0.470)], 0.293, 0.061)
    g.strip("blue", [(0.88, -0.671, 1.98), (-0.64, -0.671, 0.470)], 0.245)
    for i in (-1, 1):
        g.tube(
            "sky",
            [(0.88 + i * 0.073, -0.676, 1.98 - i * 0.073), (-0.64 + i * 0.073, -0.676, 0.470 - i * 0.073)],
            0.012,
        )
    star(g, 0.702, -0.665, 1.344, 0.232, "steel", 12, 0.51)
    star(g, 0.702, -0.686, 1.344, 0.193, "pearl", 8, 0.46)
    g.badge("navy", (0.702, -0.71, 1.344), 0.093)
    g.rim("gold", (0.702, -0.718, 1.344), 0.088, 0.011)
    g.badge("white", (0.702, -0.731, 1.344), 0.061)
    for w, h in ((0.025, 0.115), (0.115, 0.025)):
        g.box("red", (0.702, -0.737, 1.344), (w, 0.024, h), 0.003)
    for j, c in enumerate(("red", "navy", "wine")):
        x = -0.848 + 0.157 * j
        g.box(c, (x, -0.556, 1.526), (0.128, 0.101, 0.185), 0.014)
        g.box("pearl", (x, -0.609, 1.526), (0.034, 0.018, 0.17), 0.006)
        g.badge("gold" if j == 0 else "steel", (x, -0.609, 1.393), 0.071)
    g.place("UpperTorso", "Sash and tails")
    belt(g, 0.4, "sash", "royal", 0.274, 0.687)
    g.box("white", (0, -0.704, 0.417), (2.049, 0.039, 0.127), 0.021)
    g.box("gold", (0, -0.737, 0.417), (0.396, 0.063, 0.22), 0.025)
    g.box("shade", (0, -0.772, 0.417), (0.314, 0.028, 0.156), 0.018)
    g.plate(
        "sun",
        -0.79,
        [(-0.118, 0.391), (-0.131, 0.46), (-0.053, 0.42), (0, 0.481), (0.053, 0.42), (0.131, 0.46), (0.118, 0.391)],
    )
    for s, side in SIDES:
        g.place("UpperTorso", "Sash and tails")
        g.badge("gold", (s * 0.69, 0.738, 0.336), 0.071, 0.058, axis=(0, 1, 0))
        g.box("red", (s * 0.506, 0.612, -0.284), (0.974, 0.162, 1.22), 0.063, rot(7, 0, -3 * s))
        g.panel(
            "navy",
            [(s * 0.95, 0.682, 0.24), (s * 0.95, 0.786, -0.845), (s * 0.204, 0.786, -0.845)],
            0.078,
            0.015,
            (0, 1, 0),
        )
        g.tube("gold", [(s * 0.96, 0.706, 0.205), (s * 0.222, 0.801, -0.85)], 0.023)
        x = s * 1.5
        g.place(side + "UpperArm", "Epaulette")
        g.box("shade", (x, 0, 1.962), (1.049, 1.09, 0.135), 0.048)
        g.box("gold", (x, 0, 2.022), (1.091, 1.126, 0.119), 0.046)
        g.box("sun", (x, 0, 2.081), (0.978, 0.973, 0.032), 0.016)
        g.box("gold", (x, 0, 2.097), (0.898, 0.898, 0.027), 0.013)
        for j in range(14):
            u = (j - 6.5) * 0.074
            h = 0.206 + 0.051 * cos(u * pi)
            for a, b in ((s * 0.516, u), (u, -0.527), (u, 0.527)):
                p = V((x + a, b, 1.986))
                q = p + V((0.044 * a, 0.044 * b, -h))
                g.rod("sun" if j % 3 == 1 else "gold", p, q, 0.034, 0.01, 10)
        g.place(side + "LowerArm", "Regimental cuff")
        g.box("navy", (x, 0, 0.461), (1.046, 1.047, 0.359), 0.041)
        for z in (0.323, 0.576, 0.643):
            g.box("gold", (x, 0, z), (1.058, 1.063, 0.037), 0.013)
        for i in range(3):
            stud(g, x + s * (0.361 - 0.143 * i), -0.539, 0.466, 0.044, "gold")
        g.place(side + "UpperLeg", "Breeches")
        g.box("cream", (0.5 * s, 0, -0.431), (1.009, 1.015, 0.996), 0.047)
        boots(g, side, s, "iron")
    sabre(g)
