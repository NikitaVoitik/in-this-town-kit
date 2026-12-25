"""The foot soldiers: "Roman", "French", "Math", "Physics", "Chemistry", "Biology", "History".

They look to -Y and stand on z = 0. The detailed ones use the body of Roblox's BlockyCharacter (CC BY 4.0, see CREDITS.md).
soldier() makes one pose as a mesh, posed() one with his hands where you want them.
enlist() adds an army of your own, after which s.troops, s.one and Herd know it: see the end of library/people/greeks/men.py."""

from dataclasses import dataclass
from math import atan2, cos, pi, sin, sqrt, tau

import bpy
from mathutils import Vector as V

from engine.anim import R, T
from engine.mesh import Mesh
from engine.project import asset
from library.armies.palette import ACCENT, ARMIES, BOOT, COATS, CREAM, DARK, GOLD, INK, PANTS, SKINS, tile

R15 = {}
WHITE = "#ffffff"
STEEL = "#adbccd"
SILVER = "#edf6ff"
WOOD = "#74402a"


def read_body(source=None):
    """Use the locked rig's rest mesh or import the template in isolation and remove only the import."""
    if R15:
        return
    if source is None:
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=str(asset("source/BlockyCharacter.fbx")))
        incoming = set(bpy.data.objects) - before
        source = {o.name.split("_Geo")[0]: o for o in incoming if o.type == "MESH" and "_Geo" in o.name}
    else:
        incoming = []
    bpy.context.view_layer.update()
    for name, obj in source.items():
        w = obj.matrix_world
        R15[name] = (
            [w @ v.co for v in obj.data.vertices],
            [tuple(f.vertices) for f in obj.data.polygons],
            [(w.to_3x3() @ f.normal).normalized() for f in obj.data.polygons],
        )
    for ob in incoming:
        bpy.data.objects.remove(ob, do_unlink=True)


def body_part(g, key, p, size, c, **kw):
    verts, faces, normals = R15[key]
    lo = V(tuple(min(v[k] for v in verts) for k in range(3)))
    hi = V(tuple(max(v[k] for v in verts) for k in range(3)))
    with g.at(T(p)):
        g.solid(
            [tuple((v[k] - (hi[k] + lo[k]) / 2) * size[k] / (hi[k] - lo[k]) for k in range(3)) for v in verts],
            faces,
            normals,
            c,
            bounds=size,
            **kw,
        )


def part_between(g, key, a, b, w, d, c, overlap=0, **kw):
    axis = V(b) - V(a)
    with g.at(T((V(a) + V(b)) * 0.5) @ V((0, 0, 1)).rotation_difference(axis.normalized()).to_matrix().to_4x4()):
        body_part(g, key, (0, 0, 0), (w, d, axis.length + overlap), c, **kw)


def cockade(g, p, r=0.167):
    for i, c in enumerate(("#ee293f", WHITE, "#1645c7")):
        g.tube(V(p) + V((0, -i * 0.02, 0)), V(p) + V((0, -0.026 - i * 0.02, 0)), r * (1 - 0.33 * i), c, 16)


def history_bicorne(g, hero, writing):
    # Form the crown and folds as one piece over the rounded block head.
    # Drop the ends over the wig. The rear needs room for the hair roll.
    # The seated recruit raises the front fold slightly as his head bows.
    felt = "#542b1a"

    def profile(t, sign):
        spread = max(0, 1 - t * t)
        z0 = 0.145 + (0.223 - 0.021 * sign) * spread ** (1.78 if sign < 0 else 1.82)
        z1 = 0.207 + (0.732 + sign * (0.036 - (0.091 if writing else 0))) * (1 - abs(t) ** 2.56) ** 1.15
        y0 = 0.727 * (1 - t**4) ** 0.56 + 0.04 if sign > 0 else -0.721 * spread**0.39 - 0.027
        y1 = sign * (0.046 + 0.299 * (1 - abs(t) ** 2.7) ** 0.58)
        return y0, z0, y1, z1

    steps = 32 if hero else 12
    body, edges = [], [[], []]
    for i in range(steps + 1):
        t = sin(pi * (i / steps - 0.5))
        x = 0.91 * t
        sides = []
        for side, sign in enumerate((-1, 1)):
            y0, z0, y1, z1 = profile(t, sign)
            seam = 1 - min(0.46, 0.048 / (z1 - z0))
            y, z = y0 + (y1 - y0) * seam, z0 + (z1 - z0) * seam
            sides.append([(x, y0, z0), (x, y, z)])
            hem = [
                (x, y - sign * 0.072, z),
                (x, y + sign * 0.008, z),
                (x, y1 + sign * 0.008, z1),
                (x, y1 - sign * 0.072, z1),
            ]
            edges[side].append(hem if sign == 1 else hem[::-1])
        mid = 0.172 + 0.657 * (1 - abs(t) ** 2.56) ** 1.15
        # Allow a slight convex bow over the back of the wig.
        (_, yb, zb), (_, yt, zt) = sides[1]
        back = (x, (yb + yt) / 2 + 0.123 * (1 - t * t), (zb + zt) / 2)
        body.append([sides[0][0], sides[1][0], back, sides[1][1], (x, 0, mid), sides[0][1]])
    g.loft(body, felt)
    for hem in edges:
        g.loft(hem, GOLD)
    # Anchor the pin to the new front fold in either pose.
    y0, z0, y1, z1 = profile(-0.20 / 0.91, -1)
    pin = (-0.20, (y0 + y1) / 2 - 0.017, (z0 + z1) / 2)
    with g.at(T(pin) @ R("X", -atan2(y1 - y0, z1 - z0)) @ R("Z", -0.205)):
        n = 16 if hero else 8
        step, depth = (0.02, 0.026) if hero else (0.019, 0.023)
        for i, (radius, colour) in enumerate(((0.119 if hero else 0.122, GOLD), (0.105, CREAM), (0.082, WHITE))):
            g.tube((0, -i * step, 0), (0, -i * step - depth, 0), radius, colour, n)
        # Map the flag's scroll and wax seal onto the front cap of the pin.
        # The central circle excludes the rectangular flag border.
        u, v = tile("flag", "History")
        g.uv[-n:] = [
            ((u + 0.5 + 0.415 * cos(tau * i / n)) / 8, 1 - (v + 0.479 - 0.415 * sin(tau * i / n)) / 8) for i in range(n)
        ]


