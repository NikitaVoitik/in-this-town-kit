"""The war elephant, a field gun and the desk of the History exam, as meshes. In a shot use `s.elephant` and `guns.battery`."""

from math import cos, pi, sin, tau

from mathutils import Vector as V

from engine.anim import R, T, object_in
from engine.mesh import Mesh
from library.armies.palette import INK
from library.armies.soldiers import WHITE, WOOD

HIDE = "#8795ac"
SHADE = "#697894"
PLUM = "#822650"
TEAL = "#137579"
BRASS = "#eead48"
HONEY = "#ffd883"
TIMBER = "#622c24"
# Sitting surface, ahead of the backrest. Match the seated character's underside to the socket.
SEATS = {"Leo": (0, -2.61, 10.555), "Hannibal": (0, 1.56, 10.99)}


def diamond(g, p, w, c, bev=0.025):
    with g.at(T(p) @ R("Y", pi / 4)):
        g.box((0, 0, 0), (w, 0.122, w), c, bev)


def elephant(hero=True):
    """Trunk, ears, tusks, double saddle. The crowd version keeps the same saddle sockets."""
    g = Mesh()
    n = 20 if hero else 7

    def box(p, d, c, r=0.1):
        g.box(p, d, c, r if hero else 0, 3)

    def joint(a, b, r, s, c):
        g.tube(a, b, r, c, 12 if hero else 6, s, True)

    box((0, 0.24, 6.225), (7.52, 10.99, 6.386), HIDE, 1.12)
    box((0, 1, 4.84), (6.32, 9.25, 4.14), SHADE, 1.35)
    for h in (-1, 1):
        for j in (-1, 1):
            with g.at(T((h * 2.174, j * 3.59 + 0.14, 0))):
                box((0, 0, 2.52), (2.64, 2.94, 4.83), HIDE, 0.4)
                box((0, -0.153, 0.851), (2.85, 3.346, 1.689), HIDE, 0.367)
                box((0, 0, 1.719), (2.69, 3.08, 0.479), PLUM, 0.11)
                if hero:
                    for z in (1.51, 1.942):
                        box((0, 0, z), (2.715, 3.084, 0.097), BRASS, 0.036)
                    for i in (-1, 0, 1):
                        box((i * 0.783, -1.778, 0.352), (0.689, 0.245, 0.618), "#d0c3b9", 0.118)
                    with g.at(R("Z", h * pi / 2)):
                        diamond(g, (0, -1.344, 1.749), 0.416, BRASS)
    # Fringed blanket, side panels and fastening bands.
    box((0, 0.1, 9.207), (7.8, 8.91, 0.54), PLUM, 0.226)
    for h in (-1, 1):
        with g.at(T((h * 3.772, 0.1, 7.669)) @ R("Z", h * pi / 2)):
            box((0, 0, 0), (8.738, 0.269, 3.478), PLUM, 0.122)
            for x in (-3.81, 3.81):
                box((x, -0.15, -0.025), (0.54, 0.137, 3.49), TEAL, 0.04)
                if hero:
                    for dx in (-0.26, 0.26):
                        box((x + dx, -0.231, 0), (0.07, 0.08, 3.44), BRASS, 0.018)
            box((0, -0.168, -1.463), (8.71, 0.155, 0.249), BRASS, 0.065)
            if hero:
                for i in range(-4, 5):
                    x = i * 0.81
                    diamond(g, (x, -0.18, 0.032), 0.561, BRASS)
                    diamond(g, (x, -0.257, 0.032), 0.416, TEAL)
                for i in range(-6, 7):
                    x = i * 0.65
                    g.ball((x, -0.084, -1.827), (0.125, 0.124, 0.166), HONEY, 8)
                    joint((x, -0.08, -1.881), (x, -0.084, -2.317), 0.073, 0.164, BRASS)
                for z in (-0.728, 0.785, 1.387):
                    box((0, -0.157, z), (7.11, 0.059, 0.079), BRASS, 0.015)
    # Both riders face forward with a low pommel and their own padded cantle.
    box((0, 0.092, 9.635), (5.63, 8.881, 0.487), TIMBER, 0.134)
    for _label, (x, y, z) in SEATS.items():
        base = 9.76
        box((0, y, z - 0.41 - (z - 0.41 - base) * 0.5), (4.966, 3.397, z - 0.41 - base), WOOD, 0.129)
        box((0, y, z - 0.225), (4.907, 3.286, 0.45), TEAL, 0.199)
        box((0, y + 1.489, z + 0.574), (4.925, 0.386, 1.84), TIMBER, 0.118)
        box((0, y + 1.446, z + 1.51), (5.09, 0.478, 0.189), BRASS, 0.083)
        if hero:
            box((0, y + 1.28, z + 0.69), (4.388, 0.204, 1.338), PLUM, 0.091)
            for j in (-1, 0, 1):
                diamond(g, (j * 0.92, y + 1.148, z + 0.747), 0.37, BRASS)
        for h in (-1, 1):
            box((h * 2.519, y, z + 0.223), (0.289, 3.648, 1.124), TIMBER, 0.117)
            box((h * 2.519, y, z + 0.837), (0.331, 3.762, 0.171), BRASS, 0.066)
            if hero:
                for j in (-1, 1):
                    box((h * 2.525, y + j * 1.521, z + 0.419), (0.398, 0.399, 1.454), WOOD, 0.084)
                    g.ball((h * 2.525, y + j * 1.521, z + 1.191), (0.247, 0.247, 0.25), HONEY, 10)
    # Tail with a dark tuft.
    g.beam((0, 5.483, 7.43), (0.445, 6.284, 3.679), 0.258, 0.255, SHADE, 0.078 if hero else 0)
    joint((0.435, 6.253, 3.87), (0.535, 6.636, 2.694), 0.315, 0.096, "#3b3948")
    # Head, ears, brow cap, eyes.
    box((0, -5.187, 7.146), (6.21, 5.729, 5.589), HIDE, 0.881)
    for h in (-1, 1):
        with g.at(T((h * 3.589, -5.858, 6.88)) @ R("Z", h * 0.383) @ R("Y", -h * 0.168)):
            box((0, 0, 0), (3.349, 1.194, 5.31), SHADE, 0.539)
            box((0, -0.407, 0.097), (2.956, 0.791, 4.756), "#b88d94", 0.379)
            if hero:
                box((0, -0.778, 0.196), (2.202, 0.144, 3.614), "#c69799", 0.068)
                g.tube((0, -0.849, -1.64), (0, -0.959, -1.64), 0.198, BRASS, 16)
                with g.at(T((0, -0.911, -2.112)) @ R("X", pi / 2)):
                    g.turned(
                        [(-0.063, 0.479), (0.073, 0.479), (0.073, 0.358), (-0.063, 0.358), (-0.063, 0.479)],
                        BRASS,
                        22,
                        True,
                        False,
                    )
        with g.at(T((h * 1.824, -7.984, 7.244)) @ R("Z", h * 0.059)):
            box((0, 0, 0), (0.974, 0.217, 0.872), INK, 0.1)
            box((-0.08 * h, -0.098, 0.009), (0.605, 0.081, 0.701), "#422638", 0.032)
            if hero:
                box((-0.083 * h, -0.155, 0.145), (0.253, 0.05, 0.255), WHITE, 0.018)
                box((0.219 * h, -0.146, -0.235), (0.142, 0.046, 0.138), HONEY, 0.02)
            with g.at(R("Y", -h * 0.307)):
                box((0, -0.023, 0.485), (1.282, 0.29, 0.232), "#433640", 0.076)
        # Curving tusks, widening at the cuffs.
        path = [
            (1.524, -7.537, 5.912, 0.613),
            (1.844, -8.512, 5.052, 0.511),
            (2.213, -9.758, 4.611, 0.369),
            (2.47, -10.835, 4.701, 0.211),
            (2.484, -11.89, 5.377, 0.015),
        ]
        rings = []
        for k, (x, y, z, r) in enumerate(path):
            diff = V(path[min(k + 1, len(path) - 1)][:3]) - V(path[max(0, k - 1)][:3])
            diff.x *= h
            rot = V((0, 0, 1)).rotation_difference(diff.normalized())
            rings.append(
                [V((h * x, y, z)) + rot @ V((r * cos(tau * i / n), r * sin(tau * i / n), 0)) for i in range(n)]
            )
        g.loft(rings, "#ffecbd", True)
        joint((h * 1.524, -7.644, 5.773), (h * 1.798, -8.491, 5.097), 0.693, 0.585, BRASS)
        if hero:
            joint((h * 1.638, -7.951, 5.535), (h * 1.703, -8.166, 5.356), 0.683, 0.658, PLUM)
    box((0, -5.803, 9.858), (4.989, 3.981, 0.431), TEAL, 0.192)
    box((0, -7.966, 8.915), (5.683, 0.339, 0.726), PLUM, 0.161)
    for z in (8.573, 9.201):
        box((0, -7.991, z), (5.735, 0.363, 0.149), BRASS, 0.068)
    diamond(g, (0, -8.205, 8.52), 1.724, BRASS)
    diamond(g, (0, -8.288, 8.52), 1.352, TEAL)
    if hero:
        diamond(g, (0, -8.377, 8.52), 0.687, HONEY)
        for h in (-1, 1):
            for j in range(3):
                diamond(g, (h * (1.404 + 0.54 * j), -8.153, 8.901), 0.228, HONEY)
    path = [
        (0, -7.312, 6.651, 2.032),
        (0, -8.298, 5.413, 1.888),
        (0.08, -8.632, 3.886, 1.677),
        (0.237, -8.762, 2.514, 1.507),
        (0.371, -9.323, 1.558, 1.326),
        (0.54, -10.248, 1.453, 1.163),
        (0.604, -11.033, 2.267, 1.079),
    ]
    for k, (one, two) in enumerate(zip(path, path[1:])):
        p, q = V(one[:3]), V(two[:3])
        axis = (q - p).normalized()
        w = one[3]
        g.beam(p - axis * 0.319, q + axis * 0.312, w, w, HIDE, 0.253 if hero else 0)
        if hero and k in (1, 2, 4):
            mid = p.lerp(q, 0.52)
            g.beam(mid - axis * 0.065, mid + axis * 0.065, w + 0.019, w + 0.019, SHADE, 0.059)
    if hero:
        p = V(path[-1][:3])
        axis = (p - V(path[-2][:3])).normalized()
        for h in (-1, 1):
            q = p + axis * 0.319 + V((h * 0.251, 0, 0))
            g.tube(q, q + axis * 0.034, 0.149, INK, 12)
    return g


