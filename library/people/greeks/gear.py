"""Pieces of armour and clothing in their own space, built once and stamped: helmet, crest, cuirass, greave, bracer, shield, spear, sword, torch, cap, fist."""

import random
from functools import lru_cache
from math import cos, pi, sin, sqrt, tau

from mathutils import Vector as V

from engine.anim import R, T
from library.armies.cavalry import mix, outline
from library.people.greeks.form import BRONZE, BRONZE_D, BRONZE_L, TILES, Fig, Oval, aim, cut, lerp, smooth, spline

RED, RED_D, RED_L = "#c4170f", "#74100f", "#ea3a1c"
SILVER_ = "#eef4fb"
LEATHER_, LEATHER_D = "#8a4a2a", "#4d2717"


def new(hero):
    return Fig(hero)


# ---------------------------------------------------------------- the Corinthian helmet. Origin: middle of the head (1.2 cube), face to -Y
_OV = Oval(0.765, 0.80, 3.3)
_ZC, _LD = 0.30, 1.02


def _helm_raw(u, v):
    """u: studs from the middle of the face, v: height, above _ZC distance over the dome."""
    x, y = _OV.at(u)
    s = 1.0
    z = v
    if v > _ZC:
        f = min(1.0, (v - _ZC) / _LD) * pi / 2
        s = max(0.0, cos(f)) ** 0.60
        z = _ZC + 0.66 * sin(f) ** 0.93
    front = smooth(-y / 0.8 * 1.3 - 0.1)
    back = smooth(y / 0.8 * 1.5 - 0.3)
    if v < 0.05:
        t = (0.05 - v) / 0.95
        x *= 1 - 0.13 * front * t
        y -= 0.13 * front * t**1.3  # cheek pieces lean forward and close in
        n = smooth((0.05 - v) / 0.40)
        y -= 0.055 * back * n * (1 - smooth((-0.36 - v) / 0.25))
        y += 0.20 * back * max(0, (-0.36 - v) / 0.26) ** 1.4
        x *= 1 + 0.05 * back * max(0, (-0.36 - v) / 0.26)
    return V((x * s, y * s, z))


def _helm_bump(u, v):
    a = abs(u)
    b = 0.055 * math_gauss(a, 0, 0.085) * smooth((v + 0.35) / 0.2) * smooth((0.46 - v) / 0.25)  # nose ridge
    if a < 1.0 and -0.1 < v < 0.8:
        arch = 0.40 - 0.42 * (a - 0.30) ** 2 * (1 if a > 0.30 else 0.9)
        b += 0.058 * math_gauss(v, arch, 0.075) * smooth((0.95 - a) / 0.3)
    b += 0.030 * smooth((0.47 - 0.10 * smooth((a - 0.6) / 0.8) - v) / 0.035) - 0.012  # the cap sits in a lower band
    b += 0.030 * math_gauss(a, 0.62, 0.20) * smooth((-0.05 - v) / 0.2)
    return b


def math_gauss(x, m, w):
    return 2.718281828 ** (-(((x - m) / w) ** 2))


def helm(u, v, off=0.0):
    e = 0.012
    p = _helm_raw(u, v)
    a = _helm_raw(u + e, v) - _helm_raw(u - e, v)
    b = _helm_raw(u, v + e) - _helm_raw(u, v - e)
    n = a.cross(b)
    n = n.normalized() if n.length > 1e-7 and v < _ZC + _LD * 0.97 else V((0, 0, 1))
    return p + n * (_helm_bump(u, v) + off), n


HALF = [
    (0, -0.30),
    (0.060, -0.245),
    (0.070, -0.10),
    (0.072, 0.04),
    (0.105, 0.125),
    (0.25, 0.225),
    (0.43, 0.225),
    (0.575, 0.135),
    (0.47, 0.02),
    (0.32, -0.055),
    (0.19, -0.080),
    (0.125, -0.17),
    (0.098, -0.40),
    (0.085, -0.62),
    (0.125, -0.80),
    (0.22, -0.885),
    (0.40, -0.82),
    (0.62, -0.68),
    (0.86, -0.585),
    (1.20, -0.56),
    (1.70, -0.60),
    (2.10, -0.625),
]


@lru_cache(None)
def helmet(hero=True, crest="long", rich=False, solid=True):
    """Bronze Corinthian helmet. crest: long (front to back), cross (ear to ear), None."""
    g = new(hero)
    U = _OV.length
    pts = [tuple(p)[:2] for p in spline([(a, b, 0) for a, b in HALF + [(U, -0.635)]], 5 if hero else 1)]
    top = _ZC + _LD
    side = 14 if hero else 5
    cols = 26 if hero else 8
    edge = (
        pts
        + [(U, lerp(-0.635, top, k / side)) for k in range(1, side)]
        + [(U * (1 - k / cols), top) for k in range(cols + 1)]
        + [(0, lerp(top, -0.30, k / side)) for k in range(1, side)]
    )

    def tone(u, v):
        a = abs(u)
        d = 0.5 + 0.5 * smooth((v + 0.9) / 1.2)
        k = 1 - 0.55 * math_gauss(v, 0.47 - 0.10 * smooth((a - 0.6) / 0.8), 0.045)
        c = mix(BRONZE_D, BRONZE, min(1, d * k))
        return mix(
            c, BRONZE_L, 0.50 * math_gauss(v, 0.40, 0.09) * (a < 0.85) + 0.35 * math_gauss(a, 0, 0.06) * (v < 0.4)
        )

    rim = [(pts, 0.036 if hero else 0.042, BRONZE_L)]
    if hero:
        rim.append(
            (
                [
                    (0.05 + 0.72 * t, 0.455 - 0.30 * (t - 0.36) ** 2 * (2.2 if t > 0.36 else 1.0))
                    for t in [i / 18 for i in range(19)]
                ],
                0.018,
                BRONZE_L,
            )
        )
        if rich:  # a volute and a running palmette on each cheek
            rim.append(
                (
                    [
                        (
                            0.55 + (0.17 - 0.0125 * k * 0.8) * cos(k * 0.52),
                            -0.36 + (0.17 - 0.0125 * k * 0.8) * sin(k * 0.52),
                        )
                        for k in range(16)
                    ],
                    0.017,
                    "#ffd68a",
                )
            )
            rim.append(([(0.80 + 0.055 * i, -0.02 - 0.05 * sin(i * 1.15)) for i in range(20)], 0.016, "#ffd68a"))
    with g.metal():
        cut(g, edge, helm, 0.082 if hero else 0.21, tone, 0.05 if hero else 0, rim=rim)
    if hero:
        with g.metal():
            for i in range(17):
                u = 0.70 + i * (U - 0.70) / 16
                q = [helm(h * u, -0.50 if u < 1.1 else -0.515) for h in (1, -1)]
                for p, n in q:
                    g.stamp(rivet(), aim(p, n))
    if crest:
        with g.at(R("Z", pi / 2) if crest == "cross" else T((0, 0, 0))):
            _crest(g, crest, rich)
    return g