def history_wig(g, hero, writing):
    """Powdered side rolls, combed back into a short tied queue."""
    pearl, ash = "#fff9ee", "#ede7dc"

    def hair(rings, colour, tone):
        # Bake soft shadow into the recesses. Keep the existing shared shader.
        start, first, corner = len(g.v), len(g.f), len(g.col)
        g.loft(rings, colour, smooth=True)
        for face in g.f[first:]:
            for vertex in face:
                row, i = divmod(vertex - start, len(rings[0]))
                value = tone(row, i)
                r, green, b, alpha = g.col[corner]
                g.col[corner] = (r * value, green * value, b * value, alpha)
                corner += 1

    # Sweep the hair around the block head and gather it below the occiput.
    steps = 48 if hero else 12
    back = [[] for _ in range(4)]
    for i in range(steps + 1):
        a = pi * i / steps
        x, y = cos(a), sin(a)
        r = (abs(x) ** 3.8 + y**3.8) ** (-1 / 3.8)
        x, y = x * r, y * r
        for ring, (w, depth, z) in zip(
            back,
            [
                (0.503, 0.465, -0.466 + 0.211 * x * x),
                (0.606, 0.548, -0.344 + 0.121 * x * x),
                (0.633, 0.548, 0.117),
                (0.601, 0.534, 0.382),
            ],
        ):
            ridge = 0.011 * cos(i * pi / 2) if hero and z > -0.3 else 0
            ring.append(((w + ridge) * x, 0.126 + (depth + ridge) * y, z))
    hair(back, ash, lambda row, j: (0.62, 0.88, 1, 0.72)[row] * (0.95 + 0.05 * cos(j * pi / 2)))
    for h in (-1, 1):
        # The two rolls have different lengths and a softly tucked return.
        # Each front end folds into a small spiral on the close-detail model.
        for k in range(2):
            x = h * (0.692 - 0.014 * k)
            z = 0.068 - 0.257 * k
            front = -0.287 + 0.092 * k
            end = 0.483 + 0.037 * k
            rad = 0.144 - 0.01 * k
            n = 14 if hero else 7
            sections = (
                [
                    (end, 0.49),
                    (end - 0.117, 0.91),
                    (0.077, 1.02),
                    (front + 0.077, 1.0),
                    (front + 0.013, 0.90),
                    (front, 0.69),
                    (front + 0.016, 0.19),
                ]
                if hero
                else [(end, 0.57), (0.186, 1.01), (front + 0.065, 1), (front, 0.70)]
            )
            rings = []

            def curl_point(dx, y, dz):
                t = (y - front) / (end - front)
                centre = x - h * 0.154 * t**4
                height = z - 0.045 * t**2 + 0.018 * sin(pi * t)
                # Turn the mouth of each curl out from the temple.
                a = h * 0.43 * max(0, 1 - t * 3) ** 2
                return centre + dx * cos(a), y + dx * sin(a), height + dz

            for y, scale in sections:
                rings.append(
                    [curl_point(rad * scale * cos(tau * i / n), y, rad * scale * sin(tau * i / n)) for i in range(n)]
                )

            def shade(row, i):
                if row == 0:
                    return 0.66
                if row >= len(sections) - 2 and hero:
                    return 0.96
                angle = tau * i / n
                return 0.69 + 0.31 * max(0, h * cos(angle) * 0.939 + sin(angle) * 0.343)

            hair(rings, pearl if k == 0 else "#f5ede1", shade)
            if hero:
                coil = []
                for i in range(24):
                    t = i / 23
                    a = 0.5 + 2.67 * pi * t
                    r = 0.009 + 0.096 * t
                    coil.append(
                        [
                            curl_point(h * (r + 0.009 * q) * cos(a), front - 0.006, (r + 0.009 * q) * sin(a))
                            for q in (-1, 1)
                        ]
                    )
                for l, r in zip(coil, coil[1:]):
                    pts = [l[0], l[1], r[1], r[0]]
                    g.panel(pts if h == 1 else pts[::-1], "#a3a09d")
    # Keep the queue hanging down when the writer bows over the page.
    with g.at(T((0, 0.625, -0.237)) @ R("X", -0.433 if writing else 0)):
        n = 16 if hero else 7

        def lock(profile, colour):
            sections = [
                [(w * cos(i * tau / n), y + d * sin(i * tau / n), z) for i in range(n)] for z, y, w, d in profile
            ]
            if colour == pearl:
                hair(
                    sections,
                    colour,
                    lambda row, j: (0.77, 0.96, 1, 0.65, 0.86, 0.96, 0.87)[row] * (0.92 + 0.08 * cos(j * tau * 5 / n)),
                )
            else:
                g.loft(sections, colour, smooth=True)

        lock(
            [
                (-0.787, 0.323, 0.035, 0.037),
                (-0.688, 0.254, 0.124, 0.089),
                (-0.538, 0.227, 0.152, 0.121),
                (-0.288, 0.201, 0.089, 0.081),
                (-0.144, 0.147, 0.166, 0.135),
                (0.015, 0.034, 0.24, 0.128),
                (0.185, -0.171 if writing else -0.082, 0.295, 0.10),
            ],
            pearl,
        )
        ribbon = "#191829"
        lock([(-0.342, 0.207, 0.128, 0.113), (-0.213, 0.186, 0.14, 0.121)], ribbon)
        for h in (-1, 1):
            with g.at(T((h * 0.123, 0.31, -0.266)) @ R("Y", -h * 0.167)):
                g.box((0, 0, 0), (0.192, 0.074, 0.126), ribbon, 0.033 if hero else 0)
            if hero:
                g.beam((h * 0.028, 0.318, -0.283), (h * 0.177, 0.346, -0.47), 0.062, 0.023, ribbon)
        g.box((0, 0.351, -0.284), (0.107, 0.072, 0.102), "#2c293a", 0.024 if hero else 0)