def mount_elephant(name="Elephant", hero=True):
    o = elephant(hero).finish(name)
    for who, p in SEATS.items():
        marker = object_in(name + " • seat • " + who, None)
        marker.parent = o
        marker.location = p
        marker.empty_display_size = 0.38
    return o


GUNS = {  # wood, paint, metal fittings
    "plain": ("#604036", "#566850", BRASS),
    "Physics": ("#422669", "#7641c5", "#66fffb"),
    "French": ("#5d3c30", "#3e66b4", "#f0b04a"),
    "Chemistry": ("#4a3a2c", "#12925c", "#b6ee58"),
}


def cannon(army="plain", hero=True, elevation=11, sides=None):
    """A field gun that fires along -Y. elevation: degrees the barrel looks up. sides: how round the wheels are."""
    g = Mesh()
    physics = army == "Physics"
    wood, paint, accent = GUNS[army]
    iron = "#2b3146"
    rim = "#464656"
    n = sides or (40 if hero else 12)

    def box(p, d, c, r=0.052, **kw):
        g.box(p, d, c, r if hero else 0, **kw)

    # Trail, handspike socket, axle and twin cheeks.
    g.tube((-2.381, 0, 2.023), (2.381, 0, 2.023), 0.284, iron, n)
    for h in (-1, 1):
        g.beam((h * 0.808, -0.962, 2.427), (h * 0.576, 5.834, 0.286), 0.511, 0.649, paint, 0.067 if hero else 0)
        box((h * 0.882, 0.188, 2.319), (0.414, 2.492, 1.018), paint, 0.099)
        if hero:
            for y in (-0.728, 0.009, 0.728):
                g.tube((h * 1.074, y, 2.464), (h * 1.156, y, 2.464), 0.1, accent, 8)
            box((h * 0.895, 0, 2.843), (0.469, 1.987, 0.111), iron)
    for y in [2.83, 4.56, 5.58]:
        box((0, y, 2.151 - y * 0.311), (1.49, 0.385, 0.396), wood)
    box((0, 5.679, 0.255), (1.797, 0.491, 0.51), iron)
    # Two real spoked wheels with tyre, felloe, nave, fasteners and lynch pins.
    for h in (-1, 1):
        with g.at(T((h * 2.027, 0, 2.025)) @ R("Y", h * pi / 2)):

            def ring(a, b, w, c):
                g.turned([(-w, a), (-w, b), (w, b), (w, a), (-w, a)], c, n, False, False)

            ring(1.716, 1.969, 0.185, wood)
            ring(1.946, 2.025, 0.206, iron)
            for j in range(12 if hero else 8):
                with g.at(R("Z", tau * j / (12 if hero else 8))):
                    box((1.016, 0, 0), (1.515, 0.155, 0.215), paint, 0.041)
                    if hero:
                        box((1.659, 0, 0), (0.184, 0.207, 0.274), accent, 0.029)
                        g.tube((1.844, 0, 0.172), (1.844, 0, 0.221), 0.067, accent, 8)
            g.turned([(-0.393, 0.326), (-0.205, 0.467), (0.25, 0.467), (0.434, 0.356)], wood, n)
            g.turned([(0.167, 0.501), (0.294, 0.501)], accent, n)
            g.turned([(0.411, 0.357), (0.589, 0.286)], iron, n)
            g.tube((0, 0, 0.574), (0, 0, 0.65), 0.176, accent, 8)
            if physics:
                ring(1.588, 1.726, 0.128, accent)
                with g.at(T((0, 0, 0.689)) @ R("X", -pi / 2)):
                    box((0, 0, 0), (0.71, 0.117, 0.71), paint, 0.044, front=("badge", "Physics"))
    g.tube((-1.336, 0, 2.856), (1.336, 0, 2.856), 0.317, iron, n)
    # Z along the bore, front at +Z. Return into a deep, dark muzzle.
    with g.at(T((0, 0, 2.851)) @ R("X", (90 - elevation) * pi / 180)):
        g.turned(
            [
                (-2.039, 0.245),
                (-1.772, 0.723),
                (-1.47, 0.84),
                (-0.28, 0.815),
                (0.052, 0.798),
                (3.669, 0.621),
                (3.868, 0.727),
                (4.146, 0.741),
                (4.277, 0.678),
                (4.277, 0.461),
            ],
            iron if not physics else "#423163",
            n,
            True,
            False,
        )
        g.turned([(4.28, 0.463), (2.101, 0.449), (2.101, 0.01)], "#0d1020", n, False, False)
        g.turned([(-2.545, 0.177), (-2.386, 0.344), (-2.137, 0.279), (-1.94, 0.188)], rim, n)
        for z, r, w in [
            (-1.549, 0.921, 0.136),
            (-1.298, 0.873, 0.062),
            (-0.158, 0.862, 0.132),
            (0.211, 0.854, 0.109),
            (3.56, 0.694, 0.095),
            (4.128, 0.78, 0.107),
        ]:
            g.turned(
                [(z - w, r - 0.051), (z - w * 0.586, r), (z + w * 0.586, r), (z + w, r - 0.051)],
                accent,
                n,
                True,
                False,
            )
        if physics:
            for j in range(5):
                z = 0.628 + j * 0.575
                r = 1.096 - j * 0.049
                g.turned([(z, r * 0.83), (z + 0.083, r), (z + 0.294, r), (z + 0.352, r * 0.84)], paint, n)
                g.turned([(z + 0.094, r + 0.024), (z + 0.192, r + 0.024)], accent, n)
        elif hero:
            for h in (-1, 1):
                g.beam((h * 0.33, 0.707, -0.844), (h * 0.33, 1.041, -0.844), 0.118, 0.126, BRASS, 0.042)
                g.beam((h * 0.33, 0.995, -0.844), (h * 0.33, 0.995, -0.359), 0.118, 0.139, BRASS, 0.04)
                g.beam((h * 0.33, 0.722, -0.359), (h * 0.33, 1.038, -0.359), 0.122, 0.126, BRASS, 0.034)
            g.tube((0, 0.833, -1.113), (0, 0.957, -1.113), 0.124, BRASS, n)
    return g


def desk(g=None):
    g = g if g is not None else Mesh()
    for h in (-1, 1):
        for y in (-2.324, -0.765):
            g.box((h * 1.948, y, 1.026), (0.245, 0.264, 2.035), WOOD, 0.037)
        for y in (-0.396, 0.526):
            g.box((h * 1.191, y, 0.356), (0.238, 0.238, 0.71), WOOD, 0.027)
    g.box((0, 0.089, 0.696), (3.116, 1.337, 0.221), WOOD, 0.054)
    g.box((0, -1.587, 1.997), (4.404, 2.029, 0.17), "#bb7540", 0.049)
    g.box((-0.773, -1.598, 2.092), (2.528, 1.752, 0.019), WHITE)
    for i in range(7):
        g.box((-0.759, -0.939 - 0.197 * i, 2.108), (1.728 if i else 1.091, 0.028, 0.008), "#697993")
    return g
