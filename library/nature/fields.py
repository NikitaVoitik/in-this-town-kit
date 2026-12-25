"""A summer landscape with ripe fields, woods and a road.

land(s, place)     takes the old set away (the sky stays) and builds one of three places; s.z is the height of the ground afterwards:
    "ridge"        a green hill like a theatre: people in front at y = 0, an army on the slope behind them
    "wheat"        ripe fields left and right of a road that climbs a hill
    "plain"        for a look from above: a road in long bends over a river with a bridge
ROAD[place](distance, side) -> x, y, yaw along the road;  Way(points) makes another one"""

import math
import random
from math import cos, exp, hypot, pi, sin, tau

import bpy
from mathutils import Vector as V
from mathutils import noise

from engine.anim import object_in
from engine.mesh import many
from engine.nodes import Net
from library.nature.earth import earth_mat, sheet
from library.nature.trees import birch, bush, fir

ease = lambda u: (lambda q: q * q * (3 - 2 * q))(min(1.0, max(0.0, u)))
soft = lambda u, k=8.0: k * math.log1p(exp(min(60, u / k)))
MEADOW, LUSH, WHEAT, STUBBLE, RYE, CLAY, DIRT, SAND = (
    V((0.170, 0.300, 0.045)),
    V((0.090, 0.215, 0.032)),
    V((0.66, 0.40, 0.060)),
    V((0.55, 0.38, 0.11)),
    V((0.40, 0.38, 0.09)),
    V((0.46, 0.30, 0.155)),
    V((0.26, 0.17, 0.085)),
    V((0.52, 0.38, 0.21)),
)
NAP = (0.0, -240.0)