def helmet(g, a, hero, writing=False):
    c, b, e = COATS[a], DARK[a], ACCENT[a]
    n = 24 if hero else 8
    # Origin is the centre of the head.
    if a == "French":
        g.turned([(0.32, 0.748), (1.17, 0.837)], INK, n)
        g.turned([(0.29, 0.745), (0.34, 0.771)], BOOT, n)
        g.turned([(1.09, 0.847), (1.155, 0.85)], GOLD, n)
        g.tube((0, -0.42, 0.265), (0, -0.42, 0.327), 0.65, BOOT, n)
        g.tube((0, 0, 1.14), (0, 0, 1.21), 0.858, BOOT, n)
        if hero:
            # Gilt plate and embossed eagle below the cockade.
            with g.at(T((0, -0.807, 0.701)) @ R("Y", pi / 4)):
                g.box((0, 0, 0), (0.327, 0.078, 0.327), GOLD, 0.022)
                g.box((0, -0.048, 0), (0.247, 0.034, 0.247), "#ad5d27", 0.016)
            g.ball((0, -0.884, 0.68), (0.089, 0.037, 0.086), GOLD)
            for h in (-1, 1):
                g.beam((0, -0.88, 0.655), (h * 0.171, -0.864, 0.781), 0.056, 0.034, GOLD)
            cockade(g, (0, -0.844, 1.055), 0.16)
            for h in (-1, 1):
                for dz in (0, 0.066):
                    prev = None
                    for k in range(13):
                        t = k / 12
                        x = h * (0.12 + t * 0.566)
                        p = (x, -((0.821**2 - x * x) ** 0.5), 0.57 - 0.134 * sin(pi * t) + 0.2 * t + dz)
                        if prev:
                            g.tube(prev, p, 0.022, GOLD, 6)
                        prev = p
                g.ball(prev, (0.062, 0.062, 0.062), GOLD, 8)
            g.ball((0, -0.63, 1.397), (0.213, 0.213, 0.255), e, 12)
        else:
            g.tube((0, -0.54, 1.18), (0, -0.54, 1.53), 0.195, e, 5)
    elif a == "Roman":
        g.turned([(0.19, 0.769), (0.44, 0.767), (0.705, 0.615), (0.844, 0.27)], STEEL, n)
        g.turned([(0.22, 0.863), (0.31, 0.863)], GOLD, n)
        g.box((0, 0.48, -0.008), (1.49, 0.6, 0.46), "#64758d", 0.079 if hero else 0)
        for h in (-1, 1):
            with g.at(T((h * 0.584, -0.34, -0.065)) @ R("Z", h * 0.37)):
                g.box((0, 0, 0), (0.225, 0.52, 0.73), STEEL, 0.065 if hero else 0)
                if hero:
                    g.box((0, -0.27, 0.1), (0.12, 0.06, 0.12), GOLD, 0.023)
        # Horsehair fan with a gilded socket and dark quill roots.
        for r0, r1, color in [(0.65, 0.94, GOLD), (0.92, 1.475, COATS[a])]:
            rings = []
            for j in range(17 if hero else 7):
                t = -1.05 + 2.55 * j / (16 if hero else 6)
                rings.append(
                    [(w, r * sin(t), r * cos(t)) for w, r in [(-0.16, r0), (-0.21, r1), (0.21, r1), (0.16, r0)]]
                )
            g.loft(rings, color)
        if hero:
            for j in range(14):
                t = -0.94 + j * 0.18
                g.beam((0, 0.98 * sin(t), 0.98 * cos(t)), (0, 1.46 * sin(t), 1.46 * cos(t)), 0.447, 0.028, "#ab1727")
    elif a == "History":
        history_bicorne(g, hero, writing)
        history_wig(g, hero, writing)
    else:
        # Distinctive schools of armour with a shared dark visor band.
        g.turned([(0.265, 0.743), (0.406, 0.786), (0.70, 0.685), (0.848, 0.405)], c, n)
        g.turned([(0.226, 0.788), (0.362, 0.792)], b, n)
        g.turned([(0.34, 0.798), (0.382, 0.798)], e, n)
        if a == "Math":
            g.box((0, 0, 0.849), (1.55, 1.5, 0.141), c, 0.058 if hero else 0)
            g.box((0, 0, 0.92), (1.54, 1.49, 0.045), b)
        elif a == "Physics":
            for h in (-1, 1):
                g.tube((h * 0.54, 0, 0.064), (h * 0.848, 0, 0.064), 0.324, b, n)
                g.tube((h * 0.83, 0, 0.064), (h * 0.88, 0, 0.064), 0.215, e, n)
                g.beam((h * 0.77, -0.08, 0.295), (h * 0.917, 0.22, 0.93), 0.115, 0.115, e)
        elif a == "Chemistry":
            g.box((0, -0.612, 0.007), (1.355, 0.12, 0.099), b)
            for h in (-1, 1):
                g.tube((h * 0.337, -0.515, 0.008), (h * 0.337, -0.704, 0.008), 0.324, b, n)
                g.tube((h * 0.337, -0.704, 0.008), (h * 0.337, -0.72, 0.008), 0.25, "#8efaff", n)
                if hero:
                    g.beam((h * 0.337 - 0.127, -0.732, 0.041), (h * 0.337 + 0.006, -0.732, 0.174), 0.048, 0.025, WHITE)
                    g.tube((h * 0.56, 0, 0.014), (h * 0.731, 0, 0.014), 0.2, b, 14)
        else:
            for h in (-1, 1):
                with g.at(T((h * 0.434, 0.075, 0.689)) @ R("Y", h * 0.81)):
                    g.turned([(-0.09, 0.065), (0.39, 0.228), (0.826, 0.012)], "#8bca36", n)
        if hero:
            g.box((0, -0.735, 0.512), (0.483, 0.112, 0.459), e, 0.037)
            g.box((0, -0.781, 0.512), (0.431, 0.093, 0.407), b, 0.034, front=("badge", a))
            for h in (-1, 1):
                for i in range(3):
                    t = 0.477 + i * 0.249
                    g.ball((h * 0.754 * sin(t), -0.754 * cos(t), 0.469), (0.042, 0.041, 0.045), e, 8)