@lru_cache(None)
def rivet(r=0.030, c="#ffdf9c"):
    g = new(True)
    with g.metal():
        g.turned([(0, r), (r * 0.45, r * 0.86), (r * 0.75, r * 0.45), (r * 0.82, 0.002)], c, 8)
    return g


def _crest(g, kind, rich):
    """Horsehair in a painted holder along the dome in the YZ plane."""
    r = random.Random(4)
    a, h, z0 = (0.80, 0.80, 0.18) if kind == "long" else (0.765, 0.80, 0.18)
    lo, hi = (-1.30, 1.72) if kind == "long" else (-1.55, 1.55)
    n_ = 2.7

    def at(t):
        q = lo + (hi - lo) * t

        def p(q):
            x, z = sin(q), cos(q)
            k = (abs(x / (a + 0.03)) ** n_ + abs(z / h) ** n_) ** (-1 / n_)
            return V((0, x * k, z0 + z * k))

        c = p(q)
        d = (p(q + 0.02) - p(q - 0.02)).normalized()
        return c, d, V((0, -d.z, d.y)) if V((0, -d.z, d.y)).dot(c - V((0, 0, z0))) > 0 else V((0, d.z, -d.y))

    N = 34 if g.hero else 9
    hold = [at(i / N) for i in range(N + 1)]
    w = 0.105 if kind == "long" else 0.12
    if g.hero:
        for i in range(N):
            c = ("#8e1a20", "#f3e6c8", "#2a1a1c", "#f3e6c8")[i % 4]
            p, q = hold[i], hold[i + 1]
            g.loft(
                [
                    [k[0] + V((x, 0, 0)) + k[2] * y for x, y in ((-w, -0.03), (w, -0.03), (w, 0.13), (-w, 0.13))]
                    for k in (p, q)
                ],
                c,
            )
        with g.metal():
            [
                g.cord([k[0] + V((x, 0, 0)) + k[2] * y for k in hold], 0.024, "#e8a94f", 6)
                for x in (-w, w)
                for y in (0.0, 0.135)
            ]
    else:
        g.loft(
            [
                [k[0] + V((x, 0, 0)) + k[2] * y for x, y in ((-w, -0.03), (w, -0.03), (w, 0.13), (-w, 0.13))]
                for k in hold
            ],
            "#6a1a1c",
            caps=True,
        )
    M = 92 if g.hero else 14
    blades = []
    for i in range(M + 1):
        t = i / M
        p, d, n = at(t)
        back = smooth((t - 0.62) / 0.38) if kind == "long" else smooth((abs(t - 0.5) - 0.30) / 0.2)
        rise = smooth(t / 0.16) if kind == "long" else 1 - 0.18 * back
        L = (0.40 + 0.26 * rise) * (1 + (0.85 if kind == "long" else 0.10) * back)
        s = 1 if kind == "long" or t > 0.5 else -1
        dirn = (n * (1 - 0.45 * back) + d * s * (0.10 + (0.62 if kind == "long" else 0.12) * back)).normalized()
        down = V((0, 0, -1)) * (0.85 if kind == "long" else 0.18) * back
        blades.append((p + n * 0.12, dirn, d, L, down, back))
    if not g.hero:

        def col(k, i, p):
            return (RED_D, RED)[i in (2, 3)] if k % 2 else ("#94101b", RED_L)[i in (2, 3)]

        g.hull(
            [
                [
                    p + V((x * w, 0, 0)) + q * L * y + dn * L * y * y
                    for x, y in ((-0.95, 0), (0.95, 0), (1.25, 1), (-1.25, 1))
                ]
                for p, q, d, L, dn, b in blades
            ],
            col,
            smooth=False,
        )
        return
    for i, (p, q, d, L, dn, _b) in enumerate(blades):
        for j in range(6):
            x = (j - 2.5) * w * 0.36 + (0.012 if i % 2 else -0.012)
            k = r.uniform(0.80, 1.14)
            tip = mix(RED, RED_L, r.uniform(0, 0.8))
            root = mix(RED_D, "#4a0810", r.uniform(0, 0.7))
            jx, jd = r.uniform(-0.03, 0.03), r.uniform(-0.05, 0.05)
            rings = []
            for f, ww, dd in ((0, 0.026, 0.030), (0.45, 0.036, 0.040), (0.78, 0.030, 0.028), (1.0, 0.006, 0.006)):
                c = p + V((x * (1 + 0.55 * f) + jx * f, 0, 0)) + q * L * k * f + dn * L * k * f * f + d * jd * f
                rings.append([c + V((sx * ww, 0, 0)) + d * sy * dd for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
            if (rings[0][1] - rings[0][0]).cross(rings[0][3] - rings[0][0]).dot(q) < 0:
                rings = [z[::-1] for z in rings]
            tones = [root, mix(root, tip, 0.55), mix(root, tip, 0.9), mix(tip, "#ff5a30", 0.2)]
            g.hull(rings, lambda k_, i_, p_: tones[k_], smooth=False)


# ---------------------------------------------------------------- the muscle cuirass. Torso space: origin between the hips, 2 x 1 x 2
def _hill(x, z, cx, cz, rx, rz, h, p=4, e=0.6):
    return h * max(0.0, 1 - abs((x - cx) / rx) ** p - abs((z - cz) / rz) ** p) ** e


def muscles(x, z):
    a = abs(x)
    f = _hill(a, z, 0.475, 1.45, 0.45, 0.38, 0.135, 3.2, 0.55)
    for i, zz in enumerate((1.00, 0.735, 0.47)):
        f = max(f, _hill(a, z, 0.215, zz, 0.185, 0.128, 0.078 - 0.008 * i, 3.4, 0.5))
    f = max(f, _hill(a, z, 0.70, 0.74, 0.25, 0.42, 0.060, 3, 0.55))
    f -= 0.05 * math_gauss(a, 0, 0.045) * smooth((z - 0.45) / 0.2) * smooth((1.75 - z) / 0.2)
    return f - 0.05 * math_gauss(x, 0, 0.05) * math_gauss(z, 0.30, 0.05)


def spine(x, z):
    a = abs(x)
    f = max(_hill(a, z, 0.50, 1.40, 0.42, 0.42, 0.075, 3), _hill(a, z, 0.24, 0.62, 0.19, 0.42, 0.045, 3))
    return f - 0.05 * math_gauss(a, 0, 0.05)


def chest(x, z, off=0.0):
    """Point on the front of the cuirass."""
    b = 0.565 + 0.045 * smooth((z - 0.9) / 0.6) + 0.10 * max(0, (0.34 - z) / 0.24) ** 1.5
    k = max(0.0, 1 - abs(x / 1.09) ** 7) ** (1 / 7)
    return V((x, -b * k - muscles(x, z) * k - off, z))


@lru_cache(None)
def cuirass(hero=True, rich=False, metal=BRONZE):
    g = new(hero)
    nz = 34 if hero else 7
    nx = 30 if hero else 8
    xs = [-0.985 + 1.97 * i / nx for i in range(nx + 1)]
    side = [(1.045, -0.36), (1.055, 0.0), (1.045, 0.36)]
    light, dark = mix(metal, BRONZE_L, 0.35), mix(metal, "#5a2f16", 0.72)

    def ring(z):
        w = 1 + 0.075 * max(0, (0.34 - z) / 0.24) ** 1.5 - 0.03 * math_gauss(z, 0.55, 0.3)
        o = []
        b = 0.565 + 0.10 * max(0, (0.34 - z) / 0.24) ** 1.5
        for x in xs:
            p = chest(x, z)
            p.x *= w
            o.append(p)
        o += [V((x * w, y, z)) for x, y in side]
        for x in xs[::-1]:
            k = max(0.0, 1 - abs(x / 1.09) ** 7) ** (1 / 7)
            o.append(V((x * w, (b + 0.03 + spine(x, z)) * k, z)))
        return o + [V((-x * w, y, z)) for x, y in side[::-1]]

    zs = [0.10 + 1.86 * k / nz for k in range(nz + 1)]
    rings = [ring(z) for z in zs]
    for z, s in ((2.03, 0.94), (2.075, 0.84), (2.09, 0.60)):
        q = ring(1.96)
        rings.append([V((p.x * s, p.y * (s if s > 0.9 else s * 0.98), z)) for p in q])  # over the shoulders to the neck
    m = len(xs)

    def tone(k, i, p):
        z = p.z
        x = p.x
        if z > 1.97:
            return metal
        f = muscles(x, z) if i < m else spine(x, z) * 1.5 if m + 3 <= i < 2 * m + 3 else 0.06
        t = smooth(f / 0.10)
        return mix(dark, light, 0.12 + 0.80 * t) if i < 2 * m + 3 else metal

    with g.metal():
        g.hull(rings, tone, smooth=True)
        q = ring(0.10)
        g.cord([p * 1.0 for p in q], 0.050 if hero else 0.06, BRONZE_L, 8 if hero else 4, closed=True)
        h = lambda s: [
            V((0.60 * cos(t) * s, 0.42 * sin(t) * s - 0.02, 2.10))
            for t in [tau * i / (28 if hero else 8) for i in range(28 if hero else 8)]
        ]
        g.cord(h(1.0), 0.062, BRONZE_L, 8 if hero else 4, closed=True)
        for s in (-1, 1):  # shoulder pieces, tied down in front to a ring
            path = [
                V((s * 0.66, 0.60, 1.62)),
                V((s * 0.68, 0.655, 1.88)),
                V((s * 0.69, 0.44, 2.115)),
                V((s * 0.69, 0.0, 2.15)),
                V((s * 0.68, -0.46, 2.12)),
                V((s * 0.655, -0.70, 1.93)),
                V((s * 0.62, -0.79, 1.66)),
            ]
            strap(g, spline(path, 4 if hero else 1), 0.235, 0.075, metal, BRONZE_L if hero else None)
            if hero:
                [
                    g.stamp(rivet(0.045), aim(p, n))
                    for p, n in (
                        (chest(s * 0.70, 1.80, 0.13), (0, -1, 0.35)),
                        (chest(s * 0.52, 1.80, 0.13), (0, -1, 0.35)),
                    )
                ]
                g.cord(
                    [
                        chest(s * 0.60, 1.56, 0.05) + V((0.075 * cos(t), 0, 0.075 * sin(t)))
                        for t in [tau * i / 14 for i in range(14)]
                    ],
                    0.018,
                    "#ffdf9c",
                    6,
                    closed=True,
                )
        if hero:
            for s in (-1, 1):  # hinges with pins down both sides
                for z in (0.55, 1.05, 1.50):
                    g.rbox((s * 1.06, 0, z), (0.07, 0.30, 0.17), BRONZE_L, 0.025, 2)
                    g.tube((s * 1.105, 0, z - 0.11), (s * 1.105, 0, z + 0.11), 0.028, "#8a5226", 8)
                g.stamp(rivet(0.032, "#a5672f"), aim(chest(s * 0.52, 1.36), (0, -1, -0.1)))
            for i in range(21):
                x = -0.94 + 1.88 * i / 20
                g.stamp(rivet(0.026), aim(chest(x, 0.215, 0.0), (0, -1, 0.2)))
    return g


def strap(g, pts, w, t, c, edge=None, up=None, tile=None):
    """A flat band along pts, lying on what is inside of its curve. w half width, t thickness. up: width direction (default X)."""
    rings = []
    for k, p in enumerate(pts):
        d = (V(pts[min(len(pts) - 1, k + 1)]) - V(pts[max(0, k - 1)])).normalized()
        x = V(up(k) if callable(up) else up or (1, 0, 0))
        x = (x - d * x.dot(d)).normalized()
        n = d.cross(x)
        rings.append((V(p), x, n))
    s = 1 if rings[len(rings) // 2][2].dot(V(rings[len(rings) // 2][0]) - V((0, 0, 1.2))) > 0 else -1
    sec = [(-w, 0), (w, 0), (w, t), (-w, t)]
    r = [[p + x * a + n * s * b for a, b in (sec if s < 0 else sec[::-1])] for p, x, n in rings]
    st = len(g.f)
    g.loft(r, c, smooth=g.hero)
    if tile:
        L = len(pts) - 1
        for f in range(st, st + L * 4):
            k, i = divmod(f - st, 4)
            a, b, q = TILES[tile]
            g.uv[f * 4 : f * 4 + 4] = g.uv[f * 4 : f * 4 + 4]
    if edge:
        for h in (-1, 1):
            g.cord([p + x * h * w + n * s * t for p, x, n in rings], 0.024, edge, 6)


# ---------------------------------------------------------------- limbs
_LEG = Oval(0.545, 0.55, 4.2)


@lru_cache(None)
def greave(hero=True, metal=BRONZE):
    """Shin guard. Origin at the ankle, z up along the shin to the knee at 0.92, front -Y."""
    g = new(hero)
    m = 1.42
    H = 1.13

    def P(u, v):
        s = (u - 0.5) * 2 * m
        x, y = _LEG.at(s)
        z = -0.02 + H * v
        a = abs(s)
        f = 1 - 0.09 * smooth((0.35 - v) / 0.35) + 0.05 * math_gauss(v, 0.52, 0.2) * smooth((a - 0.5) / 0.4)
        b = 0.055 * math_gauss(a, 0, 0.10) * smooth((0.72 - v) / 0.1) + _hill(
            x, v, 0, 0.84, 0.40, 0.155, 0.15, 2.4, 0.6
        )
        b -= 0.03 * math_gauss(v, 0.665, 0.03) * (a < 0.6)
        top = 0.10 * smooth(1 - a / 0.7) * smooth((v - 0.6) / 0.4)
        return V((x * f, y * f - b, z + top))

    def uv(u, v):
        s = (u - 0.5) * 2 * m
        a = abs(s)
        t = 0.36 * a / 0.52 if a < 0.52 else 0.36 + 0.14 * (a - 0.52) / (m - 0.52)
        return 0.5 + (t if s > 0 else -t), v

    with g.metal():
        g.sheet(P, 30 if hero else 8, 18 if hero else 4, mix(metal, "#ffffff", 0.75), "greave", uv)
        edge = (
            [P(i / 24, 0) for i in range(25)]
            + [P(1, i / 10) for i in range(1, 11)]
            + [P(1 - i / 24, 1) for i in range(1, 25)]
            + [P(0, 1 - i / 10) for i in range(1, 10)]
        )
        g.cord(edge if hero else edge[::4], 0.034, BRONZE_L, 7 if hero else 3, closed=True)
    if hero:
        for z in (0.24, 0.78):
            g.cord(
                [V((x, 0.53 + 0.03 * (abs(x) < 0.4), z + 0.03 * sin(x * 9))) for x in (-0.53, -0.3, 0, 0.3, 0.53)],
                0.030,
                LEATHER_D,
                6,
            )
            g.ball((0.06, 0.585, z), (0.06, 0.045, 0.05), LEATHER_, 8)
    return g


@lru_cache(None)
def bracer(hero=True, metal=BRONZE, trim=BRONZE_L):
    """Forearm guard. z from the wrist (0) to the elbow (0.62)."""
    g = new(hero)
    o = Oval(0.535, 0.54, 4.2)
    n = 28 if hero else 8
    ring = lambda z, k: [V((*(c * k for c in o.at((i / n * 2 - 1) * o.length)), z)) for i in range(n)]
    with g.metal():
        g.hull(
            [ring(z, k) for z, k in ((0.0, 0.985), (0.06, 1.0), (0.28, 0.985), (0.56, 1.03), (0.62, 1.03))][::1],
            lambda k, i, p: (metal, mix(metal, BRONZE_L, 0.3), mix(metal, BRONZE_D, 0.5), metal, metal)[k],
            smooth=True,
            caps=False,
        )
        for z, k in ((0.02, 0.985), (0.60, 1.03)) if hero else ((0.60, 1.03),):
            g.cord(ring(z, k), 0.038, trim, 7 if hero else 3, closed=True)
        if hero:
            g.cord(ring(0.31, 0.985), 0.020, trim, 6, closed=True)
            for x in (-0.33, 0, 0.33):
                for z in (0.17, 0.46):
                    g.stamp(rivet(0.034), aim((x, -0.538, z), (0, -1, 0)))
    return g


def fist(g, p, axis, out, skin, tile="skin", grip=True):
    """A closed hand round a bar along axis. out: the way the forearm points."""
    m = aim(p, axis, V(axis).cross(V(out)))  # z along the bar, y = z cross x, points along -out or out
    y = V((m[0][1], m[1][1], m[2][1]))
    s = 1 if y.dot(V(out)) > 0 else -1
    with g.at(m):
        if not g.hero:
            g.rbox((0, 0, 0), (0.80, 0.80, 0.84), skin, tile=tile)
            return
        g.rbox((0, -s * 0.18, 0), (0.80, 0.42, 0.86), skin, 0.12, 3, tile)
        for i in range(4):
            g.rbox((0, s * 0.10, (i - 1.5) * 0.222), (0.84 - 0.04 * (i in (0, 3)), 0.60, 0.216), skin, 0.085, 3, tile)
        g.rbox((0.30, s * 0.22, 0.27), (0.25, 0.42, 0.25), mix(skin, "#ffffff", 0.0), 0.10, 3, tile)


# ---------------------------------------------------------------- arms
RAD = 1.50


def bowl(r):
    r = r / RAD
    return 0.0 if r > 0.86 else -0.36 * (1 - (r / 0.86) ** 2.5) - 0.02


@lru_cache(None)
def aspis(hero=True, rich=False, emblem=RED):
    """The big round shield. Origin in the plane of the rim, front to -Y."""
    g = new(hero)
    N = 56 if hero else 18
    rs = (
        [0.0, 0.25, 0.5, 0.75, 1.0, 1.15, 1.26, 1.29, 1.31, 1.38, 1.46, 1.50] if hero else [0.0, 0.62, 1.05, 1.29, 1.50]
    )

    def front(u, v):
        i = v * (len(rs) - 1)
        k = min(len(rs) - 2, int(i + 1e-6))
        r = lerp(rs[k], rs[k + 1], i - k)
        t = -tau * u
        return V(
            (r * cos(t), bowl(r) - (0.030 * sin(pi * min(1, max(0, (r - 1.29) / 0.21))) if r > 1.29 else 0), r * sin(t))
        )

    with g.metal():
        g.sheet(front, N, len(rs) - 1, "#ffffff", "aspis", None, flip=True)
        q = len(g.f) - N * (len(rs) - 1)
        a, b, n = TILES["aspis"]  # flat projection of the painted face
        for f in range(q, len(g.f)):
            for c, i in enumerate(g.f[f]):
                x, _, z = g.v[i]
                g.uv[f * 4 + c] = (
                    (a + 0.012 + (0.5 + x / RAD / 2.0) * (n - 0.024)) / 8,
                    1 - (b + n - 0.012 - (0.5 + z / RAD / 2.0) * (n - 0.024)) / 8,
                )
        g.cord(
            [V((RAD * cos(tau * i / N), 0.03, RAD * sin(tau * i / N))) for i in range(N)],
            0.055,
            BRONZE_L,
            8 if hero else 4,
            closed=True,
        )
    # inside: boards with a leather lining, arm band, grip and cord
    k = 24 if hero else 10

    def inner(u, v):
        t = -tau * u
        r = v * (RAD - 0.01)
        return V((r * cos(t), min(0.05, bowl(r) + 0.10 if r < 1.29 else 0.05), r * sin(t)))

    g.sheet(
        inner,
        k,
        6 if hero else 2,
        "#9a5a38",
        "leather",
        lambda u, v: (0.5 + 0.35 * v * cos(tau * u), 0.5 + 0.35 * v * sin(tau * u)),
    )
    if hero:
        with g.metal():
            g.loft(
                [
                    [
                        V((x, y, z))
                        for x, y in ((x0 - 0.17, y0), (x0 + 0.17, y0), (x0 + 0.17, y0 + 0.05), (x0 - 0.17, y0 + 0.05))
                    ]
                    for x0, y0, z in [
                        (0.15, -0.2 + 0.55 * sin(pi * i / 10), 0.62 * cos(pi * i / 10)) for i in range(11)
                    ]
                ],
                BRONZE,
            )
            g.cord(
                [
                    V((1.18 * cos(tau * i / 40), 0.08 + 0.05 * abs(sin(4 * tau * i / 40)), 1.18 * sin(tau * i / 40)))
                    for i in range(40)
                ],
                0.032,
                RED,
                6,
                closed=True,
            )
            [
                g.ball((1.18 * cos(tau * i / 8), 0.08, 1.18 * sin(tau * i / 8)), (0.07, 0.07, 0.07), BRONZE_L, 8)
                for i in range(8)
            ]
    # the lambda, painted thick, with a dark edge
    top, foot, hw = 0.98, -0.86, 0.175
    for s in (-1, 1):
        for grow, off, c in ((0.045, 0.016, "#4a0a10"), (0.0, 0.030, emblem)) if hero else ((0, 0.035, emblem),):

            def leg(u, v):
                z = lerp(top + grow, foot - grow, v)
                x = lerp(0.0, 0.80, (top - z) / (top - foot))
                lo, hi = x - hw - grow, x + hw + grow
                lo = max(0.0, lo) if s == 1 else max(0.0, lo)
                X = lerp(lo, hi, u)
                r = sqrt(X * X + z * z)
                return V((s * X, bowl(min(r, 1.285)) - off, z))

            wear = lambda u, v: mix(c, "#7c0f16" if c != "#4a0a10" else c, 0.55 * abs(sin(v * 9.1 + u * 2.3 + s)) ** 3)
            g.sheet(leg, 4 if hero else 1, 16 if hero else 5, wear if hero else c, "linen", flip=s < 0)
    if rich:
        with g.metal():
            for i in range(24):
                t = tau * i / 24
                g.stamp(rivet(0.05, "#ffd879"), aim((1.40 * cos(t), -0.03, 1.40 * sin(t)), (0, -1, 0)))
            g.cord(
                [V((1.235 * cos(tau * i / 64), bowl(1.235) - 0.01, 1.235 * sin(tau * i / 64))) for i in range(64)],
                0.035,
                "#ffd879",
                8,
                closed=True,
            )
    return g


@lru_cache(None)
def dory(hero=True, butt=3.6, length=9.0, rich=False):
    """The spear along z, hand at the origin, butt spike at -butt."""
    g = new(hero)
    n = 10 if hero else 5
    a, b = -butt, length - butt
    tb = lambda z0, z1, r0, r1, c, tile=None: g.sheet(
        lambda u, v: V((lerp(r0, r1, v) * cos(tau * u), lerp(r0, r1, v) * sin(tau * u), lerp(z0, z1, v))),
        n,
        1,
        c,
        tile,
        lambda u, v: (0.2 + 0.2 * u, v),
    )
    tb(a + 0.55, b - 0.95, 0.076, 0.062, "#ffffff", "wood")
    with g.metal():
        if hero:
            g.turned(
                [
                    (a, 0.006),
                    (a + 0.42, 0.085),
                    (a + 0.50, 0.105),
                    (a + 0.56, 0.085),
                    (a + 0.78, 0.092),
                    (a + 0.80, 0.076),
                ],
                BRONZE,
                10,
                True,
            )
            g.turned(
                [(b - 1.02, 0.064), (b - 1.0, 0.105), (b - 0.93, 0.105), (b - 0.88, 0.082), (b - 0.70, 0.07)],
                BRONZE_L,
                10,
            )
            blade = [(0.70, 0.05), (0.60, 0.165), (0.48, 0.195), (0.30, 0.140), (0.12, 0.062), (0.0, 0.004)]
            rg = [
                [
                    V((w, 0, b - z)),
                    V((0, 0.048 * min(1, w / 0.1), b - z)),
                    V((-w, 0, b - z)),
                    V((0, -0.048 * min(1, w / 0.1), b - z)),
                ]
                for z, w in blade
            ]
            g.hull(rg, lambda k, i, p: "#ffffff" if i in (0, 2) else "#c3cedb", smooth=False)
        else:
            g.turned([(a, 0.01), (a + 0.6, 0.1)], BRONZE, 4, False)
            g.hull(
                [
                    [V((w, 0, b - z)), V((0, 0.05, b - z)), V((-w, 0, b - z)), V((0, -0.05, b - z))]
                    for z, w in ((0.95, 0.06), (0.55, 0.19), (0.0, 0.004))
                ],
                "#e8eef6",
                smooth=False,
            )
    if hero:
        for i in range(11):
            z = -0.46 + i * 0.092
            g.turned([(z, 0.088), (z + 0.045, 0.100), (z + 0.09, 0.088)], (LEATHER_, LEATHER_D)[i % 2], 10)
        if rich:
            with g.metal():
                [
                    g.turned([(z, 0.085), (z + 0.04, 0.12), (z + 0.08, 0.085)], "#ffd879", 12)
                    for z in (0.62, 0.74, -0.70, -0.82)
                ]
    return g


@lru_cache(None)
def xiphos(hero=True, rich=False):
    """The short sword in its scabbard: z up along the hilt, mouth of the scabbard at the origin."""
    g = new(hero)
    c = "#5a1c1a" if not rich else "#7a1218"
    sec = lambda w, t, z: [V((x * w, y * t, z)) for x, y in ((-1, 0), (0, -1), (1, 0), (0, 1))]
    if not hero:
        g.hull([sec(0.13, 0.07, z) for z in (-1.35, 0)], c, smooth=False)
        g.box((0, 0, 0.04), (0.42, 0.12, 0.08), BRONZE_L)
        g.box((0, 0, 0.27), (0.10, 0.10, 0.40), "#efe2c4")
        g.box((0, 0, 0.49), (0.19, 0.17, 0.12), BRONZE_L)
        return g
    g.hull(
        [
            [V((x * w, y * t, z)) for x, y in outline(1, 1, 1, 0.6, 0.6, 3)]
            for z, w, t in ((-1.36, 0.115, 0.06), (-0.7, 0.165, 0.075), (0, 0.145, 0.075))
        ],
        c,
        smooth=True,
    )
    with g.metal():
        g.turned([(-1.56, 0.01), (-1.50, 0.075), (-1.42, 0.075), (-1.38, 0.12)], BRONZE_L, 12)
        g.rbox((0, 0, -1.32), (0.27, 0.16, 0.16), BRONZE, 0.03)
        g.rbox((0, 0, -0.10), (0.35, 0.19, 0.22), BRONZE, 0.035)
        g.rbox((0, 0, -0.62), (0.36, 0.175, 0.09), BRONZE_L, 0.025)
        g.rbox((0, 0, 0.055), (0.56, 0.17, 0.10), BRONZE_L, 0.035)
        g.turned([(0.55, 0.06), (0.60, 0.13), (0.69, 0.13), (0.75, 0.05)], BRONZE_L, 14)
        for z in (-0.10, -1.32):
            g.stamp(rivet(0.03), aim((0, -0.10, z), (0, -1, 0)))
    for i in range(5):
        g.turned([(0.10 + i * 0.09, 0.066), (0.145 + i * 0.09, 0.088), (0.19 + i * 0.09, 0.066)], "#f1e3c6", 10)
    return g


@lru_cache(None)
def persian_spear(hero=True, butt=3.0, length=7.6, gold=False):
    """Spear with the silver (or gold) apple at the lower end."""
    g = new(hero)
    n = 10 if hero else 5
    a, b = -butt, length - butt
    ball = "#ffcf55" if gold else SILVER_
    g.sheet(
        lambda u, v: V((0.066 * cos(tau * u), 0.066 * sin(tau * u), lerp(a, b - 0.8, v))),
        n,
        1,
        "#e0a878",
        "wood",
        lambda u, v: (0.6 + 0.2 * u, v),
    )
    with g.metal():
        g.ball((0, 0, a), (0.21, 0.21, 0.21), ball, 14 if hero else 6)
        w = (
            [(0.86, 0.05), (0.60, 0.15), (0.0, 0.004)]
            if not hero
            else [(0.72, 0.045), (0.62, 0.13), (0.45, 0.165), (0.2, 0.09), (0.0, 0.004)]
        )
        g.hull(
            [[V((x, 0, b - z)), V((0, 0.045, b - z)), V((-x, 0, b - z)), V((0, -0.045, b - z))] for z, x in w],
            "#f2f6fb",
            smooth=False,
        )
        if hero:
            g.turned(
                [(b - 1.0, 0.07), (b - 0.97, 0.11), (b - 0.90, 0.11), (b - 0.80, 0.07), (b - 0.68, 0.06)], "#ffcf55", 10
            )
            g.turned([(a + 0.17, 0.10), (a + 0.22, 0.13), (a + 0.30, 0.09), (a + 0.5, 0.07)], ball, 12)
            for t in [tau * i / 8 for i in range(8)]:
                g.stamp(rivet(0.035, "#ffffff"), aim((0.2 * cos(t), 0.2 * sin(t), a), (cos(t), sin(t), 0)))
    return g


def flames(g, at, size=1.0, phase=0.0, seed=0):
    """Tongues of fire that lick upwards, one loop per phase."""
    r = random.Random(seed)
    g.now, old = 2, g.now
    n = 10 if g.hero else 6
    m = 9 if g.hero else 5
    for k, (w, h, ox, oy) in enumerate(
        ((0.27, 1.45, 0, 0), (0.17, 0.95, 0.13, -0.05), (0.16, 0.80, -0.14, 0.04), (0.13, 0.62, 0.02, -0.15))[
            : 4 if g.hero else 2
        ]
    ):
        q = k * 2.1 + r.random()
        rings = []
        hh = h * (1 + 0.14 * sin(tau * phase * (1 + k % 2) + q))
        for i in range(m + 1):
            t = i / m
            rr = w * (0.62 + 0.38 * sin(pi * min(1, t * 1.9))) * (1 - t**1.7) + 0.003
            dx = (
                ox * (1 - 0.5 * t)
                + 0.17 * t**1.4 * sin(tau * phase - t * 4.2 + q)
                + 0.05 * t * sin(tau * 2 * phase - t * 8 + q)
            )
            dy = oy * (1 - 0.5 * t) + 0.14 * t**1.4 * cos(tau * phase - t * 3.6 + q)
            rings.append(
                [V(at) + V((rr * cos(tau * j / n) + dx, rr * sin(tau * j / n) + dy, hh * t)) * size for j in range(n)]
            )
        g.hull(rings, lambda k_, i_, p: mix("#ffb41e", "#fb3204", min(1, 1.15 * (k_ / m) ** 0.75)), smooth=True)
    for k in range(5 if g.hero else 2):
        t = (phase + k * 0.37) % 1
        g.ball(
            V(at) + V((0.22 * sin(k * 2.4 + t * 5), 0.2 * cos(k * 1.9 + t * 4), 0.9 + 1.6 * t)) * size,
            (0.032 * (1 - t) + 0.008,) * 3,
            "#ff7010",
            4,
        )
    g.now = old


@lru_cache(None)
def torch(hero=True):
    """A pitch torch along z, hand at the origin, fire at 1.55."""
    g = new(hero)
    n = 10 if hero else 5
    g.sheet(
        lambda u, v: V(
            (lerp(0.075, 0.10, v) * cos(tau * u), lerp(0.075, 0.10, v) * sin(tau * u), lerp(-0.95, 1.15, v))
        ),
        n,
        1,
        "#b98a5e",
        "wood",
    )
    g.turned([(1.0, 0.12), (1.12, 0.21), (1.42, 0.24), (1.55, 0.17)], "#3a1f16", n)
    if hero:
        with g.metal():
            for z in (1.14, 1.36):
                g.cord(
                    [V((0.235 * cos(tau * i / 16), 0.235 * sin(tau * i / 16), z)) for i in range(16)],
                    0.03,
                    "#ffc65a",
                    6,
                    closed=True,
                )
            for t in [tau * i / 6 for i in range(6)]:
                g.cord(
                    [
                        V((r * cos(t), r * sin(t), z))
                        for r, z in ((0.11, 0.86), (0.25, 1.14), (0.275, 1.42), (0.33, 1.62))
                    ],
                    0.024,
                    "#e0a040",
                    6,
                )
    return g


@lru_cache(None)
def wicker(hero=True):
    """The willow shield: tall, slightly bent, leather edge, bronze boss. Front -Y."""
    g = new(hero)
    W, H = 0.86, 1.62

    def P(u, v):
        z = v * 2 - 1
        w = W * (1 - 0.16 * math_gauss(z, 0, 0.30)) * max(0.02, 1 - abs(z) ** 5.5) ** 0.42
        x = (u * 2 - 1) * w
        return V((x, -0.20 * (1 - (x / W) ** 2) + 0.05, z * H))

    nu, nv = (12, 26) if hero else (4, 8)
    uv = lambda u, v: (0.05 + 0.9 * u, 0.04 + 0.92 * v)
    g.sheet(P, nu, nv, "#ffffff", "wicker", uv)
    g.sheet(lambda u, v: P(u, v) + V((0, 0.07, 0)), nu, nv, "#b08a64", "wicker", uv, flip=True)
    n = 26 if hero else 8
    edge = [P(1, i / n) for i in range(n + 1)] + [P(0, 1 - i / n) for i in range(n + 1)]
    g.cord([p + V((0, 0.035, 0)) for p in edge], 0.075, "#7a2f1c", 8 if hero else 4, closed=True)
    with g.metal():
        if hero:
            g.turned_y(
                (0, -0.13, 0),
                [(0, 0.30), (0.04, 0.30), (0.07, 0.24), (0.14, 0.20), (0.20, 0.08), (0.21, 0.004)],
                BRONZE_L,
                20,
            )
            for t in [tau * i / 8 for i in range(8)]:
                g.stamp(rivet(0.032), aim((0.26 * cos(t), -0.17, 0.26 * sin(t)), (0, -1, 0)))
            [
                g.stamp(rivet(0.036), aim(P(u, v) + V((0, -0.02, 0)), (0, -1, 0)))
                for u in (0.09, 0.91)
                for v in (0.15, 0.32, 0.5, 0.68, 0.85)
            ]
        else:
            g.turned_y((0, -0.13, 0), [(0, 0.28), (0.18, 0.1)], BRONZE_L, 6)
    return g


def _turned_y(s, p, prof, c, n):
    with s.at(T(p) @ R("X", pi / 2)):
        s.turned(prof, c, n)


Fig.turned_y = _turned_y


@lru_cache(None)
def cap(hero=True, c="#ffffff"):
    """Soft felt cap of the guard: rounded crown that nods forward, flaps over ears and neck, a ribbon. Origin: middle of the head."""
    g = new(hero)
    o = Oval(0.70, 0.72, 3.4)
    n = 32 if hero else 10
    prof = [
        (0.30, 1.0, 0, 0),
        (0.42, 1.03, 0, 0),
        (0.70, 0.98, 0, -0.02),
        (0.92, 0.80, 0, -0.07),
        (1.06, 0.54, 0, -0.16),
        (1.10, 0.25, 0, -0.24),
        (1.08, 0.02, 0, -0.27),
    ]
    prof = prof if hero else prof[::2]
    g.hull(
        [
            [
                V((x * k, y * k + dy, z + (0.035 * sin(i * 1.7 + z * 9) if hero and z > 0.5 else 0)))
                for i, (x, y) in enumerate(o.at((j / n * 2 - 1) * o.length) for j in range(n))
            ]
            for z, k, _, dy in prof
        ],
        lambda k, i, p: mix("#d8a94f", "#f6dc93", smooth(p.z)) if c == "#ffffff" else c,
        smooth=True,
        caps=False,
    )

    def flap(u, v):
        s = lerp(0.60, 2 * o.length - 0.60, u)
        s = s if s <= o.length else s - 2 * o.length
        x, y = o.at(s)
        d = abs(u - 0.5) * 2
        z = lerp(0.36, -0.74 + 0.10 * d, v)
        k = 1.0 - 0.06 * v + 0.10 * v * v * (1 - d) + (0.018 * sin(u * 40) * v if hero else 0)
        return V((x * k, y * k, z))

    g.sheet(
        flap, 34 if hero else 8, 8 if hero else 2, lambda u, v: mix("#f3d68a", "#c08f3e", v * 0.7), "felt", flip=False
    )
    g.sheet(lambda u, v: flap(u, v) * 0.955, 20 if hero else 6, 4 if hero else 1, "#8d6426", flip=True)
    if hero:
        g.cord(
            [flap(0, i / 8) for i in range(9)]
            + [flap(i / 34, 1) for i in range(1, 35)]
            + [flap(1, 1 - i / 8) for i in range(1, 9)],
            0.035,
            "#b37f34",
            6,
        )
    ring = [V((*(k * 1.045 for k in o.at((i / n * 2 - 1) * o.length)), 0.36)) for i in range(n)]
    if hero:
        k = 72
        hoop = [o.at((i / k * 2 - 1) * o.length) for i in range(k)]
        for q, c_ in ((0, "#1f5fae"), (tau / 3, "#f3ead0"), (2 * tau / 3, "#1f5fae")):
            g.cord(
                [
                    V(
                        (
                            x * (0.985 + 0.05 * cos(i / k * tau * 12 + q)),
                            y * (0.985 + 0.05 * cos(i / k * tau * 12 + q)),
                            0.36 + 0.055 * sin(i / k * tau * 12 + q),
                        )
                    )
                    for i, (x, y) in enumerate(hoop)
                ],
                0.062,
                c_,
                7,
                closed=True,
            )
    else:
        g.cord([V((p.x * 0.96, p.y * 0.96, p.z)) for p in ring], 0.085, "#1f5fae", 4, closed=True)
    return g


@lru_cache(None)
def black_beard(hero=True, long=False):
    """Curled black beard and moustache on the front of a 1.2 head."""
    g = new(hero)
    K, K2 = "#19110f", "#3b2a25"
    if not hero:
        g.hull(
            [
                [V((x * w, y, z)) for x, y in ((-1, 0.1), (-1, -0.66), (1, -0.66), (1, 0.1))][::-1]
                for z, w in ((-0.18, 0.62), (-0.60, 0.60), (-1.02, 0.36))
            ][::-1],
            K,
            smooth=False,
        )
        return g
    for row in range(7 if not long else 11):
        z = -0.24 - row * 0.115
        w = 0.60 - 0.026 * max(0, row - 2) ** 1.25
        n = max(3, int(w * 2 / 0.150))
        mouth = row in (0, 1)
        for i in range(n):
            x = (i - (n - 1) / 2) * (2 * w / n) + (0.0 if row % 2 else 0.0)
            if mouth and abs(x) < (0.22 if row == 1 else 0.36):
                continue
            y = -0.655 - 0.05 * (1 - (x / 0.62) ** 2) - 0.012 * row
            g.cord(
                [
                    V((x + r_ * cos(t), y - 0.05 * (1 - r_ / 0.075), z + r_ * sin(t)))
                    for r_, t in [(0.072 * (1 - k / 13), k * 0.72 + (i + row) * 0.5) for k in range(12)]
                ],
                0.030,
                mix(K, K2, 0.75 * ((i * 7 + row * 3) % 5) / 4),
                5,
            )
        if not mouth:
            g.rbox((0, -0.60 - 0.010 * row, z), (2 * w, 0.18, 0.13), K, 0.05, 2)
    for h in (-1, 1):
        g.cord(
            [
                V((h * x, -0.70 - y, z))
                for x, y, z in (
                    (0.0, 0.0, -0.205),
                    (0.10, 0.04, -0.195),
                    (0.22, 0.045, -0.225),
                    (0.33, 0.03, -0.30),
                    (0.40, 0.0, -0.30),
                )
            ],
            [0.035, 0.05, 0.055, 0.040, 0.012],
            K,
            8,
        )
        g.rbox((h * 0.585, -0.36, -0.16), (0.10, 0.44, 0.62), K, 0.04, 2)
    return g