class Way:
    """A smooth line through points, walked by distance."""

    def __init__(w, pts, step=0.8):
        P = [V(p) for p in pts]
        P = [P[0] * 2 - P[1], *P, P[-1] * 2 - P[-2]]
        q = []
        for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
            n = max(2, int((c - b).length / step))
            for i in range(n):
                t = i / n
                q.append(
                    0.5 * ((2 * b) + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
                )
        q.append(P[-2])
        w.p = q
        w.d = [0.0]
        for a, b in zip(q, q[1:]):
            w.d.append(w.d[-1] + (b - a).length)
        w.length = w.d[-1]
        w.grid = {}
        for i, p in enumerate(q):
            w.grid.setdefault((int(p.x // 24), int(p.y // 24)), []).append(p)

    def __call__(w, d, off=0.0):
        import bisect

        i = min(len(w.p) - 2, max(0, bisect.bisect_right(w.d, d) - 1))
        a, b = w.p[i], w.p[i + 1]
        u = (d - w.d[i]) / (w.d[i + 1] - w.d[i])
        t = (w.p[min(len(w.p) - 1, i + 4)] - w.p[max(0, i - 3)]).normalized()
        p = a.lerp(b, u)
        return p.x - t.y * off, p.y + t.x * off, math.atan2(-t.x, t.y)  # yaw: looking back down the line, towards d = 0

    def near(w, x, y):
        """Distance from a point, 99 when far away."""
        i, j = int(x // 24), int(y // 24)
        best = 99.0
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                for p in w.grid.get((i + a, j + b), ()):
                    best = min(best, hypot(p.x - x, p.y - y))
        return best

    def at(w, y):
        """Distance along it at the first crossing of a height y."""
        return next(d for p, d in zip(w.p, w.d) if p.y >= y)


ROAD = {
    "wheat": Way(
        [
            (2, -90),
            (2, -40),
            (2, 0),
            (3, 25),
            (10, 48),
            (24, 68),
            (33, 90),
            (27, 114),
            (2, 134),
            (-36, 148),
            (-90, 160),
            (-160, 176),
        ]
    ),
    "plain": Way(
        [
            (0, -180),
            (3, -60),
            (0, 0),
            (-3, 34),
            (0, 60),
            (6, 84),
            (30, 112),
            (44, 142),
            (34, 174),
            (0, 200),
            (-40, 230),
            (-60, 268),
            (-44, 310),
            (6, 342),
            (62, 376),
            (92, 424),
            (72, 482),
            (4, 528),
            (-78, 574),
            (-120, 640),
            (-86, 716),
            (10, 790),
            (110, 860),
        ]
    ),
}
river = lambda x: 60 + 16 * sin(x * 0.021 + 0.1) + 7 * sin(x * 0.047 + 0.05)
RW = 13.0  # half width of the river


def Z_ridge(x, y):
    H = 50 * (0.62 + 0.38 * cos(pi * min(1, abs(x + 12) / 330)))
    h = 0.27 * soft(y - 13)
    h = H - soft(H - h, 5)
    h -= 0.30 * soft(y - 262, 14)
    g = 27 * (0.7 + 0.3 * cos(pi * min(1, abs(x) / 300)))
    q = 0.20 * soft(-y - 165, 9)
    q = g - soft(g - q, 4)
    ease((26 - hypot(x - NAP[0], y - NAP[1])) / 14)
    z = (
        h
        + q
        + (1.5 * sin(x * 0.031 + 1) * cos(y * 0.027) + 0.6 * sin(x * 0.083) * sin(y * 0.071))
        * ease((hypot(x, y) - 18) / 50)
    )
    return z


def Z_wheat(x, y):
    c = 0.86 + 0.14 * sin(x * 0.021 + 0.9)
    z = (
        33 * ease((y - 50) / 104) * c
        - 26 * ease((y - 182) / 130)
        + 24 * ease((y - 380) / 260)
        + 10 * ease((-y - 60) / 120)
    )
    return (
        z
        + (0.8 * sin(x * 0.043 + 1) * cos(y * 0.037)) * ease((abs(x) - 14) / 40)
        - 0.16 * exp(-(((abs(x - 2) - 1.3) / 0.35) ** 2)) * (y < 40)
    )


def Z_plain(x, y):
    q = abs(y - river(x))
    z = 2.2 * sin(x * 0.013 + 1) * cos(y * 0.012) + 1.1 * sin(x * 0.031) * sin(y * 0.026 + 0.6)
    z += 46 * ease((y - 520) / 420) * (0.7 + 0.3 * sin(x * 0.009 + 2)) + 26 * ease((abs(x) - 190) / 260) * ease(
        (y - 60) / 300
    )
    z = z * ease((q - 10) / 34)
    return z - 3.4 * ease((RW + 3 - q) / 6)


HEIGHT = dict(ridge=Z_ridge, wheat=Z_wheat, plain=Z_plain)


def quilt(x, y, a, su, sv, cols, wob=0.10):
    """Fields: colour and how close the edge of the field is, in studs."""
    u, v = (
        (x * cos(a) + y * sin(a)) / su + wob * noise.noise(V((y * 0.011, 1, 2))),
        (-x * sin(a) + y * cos(a)) / sv + wob * noise.noise(V((x * 0.011, 5, 2))),
    )
    k = (int(math.floor(u)) * 7 + int(math.floor(v)) * 13 + (int(math.floor(u)) ^ int(math.floor(v))) * 5) % len(cols)
    c = cols[k].copy()
    if cols[k] in (STUBBLE, RYE, WHEAT, DIRT):
        c = c * (1 + 0.10 * sin((u % 1) * su * 1.25))
    return c, min(min(u % 1, 1 - u % 1) * su, min(v % 1, 1 - v % 1) * sv)


def paint_ridge(x, y):
    n, f = noise.noise(V((x * 0.02, y * 0.02, 3))), noise.noise(V((x * 0.11, y * 0.11, 7)))
    c = LUSH.lerp(MEADOW, min(1, max(0, 0.55 + 1.3 * n + 0.5 * f)))
    if -170 < y < -24 or abs(x) > 250 or y > 275:
        q, e = quilt(x, y, 0.3, 70, 44, (WHEAT, MEADOW, STUBBLE, LUSH, WHEAT, MEADOW, RYE))
        q = q.lerp(LUSH, 0.75 * ease((2.4 - e) / 1.6))
        c = c.lerp(q, max(ease((-y - 26) / 16) * ease((y + 172) / 14), ease((abs(x) - 252) / 14), ease((y - 277) / 10)))
    c = c.lerp(DIRT.lerp(MEADOW, 0.35), 0.75 * ease((f + 0.42 * n - 0.16) / 0.20) * ease((y - 6) / 14))
    return c.lerp(CLAY, 0.9 * ease((4.4 - abs(x - 1.5 * sin(y * 0.03)) + 1.6 * f) / 1.6) * ease((y - 9) / 8)) * (
        1 + 0.14 * n + 0.14 * f
    )


def paint_wheat(x, y):
    n, f = noise.noise(V((x * 0.02, y * 0.02, 3))), noise.noise(V((x * 0.13, y * 0.13, 7)))
    q, e = quilt(x, y, 0.22, 62, 34, (MEADOW, WHEAT, LUSH, WHEAT, STUBBLE, MEADOW, WHEAT, LUSH))
    q = q.lerp(LUSH, 0.75 * ease((2.2 - e) / 1.4))
    c = MEADOW.lerp(LUSH, 0.4 + n)
    c = c.lerp(q, ease((y - 60) / 8))
    d = ROAD["wheat"].near(x, y)
    w = 4.4 if y < 60 else 9.0
    c = c.lerp(DIRT, 0.5 * ease((w + 4.5 - d - 2 * f) / 3))
    return c.lerp(CLAY * (1 + 0.25 * f), ease((w - d + 1.2 * f) / 1.6)) * (1 + 0.15 * n + 0.12 * f)


def paint_plain(x, y):
    n, f = noise.noise(V((x * 0.02, y * 0.02, 3))), noise.noise(V((x * 0.13, y * 0.13, 7)))
    c, e = quilt(x, y, 0.30, 84, 52, (WHEAT, MEADOW, STUBBLE, WHEAT, LUSH, RYE, WHEAT, MEADOW, DIRT, WHEAT, LUSH))
    c = c.lerp(LUSH, 0.8 * ease((3.2 - e) / 2.2))
    q = abs(y - river(x))
    c = c.lerp(LUSH.lerp(MEADOW, 0.5 + n), ease((46 - q + 12 * n) / 12))
    c = c.lerp(SAND, ease((RW + 6.5 - q + 2.5 * f) / 3))
    d = ROAD["plain"].near(x, y)
    c = c.lerp(LUSH, 0.7 * ease(((19 if y > 38 else 11) - d + 3 * f) / 5))
    return c.lerp(CLAY * 1.1, 0.92 * ease(((11.5 if y > 38 else 6.5) - d + 2.0 * f) / 3)) * (1 + 0.16 * n + 0.12 * f)


PAINT = dict(ridge=paint_ridge, wheat=paint_wheat, plain=paint_plain)


def axis(lo, hi, bands, far=18.0):
    out = [lo]
    while out[-1] < hi:
        x = out[-1]
        out.append(x + next((st for a, b, st in bands if a <= x < b), far))
    return out


GRID = dict(
    ridge=(((-900, 900), ((-70, 70, 2.6), (-280, 280, 5.5))), ((-560, 900), ((-30, 40, 2.6), (-300, 270, 5.0)))),
    wheat=(
        ((-700, 700), ((-14, 18, 0.9), (-70, 80, 2.6), (-240, 240, 5.0))),
        ((-300, 1000), ((-40, 60, 2.4), (60, 200, 3.0), (200, 420, 7.0))),
    ),
    plain=(
        ((-900, 900), ((-90, 90, 2.4), (-240, 240, 3.8))),
        ((-260, 1500), ((-60, 130, 2.2), (130, 420, 3.4), (420, 900, 6.0))),
    ),
)


def clean(s):
    for o in list(s.s.objects):
        if o.type not in ("LIGHT", "CAMERA") and not o.name.startswith("Sky |"):
            bpy.data.objects.remove(o)


def land(s, place, trees=1.0):
    s.sun("noon", face="all")
    clean(s)
    z, c = HEIGHT[place], PAINT[place]
    s.z = z
    s.place = place
    (a, b), (e, f) = GRID[place]
    xs, ys = axis(*a, b), axis(*e, f)
    nx = len(xs)
    vs, tone = [], []
    for y in ys:
        for x in xs:
            vs.append((x, y, z(x, y) + (0.14 * noise.noise(V((x * 0.45, y * 0.45, 2))) if abs(x) < 90 else 0)))
            tone.append(c(x, y))
    sheet(
        "Summer ground",
        vs,
        [(k, k + 1, k + nx + 1, k + nx) for k in range(len(vs) - nx) if (k + 1) % nx],
        tone,
        earth_mat("Summer earth", 0.4),
    )
    s.cam.data.clip_end = max(s.cam.data.clip_end, 3000)
    if place == "plain":
        water()
    if trees:
        woods(s, place, trees)


def water():
    xs = list(range(-900, 900, 5))
    vs = [(x, river(x) + j * (RW + 4), -1.75) for x in xs for j in (-1, 0, 1)]
    fs = [
        q for i in range(1, len(xs)) for k in (3 * i,) for q in ((k - 3, k, k + 1, k - 2), (k - 2, k + 1, k + 2, k - 1))
    ]
    me = bpy.data.meshes.new("River")
    me.from_pydata(vs, [], fs)
    m = bpy.data.materials.new("River water")
    m.use_nodes = True
    N = Net(m.node_tree)
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.06, 0.24, 0.42, 1)
    b.inputs["Roughness"].default_value = 0.12
    b.inputs["Specular IOR Level"].default_value = 0.8
    p = N.n("NewGeometry").outputs["Position"]
    q = N.n("Bump")
    q.inputs["Strength"].default_value = 0.25
    q.inputs["Distance"].default_value = 0.4
    N.put(q.inputs["Height"], N.noise(N.v("MULTIPLY", p, (0.30, 1.0, 1)), 0.6, 3))
    m.node_tree.links.new(q.outputs[0], b.inputs["Normal"])
    b.inputs["Emission Color"].default_value = (0.20, 0.48, 0.80, 1)
    b.inputs["Emission Strength"].default_value = 0.26
    me.materials.append(m)
    return object_in("River", me)


def woods(s, place, k=1.0, seed=5):
    r = random.Random(seed)
    z = s.z
    Bi, F, Q = [birch(i) for i in range(4)], [fir(i) for i in range(4)], [bush(i) for i in range(4)]
    b, f, h = [], [], []

    def wood(cx, cy, rx, ry, n, mix, ok=lambda x, y: True, big=(0.85, 1.4)):
        for _ in range(int(n * k)):
            a, l = r.uniform(0, tau), r.random() ** 0.5
            x, y = cx + cos(a) * l * rx, cy + sin(a) * l * ry
            if ok(x, y):
                (b if r.random() < mix else f).append((x, y, z(x, y) - 0.1, r.uniform(0, 6), r.uniform(*big)))

    if place == "ridge":
        for x, y, rx, ry, n, m in (
            (-190, 120, 44, 70, 60, 0.4),
            (200, 130, 46, 80, 70, 0.35),
            (-300, 60, 60, 60, 50, 0.4),
            (320, 40, 60, 70, 50, 0.3),
            (-120, -110, 40, 20, 26, 0.7),
            (130, -100, 46, 18, 28, 0.6),
            (-170, -330, 60, 60, 50, 0.4),
            (180, -330, 70, 60, 50, 0.4),
        ):
            wood(x, y, rx, ry, n, m)
    elif place == "wheat":
        W = ROAD["wheat"]
        ok = lambda x, y: W.near(x, y) > 17
        for x, y, rx, ry, n, m in (
            (84, 124, 30, 24, 30, 0.7),
            (-74, 96, 26, 16, 22, 0.8),
            (150, 150, 50, 50, 50, 0.4),
            (-160, 120, 50, 50, 50, 0.4),
            (66, 172, 26, 14, 16, 0.3),
            (-110, 40, 24, 30, 24, 0.6),
            (112, 40, 24, 34, 26, 0.6),
        ):
            wood(x, y, rx, ry, n, m, ok)
        for x in range(-600, 640, 60):
            wood(x, 470 + r.uniform(-30, 30), 50, 40, 20, 0.3)
    else:
        W = ROAD["plain"]
        ok = lambda x, y: W.near(x, y) > 46 and abs(y - river(x)) > RW + 7
        for x, y, rx, ry, n, m in (
            (-96, 20, 26, 22, 26, 0.7),
            (92, 4, 26, 20, 26, 0.6),
            (-124, 150, 34, 26, 36, 0.4),
            (128, 210, 40, 26, 40, 0.4),
            (60, 280, 24, 20, 20, 0.8),
            (-150, 380, 50, 40, 44, 0.3),
            (190, 420, 50, 60, 60, 0.4),
            (-30, 440, 30, 18, 18, 0.7),
            (-210, 560, 60, 70, 60, 0.3),
            (190, 640, 80, 60, 70, 0.3),
            (10, 660, 40, 24, 24, 0.5),
        ):
            wood(x, y, rx, ry, n, m, ok)
        for x in range(-840, 860, 70):
            wood(x, 1000 + r.uniform(-40, 60), 60, 50, 22, 0.25, big=(1.2, 2.0))
            wood(x * 1.05, 860 + r.uniform(-30, 30), 50, 26, 10, 0.4, ok)
        for _ in range(int(520 * k)):
            x = r.uniform(-260, 260)
            y = river(x) + r.choice((-1, 1)) * r.uniform(RW + 5, RW + 14)
            if W.near(x, y) > 17:
                h.append((x, y, z(x, y) - 0.1, r.uniform(0, 6), r.uniform(0.7, 1.5)))
        for _ in range(int(2600 * k)):
            x, y = r.uniform(-300, 300), r.uniform(-60, 640)
            e = quilt(x, y, 0.30, 84, 52, (WHEAT,))[1]
            if e < 1.5 and ok(x, y):
                h.append((x, y, z(x, y) - 0.1, r.uniform(0, 6), r.uniform(0.7, 1.5)))
    many("Birches", Bi, b)
    many("Firs", F, f)
    many("Hedges", Q, h, False)