def weapon(g, a, hero):
    n = 16 if hero else 6
    c, b, e = COATS[a], DARK[a], ACCENT[a]
    if a == "French":
        with g.at(R("X", -0.22) @ R("Y", -0.073)):
            g.box((0, 0, -0.76), (0.258, 0.398, 1.69), WOOD, 0.042 if hero else 0)
            g.box((0, 0, 0.954), (0.182, 0.254, 2.52), WOOD, 0.029 if hero else 0)
            g.tube((0, -0.123, 0.013), (0, -0.123, 3.54), 0.105, "#64728a", n)
            if hero:
                g.box((0, 0, -1.551), (0.274, 0.444, 0.12), GOLD, 0.026)
                g.box((-0.113, -0.03, 0.44), (0.089, 0.243, 0.445), GOLD, 0.025)
                g.tube((0, -0.123, 3.54), (0, -0.123, 3.55), 0.079, INK, n)
                g.tube((-0.098, -0.123, 3.28), (-0.098, -0.123, 4.245), 0.067, SILVER, 4, 0.008)
            for z in (0.67, 1.387, 2.117) if hero else (2.117,):
                g.box((0, -0.052, z), (0.235, 0.402, 0.095), STEEL)
    elif a == "Math":
        g.box((0, 0, 0.765), (0.321, 0.175, 5.75), "#ffb91e", 0.022 if hero else 0)
        g.box((0, -0.085, 0.765), (0.306, 0.019, 5.68), "#ffdf55")
        if hero:
            for j in range(42):
                w = 0.08 if j % 5 else 0.206
                g.box((0.151 - w / 2, -0.102, -1.93 + j * 0.13), (w, 0.02, 0.031), b)
        else:
            g.box((0.097, -0.102, 0.767), (0.039, 0.017, 5.68), b)
        g.tube((0, 0, 3.5), (0, 0, 3.708), 0.205, b, n)
        g.tube((0, 0, 3.7), (0, 0, 4.436), 0.319, STEEL, 4, 0.007)
    elif a in ("Roman", "Biology"):
        g.tube((0, 0, -2.16), (0, 0, 3.7), 0.093, WOOD, n)
        g.tube((0, 0, 3.36), (0, 0, 3.75), 0.141, GOLD, n)
        g.turned([(3.711, 0.066), (4.03, 0.262), (4.685, 0.01)], SILVER if a == "Roman" else "#8ce85a", 6, False)
        if a == "Biology":
            for h in (-1, 1):
                g.tube((0, 0, 3.5), (h * 0.435, 0.052, 4.053), 0.17, "#44b538", 5, 0.009)
    elif a == "Chemistry":
        g.turned([(0.025, 0.28), (0.244, 0.44), (0.528, 0.424), (0.86, 0.152), (1.123, 0.152)], "#9ffff1", n)
        g.turned([(0.01, 0.297), (0.198, 0.455), (0.53, 0.45), (0.595, 0.397)], "#72ec33", n)
        g.tube((0, 0, 1.03), (0, 0, 1.16), 0.226, "#cfffff", n)
        g.tube((0, 0, 1.157), (0, 0, 1.326), 0.159, WOOD, n)
        g.beam((0, 0, 1.277), (0.157, 0, 1.518), 0.07, 0.07, INK)
        if hero:
            for z in (0.15, 0.26, 0.37, 0.48):
                g.box((0, -0.449, z), (0.188, 0.03, 0.041), WHITE)
    elif a == "Physics":
        g.box((0, 0, 0.3), (0.28, 0.321, 1.66), BOOT, 0.045 if hero else 0)
        g.box((0, -0.578, 0.638), (0.544, 1.892, 0.582), b, 0.1 if hero else 0)
        for y in (-0.58, -0.93, -1.28):
            g.tube((0, y, 0.638), (0, y - 0.124, 0.638), 0.393, e, n)
        g.tube((0, -1.473, 0.638), (0, -1.848, 0.638), 0.46, c, n)
        g.tube((0, -1.848, 0.638), (0, -1.877, 0.638), 0.36, INK, n)
        g.tube((0, -1.877, 0.638), (0, -1.886, 0.638), 0.219, e, n)
    else:
        g.tube((0, 0, -0.613), (0, 0, 0.65), 0.11, WOOD, n)
        g.box((0, 0, 0.569), (0.918, 0.226, 0.139), GOLD, 0.042 if hero else 0)
        g.turned([(0.60, 0.12), (0.77, 0.221), (2.851, 0.152), (3.36, 0.008)], SILVER, 4, False)
        if hero:
            g.ball((0, 0, -0.622), (0.134, 0.134, 0.134), GOLD)


def shield(g, a, hero):
    if a == "Roman":
        g.box((0, 0, 0), (1.891, 0.237, 2.858), GOLD, 0.108 if hero else 0, front=("special", a))
        if hero:
            g.box((0, -0.15, 0), (0.557, 0.11, 0.603), GOLD, 0.04)
            for h in (-1, 1):
                g.box((h * 0.898, -0.111, 0), (0.071, 0.064, 2.77), GOLD, 0.025)
                g.box((0, -0.111, h * 1.377), (1.823, 0.061, 0.071), GOLD, 0.024)
                for k in (-1, 1):
                    for j in range(3):
                        g.ball((h * 0.779, -0.131, k * (1.237 - j * 0.237)), (0.041, 0.032, 0.041), "#ffed9c", 8)
            g.tube((0, -0.191, 0), (0, -0.37, 0), 0.24, STEEL, 12, 0.14)
    else:
        # Solid semi-circular field protractor. The scale follows the rim.
        n = 32 if hero else 10
        if hero:
            g.box((0, -0.111, -0.303), (2.582, 0.065, 0.114), DARK[a], 0.022)
            for j in range(36):
                t, t2 = j * pi / 36, (j + 1) * pi / 36
                g.beam(
                    (1.269 * cos(t), -0.113, 1.269 * sin(t)),
                    (1.269 * cos(t2), -0.113, 1.269 * sin(t2)),
                    0.039,
                    0.042,
                    GOLD,
                )
                if j % 6 == 0:
                    g.tube(
                        (1.211 * cos(t), -0.109, 1.211 * sin(t)),
                        (1.211 * cos(t), -0.146, 1.211 * sin(t)),
                        0.033,
                        SILVER,
                        10,
                    )
        points = [(-1.28, -0.413), (1.28, -0.413)] + [
            (1.28 * cos(pi * i / n), 1.28 * sin(pi * i / n)) for i in range(n + 1)
        ]
        for y, s in ((-0.111, 1), (0.111, -1)):
            pts = points[::s]
            g.panel(
                [(x, y, z) for x, z in pts],
                WHITE,
                ("special", a),
                [(0.5 + x / 2.56, 0.5 + z / 2.56) for x, z in pts],
            )
        for (x, z), (X, Z) in zip(points, points[1:] + points[:1]):
            g.panel([(x, -0.111, z), (x, 0.111, z), (X, 0.111, Z), (X, -0.111, Z)], DARK[a])


CYCLE = {"march": 20, "charge": 14, "stand": 1, "write": 1}  # kinds of movement: frames in one loop
STEP = {"march": 1.58, "charge": 2.13}
MORE_STEPS = {}  # of the armies that join with enlist(): mode -> (studs of a step, running?)
OTHERS = {}  # first word(s) of an army's name -> the function that builds its men
RUNNERS = []  # the armies among them that have a movement called run; everybody else charges


def enlist(name, build, loops=None, steps=None, running=()):
    """Add an army. Afterwards s.troops, s.one and Herd know it.

    build(army, hero, phase, mode, standard, slope) -> Mesh of one man. army is the whole name, so "Spartan 2 bare" can mean something.
    loops   new kinds of movement: mode -> frames in one loop
    steps   mode -> studs of one step, for the modes in which he walks
    running the modes of these that are a run
    A movement has one length and one step for all armies: choose a new name if yours differs."""
    OTHERS[name] = build
    loops, steps = loops or {}, steps or {}
    if "run" in loops:
        RUNNERS.append(name)
    for mode, frames in loops.items():
        if mode not in STEP:
            CYCLE.setdefault(mode, frames)
            MORE_STEPS[mode] = steps.get(mode, 0), mode in running


def other(army):
    """The builder of an army that has joined with enlist(), or None."""
    return next((OTHERS[k] for k in sorted(OTHERS, key=len, reverse=True) if army.startswith(k)), None)


def runs(army):
    """Does this army have the movement "run"? The others use "charge" when they are fast."""
    return army.startswith(tuple(RUNNERS))


def gait(phase, mode):
    """One loop per two strides. Contact moves exactly opposite the carrier."""
    if mode in MORE_STEPS:
        return MORE_STEPS[mode][0], 0, MORE_STEPS[mode][1]
    stride = STEP.get(mode, 0)
    run = mode == "charge"
    bob = (-0.124 * cos(tau * phase) ** 2 if stride else 0) + (0.136 * sin(tau * phase) ** 2 if run else 0)
    return stride, bob, run


@dataclass
class Stance:
    """Changes to the way a soldier holds himself. Angles in radians, None = as his movement has it."""

    arms: object = None  # function (g, hero, hips): draws both arms and what they hold
    helmet: object = None  # function (g, army, hero): what he wears on his head
    lean: float = None  # forward
    twist: float = None  # of the shoulders
    nod: float = None
    look: float = 0.0  # head to the side
    drop: float = 0.0  # hips this much lower


def soldier(a, hero=False, phase=0, mode="stand", standard=False, slope=0, stance=None):
    """One man of army a ("Roman", "French", "Math", "Physics", "Chemistry", "Biology", "History", or one that has joined with enlist).

    hero: with rounded edges, for the men near the camera. phase 0..1: where he is in the loop of his movement `mode`.
    standard: he carries the flag. slope: the ground rises to his back by this much per stud."""
    if other(a):
        return other(a)(a, hero, phase, mode, standard, slope)
    if hero:
        read_body()
    own = stance or Stance()
    g = Mesh()
    c, b, e = COATS[a], DARK[a], ACCENT[a]
    skin = SKINS[ARMIES.index(a)]
    stride, bob, run = gait(phase, mode)
    sit = mode == "write"
    if sit and a != "History" and not stance:
        raise ValueError("write is the seated History uniform")
    hips = 1.267 if sit else 2.035 + (bob + own.drop)
    wave = cos(phase * tau) if stride else 0
    swing = sin(phase * tau) if stride else 0
    for h, side in ((-1, "Right"), (1, "Left")):
        t = (phase + (0.5 if h == 1 else 0)) % 1 * 2
        u = max(t - 1, 0)
        lift = sin(pi * u) ** 2
        z = (0.292 if not run else 0.653) * lift
        y = stride * (t - 0.5 - 2 * u * u * (3 - 2 * u))
        x = h * 0.532
        hip = (x, 0, hips + 0.053)
        ankle = (x, -0.98 if sit else y, z + 0.31)
        knee = (x, -0.98, 1.287) if sit else (x, y * 0.5 - 0.171 * lift, (hips + 0.31 + z) * 0.5)
        trouser = PANTS[a]
        if hero:
            part_between(g, side + "UpperLeg", knee, hip, 0.998, 1, trouser, 0.132)
            part_between(g, side + "LowerLeg", ankle, knee, 0.996, 0.993, BOOT, 0.115)
            body_part(g, side + "Foot", (x, ankle[1] - 0.062, z + 0.171), (1, 1.145, 0.322), BOOT)
            g.box((x, ankle[1] - 0.067, z + 0.056), (1.022, 1.186, 0.109), "#111426", 0.041)
            g.beam(V(knee) * 0.84 + V(ankle) * 0.16, V(knee) * 0.96 + V(ankle) * 0.04, 1.024, 1.014, "#463542", 0.028)
        else:
            g.beam(knee, hip, 0.997, 0.97, trouser)
            g.beam((x, ankle[1], z + 0.244), knee, 0.988, 0.989, BOOT)
            g.box((x, ankle[1] - 0.07, z + 0.135), (1, 1.15, 0.269), BOOT)
    # Adapt stance contacts to the plane without tipping the helmets downhill.
    # Local +Y is the rear. Taper out just below the hip so the belt stays level.
    if slope:
        g.v = [(x, y, z + slope * y * min(1, max(0, (hips - z) / 0.79))) for x, y, z in g.v]
    lean = 0.145 if sit else (0.187 if run else (0.031 if stride else 0))
    nod = (0.288 if sit else -lean * 0.55) if own.nod is None else own.nod
    twist, turn = (0.034 * wave, -0.025 * wave) if own.twist is None else (own.twist, -own.twist + own.look)
    with g.at(T((0, 0, hips)) @ R("X", lean if own.lean is None else own.lean) @ R("Z", twist)):
        if hero:
            # One continuous panel across the two R15 torso segments.
            for name in ("UpperTorso", "LowerTorso"):
                verts, faces, normals = R15[name]
                with g.at(T((0, 0, 1))):
                    g.solid(
                        [(v.x, v.y, v.z - 1) for v in verts],
                        faces,
                        normals,
                        c,
                        ("front", a),
                        ("back", a),
                        bounds=(2, 1, 2),
                    )
            g.box((0, 0, 0.318), (2.045, 1.044, 0.283), BOOT, 0.03)
            g.box((0, -0.549, 0.318), (0.483, 0.09, 0.331), GOLD, 0.022)
            g.box((0, -0.599, 0.318), (0.354, 0.02, 0.216), b)
            g.box((0.085, -0.623, 0.318), (0.21, 0.036, 0.053), GOLD, 0.013)
            for h in (-1, 1):
                g.box((h * 0.81, -0.535, 0.318), (0.107, 0.039, 0.316), "#524153", 0.015)
                if a == "Roman":
                    for i in range(4):
                        g.box((0, -0.518, 1.951 - i * 0.297), (1.698, 0.049, 0.043), SILVER, 0.019)
                        g.ball((h * 0.717, -0.559, 1.866 - i * 0.297), (0.056, 0.035, 0.057), GOLD, 10)
                    if h == 1:
                        g.beam((-0.894, -0.587, 1.886), (0.609, -0.587, 0.467), 0.18, 0.05, WOOD, 0.024)
                elif a in ("French", "History"):
                    for i in range(5):
                        g.ball((h * (0.512 - 0.035 * i), -0.518, 1.715 - i * 0.254), (0.054, 0.03, 0.054), GOLD, 10)
                    g.beam(
                        (h * 0.903, -0.563, 1.901),
                        (-h * 0.806, -0.563 + 0.03 * h, 0.49),
                        0.21,
                        0.059,
                        CREAM if a == "French" else "#d28a3e",
                        0.025,
                    )
                else:
                    for z in (0.716, 0.976):
                        g.ball((h * 0.818, -0.517, z), (0.049, 0.029, 0.049), GOLD, 8)
                    g.beam((0, -0.523, 1.864), (h * 0.65, -0.523, 1.202), 0.047, 0.042, e, 0.013)
                    g.beam((0, -0.523, 0.562), (h * 0.65, -0.523, 1.202), 0.047, 0.042, e, 0.013)
            g.box((0, 0, 1.977), (1.358, 1.052, 0.209), e if a == "French" else b, 0.055)
        else:
            g.box((0, 0, 1), (2, 1, 2), c, front=("front", a), back=("back", a))
        with g.at(T((0, 0, 2.60)) @ R("X", nod) @ R("Z", turn)):
            g.box(
                (0, 0, 0),
                (1.2, 1.2, 1.2),
                skin,
                0.3 if hero else 0.266,
                8 if hero else 1,
                front=("head", a),
                smooth=hero,
            )
            if hero and a != "History":
                g.box((0, 0.36, 0.065), (1.246, 0.561, 0.91), "#3b2530", 0.18, 3)
                for h in (-1, 1):
                    g.box((h * 0.574, 0, 0.077), (0.15, 0.55, 0.49), "#482a29", 0.066)
            elif a == "French":
                g.box((0, 0.365, 0.037), (1.18, 0.535, 0.792), "#3b2530")
            if own.helmet:
                own.helmet(g, a, hero)
            else:
                helmet(g, a, hero, writing=sit and not stance)
        if own.arms:
            own.arms(g, hero, hips)
            return g
        for h, side in ((-1, "Right"), (1, "Left")):
            carry = h == -1 or (a in ("Math", "Roman") and not standard)
            ang = -0.055 + h * 0.44 * wave if not carry else -0.243 + h * 0.038 * wave
            if sit:
                ang = -1.047
            low = -1.717 if sit else (-1.32 if carry else ang - 0.104)
            x = h * 1.526
            S = V((x, 0, 1.75))
            E = S + V((0, 0.72 * sin(ang), -0.72 * cos(ang)))
            hand = E + V((0, 0.876 * sin(low), -0.876 * cos(low)))
            if hero:
                if sit:
                    # Forward reach under a level shoulder board.
                    body_part(g, side + "UpperArm", (x, -0.214, 1.577), (0.985, 1.43, 0.723), c)
                else:
                    part_between(g, side + "UpperArm", E, S + V((0, 0, 0.193)), 0.985, 0.994, c, 0.091)
                part_between(
                    g,
                    side + "LowerArm",
                    hand,
                    E,
                    0.987,
                    0.992,
                    c,
                    0.121,
                    front=("cuff", a),
                    back=("cuff", a),
                    sides=("cuff", a),
                )
                g.box(E, (1.004, 1.004, 0.958 if sit else 1.004), c, 0.105, 3)
                with g.at(T(hand) @ R("X", -pi / 2 - lean if carry and not sit else low)):
                    body_part(
                        g, side + "Hand", (0, 0, -0.086), (0.99, 0.994, 0.552 if carry and not sit else 0.381), skin
                    )
                g.box((x, 0, 1.964), (0.98, 1.039, 0.146), e if a != "French" else "#e92535", 0.045)
                g.box((x, 0, 2.033), (0.953, 1.047, 0.042), GOLD, 0.017)
                g.box((x, 0, 2.06), (0.79, 0.877, 0.052), c if a != "French" else "#eb373a", 0.023)
                g.ball((x - h * 0.293, -0.008, 2.089), (0.082, 0.083, 0.031), GOLD, 8)
                for k in range(6):
                    g.tube(
                        (x + h * 0.452, k * 0.141 - 0.353, 1.815),
                        (x + h * 0.452, k * 0.141 - 0.353, 2.01),
                        0.059,
                        GOLD,
                        8,
                    )

            else:
                g.beam(E, (x, 0, 1.953), 0.98, 0.988, c)
                if a == "French":
                    g.box((x, 0, 1.967), (0.991, 1.021, 0.151), "#e92535")
                g.beam(hand, E, 0.98, 0.989, c, front=("cuff", a), back=("cuff", a), sides=("cuff", a))
                with g.at(T(hand) @ R("X", -pi / 2 - lean if carry and not sit else low)):
                    g.box((0, 0, -0.083), (0.98, 0.98, 0.523 if carry else 0.365), skin)
            if sit:
                if h == -1:
                    tip = hand + V((0.368, -0.39, 0))
                    tip.z = (2.116 - hips - tip.y * sin(lean)) / cos(lean)
                    axis = V((-0.427, 0.49, 1.472))
                    g.tube(tip, tip + axis * 0.119, 0.009, WOOD, 6, 0.067)
                    g.tube(tip + axis * 0.117, tip + axis, 0.067, "#ffb82c", 6)
                    g.tube(tip + axis * 0.914, tip + axis * 0.973, 0.074, STEEL, 8)
                    g.tube(tip + axis * 0.974, tip + axis * 1.065, 0.069, "#f77c78", 8)
                continue
            if carry:
                with g.at(T(hand + V((0, -0.078, 0))) @ R("X", -lean + 0.024 * swing)):
                    if h == 1:
                        with g.at(T((-0.27, -0.384, -0.25 if a == "Roman" else -0.36))):
                            shield(g, a, hero)
                    elif standard:
                        g.tube((0, 0, -2.54), (0, 0, 11.86), 0.114, WOOD, 10)
                        with g.at(T((0, 0, 11.86))):
                            flag(g, a, 7.15, 5.27, phase)
                    else:
                        with g.at(T((0, -0.238, 0.372) if a == "Chemistry" else (0, 0, 0))):
                            weapon(g, a, hero)
    return g


def reach(shoulder, hand, upper=0.72, lower=0.876, pole=(0, 0.4, -1)):
    """Elbow and hand of an arm that reaches for a point; pole: where the elbow goes."""
    S, H = V(shoulder), V(hand)
    d = H - S
    L = min(d.length, (upper + lower) * 0.999)
    d = d.normalized()
    H = S + d * L
    a = (upper * upper - lower * lower + L * L) / (2 * L)
    h = sqrt(max(0, upper * upper - a * a))
    p = V(pole)
    p = (p - d * p.dot(d)).normalized()
    return S + d * a + p * h, H


def arms_to(army, right, left, pole=None, elbows=True, padded=True, extra=None):
    """Arms for a Stance: hands right and left in torso space (origin between the hips, -Y front).

    pole(side, hand) -> where the elbow points. elbows, padded: square elbows and shoulder boards.
    extra(g, right, left) draws what he holds, in the same space."""
    c, e, skin = COATS[army], ACCENT[army], SKINS[ARMIES.index(army)]
    cuff = dict(front=("cuff", army), back=("cuff", army), sides=("cuff", army))
    pole = pole or (lambda h, H: (h * 0.35, 0.5, -0.8) if H[2] < 2.4 else (h, 0.2, 0))

    def arms(g, hero, hips):
        hands = []
        for h, side, H in ((-1, "Right", right), (1, "Left", left)):
            S = V((h * 1.526, 0, 1.75))
            E, H = reach(S, H, pole=pole(h, H))
            if hero:
                part_between(g, side + "UpperArm", E, S + (S - E).normalized() * 0.193, 0.985, 0.994, c, 0.091)
                part_between(g, side + "LowerArm", H, E, 0.987, 0.992, c, 0.121, **cuff)
                if elbows:
                    g.box(E, (1.0, 1.0, 1.0), c, 0.105, 3)
            else:
                g.beam(E, S + (S - E).normalized() * 0.2, 0.98, 0.988, c)
                g.beam(H, E, 0.98, 0.989, c, **cuff)
            d = (H - E).normalized()
            g.beam(H + d * 0.02, H + d * 0.40, 0.96, 0.96, skin, 0.12 if hero else 0)
            g.box((S.x, 0, 1.98), (0.99, 1.04, 0.15), e, 0.045 if hero else 0)
            if padded:
                g.box((S.x, 0, 2.06), (0.95, 1.0, 0.05), GOLD, 0.017 if hero else 0)
            hands.append(H + d * 0.2)
        if extra:
            extra(g, *hands)

    return arms


def posed(
    army,
    r=(-1.62, -0.10, 0.14),
    l=(1.62, -0.10, 0.14),
    phase=0,
    mode="stand",
    hero=True,
    lean=0.0,
    nod=0.0,
    look=0.0,
    twist=0.0,
    extra=None,
    **arms,
):
    """A soldier with his hands where you want them. mode "write": he sits, seat height 1.27 studs. See arms_to and Stance."""
    return soldier(
        army, hero, phase, mode, stance=Stance(arms_to(army, r, l, extra=extra, **arms), None, lean, twist, nod, look)
    )


def flag(g, a, width, height, phase=0):
    """Hoist at local origin, cloth to +X and down. Both faces visible."""
    g.tube((0, 0, -height - 0.04), (0, 0, 0.222), 0.151, GOLD, 10)
    g.turned([(0.16, 0.049), (0.43, 0.285), (1.056, 0.012)], GOLD, 6, False)
    cols, rows = 12, 4

    def p(i, j):
        u, v = i / cols, j / rows
        return (
            u * width,
            0.15 * height * u * sin(8 * u - 1.6 * v + tau * phase),
            -height * v + 0.068 * height * u * sin(5 * u + 0.44 * v + tau * phase),
        )

    for j in range(rows):
        for i in range(cols):
            q = [(i, j + 1), (i + 1, j + 1), (i + 1, j), (i, j)]
            g.panel([p(x, y) for x, y in q], WHITE, ("flag", a), [(x / cols, 1 - y / rows) for x, y in q])


def banner(a, height=11, width=5, drop=3.45, phase=0):
    g = Mesh()
    g.tube((0, 0, 0), (0, 0, height), 0.126, WOOD, 10)
    with g.at(T((0, 0, height))):
        flag(g, a, width, drop, phase)
    return g
