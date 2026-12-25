"""The Persian fleet.

ship(s, at, yaw, kind=0, royal=False, speed=0)     one trireme near the lens: 92 studs long, bow at -Y of its own space, water line at z 0.
    -> its root, with root.parts = hull, oars, mast (an empty at its foot: turn it and the mast falls), top (the upper half), front.
    royal=True: the king's gold ship, a third bigger. root.throne is the middle of the platform at the bow, root.stand(x, y) a place on it.
fleet(s, n=1000, box=(x0, x1, y0, y1), yaw=pi/2, speed=0.12)      a thousand ships to the horizon, oars going, on the waves.
    sink=(f0, f1): between these frames nearly all of them heel over and go under, each at its own moment. calm: above 1 they roll more.
break_up(s, root, f0)                 one near ship in the storm: the mast snaps, she heels over and goes down
lightning(s, frames, at, to)          a forked bolt and white light for two or three frames each
anchored(s)                           the king's ship off the shore, where he can look down on Napoleon's table"""

import math
import random
from math import atan2, cos, hypot, pi, sin, tau

import bpy
from mathutils import Euler, Matrix
from mathutils import Vector as V

from engine.anim import R, T, aim, empty, key, linear, object_in
from engine.mesh import Mesh, material
from engine.nodes import Net
from films.spartans.stage.ground import SEA, coast
from library.armies.loops import loop

GOLD, TAR, PLANK, RED, BLUE, BRONZE = "#f2b63c", "#3b2a28", "#9a6238", "#a32530", "#2457a8", "#cf8d3c"
CLOTHS = (
    ("#6d2a86", "#f3e6c8"),
    ("#b02a35", "#f5e9cf"),
    ("#2a5cae", "#f3e6c8"),
    ("#d08a2a", "#f7eeda"),
)  # sails: stripe, ground
L2, TOP = 46.0, 9.0  # half length, height of the deck
_c = lambda h, e=1.0: tuple(min(1, e * int(h[j : j + 2], 16) / 255) for j in (1, 3, 5))


def side(t, z):
    """A point of the hull on the right side: t from the bow (0) to the stern (1), z over the water."""
    k = max(0.0, min(1.3, z / TOP))
    yb = -L2 + 2.5 * (1 - k) - 1.6 * k * k
    ys = L2 - 6 * max(0, 1 - k) ** 1.5 + 2.0 * k
    q = min(1, t / 0.34)
    pb = max(0.0, 1 - (1 - q) ** 2.2) ** 0.85
    q = max(0, (t - 0.62) / 0.38)
    w = (0.62 + 0.38 * min(1, (z + 4) / (TOP + 1)) ** 0.7) if z > -4 else 0.3
    return V(
        (
            6.1 * w * pb * (1 - 0.74 * q**2.0),
            yb + (ys - yb) * t,
            z + (3.8 * max(0, 1 - t / 0.30) ** 2 + 6.2 * max(0, (t - 0.68) / 0.32) ** 2) * k,
        )
    )


def t_at(y):
    return min(1, max(0, (y + L2 + 1) / (2 * L2 + 2)))


def skin(y, z, h):
    """Frame on the hull: X along the planks, Y outwards, Z up the side."""
    t = t_at(y)
    p, a, u = side(t, z), side(min(1, t + 0.012), z) - side(max(0, t - 0.012), z), side(t, z + 0.6) - side(t, z - 0.6)
    a.normalize()
    n = a.cross(u).normalized()
    n = n if n.x > 0 else -n
    u = n.cross(a).normalized()
    u = u if u.z > 0 else -u
    M = Matrix((a, n, u)).transposed().to_4x4()
    M.translation = p
    return Matrix.Diagonal((h, 1, 1, 1)) @ M


def _disc(g, x, z, rx, rz, y, c, n=20, squint=0.0):
    g.panel(
        [
            (x + rx * cos(i * tau / n), y, z + rz * sin(i * tau / n) * (1 - squint * abs(cos(i * tau / n))))
            for i in range(n)
        ],
        c,
        uv=[(0, 0)] * n,
    )


ROWS = (
    (7.4, 17.5, 1.9, 0.0),
    (5.0, 14.8, 0.25, 1.0),
    (2.7, 12.2, 0.15, 2.0),
)  # port height, length, how far out, step along the ship


def oars(g, phase, lod, count=20):
    """Three rows of oars on both sides at one moment of the stroke (0..1). They pull from the bow towards the stern."""
    p = phase * tau
    sw = -0.40 * cos(p)
    for r, (z, L, out, step_) in enumerate(ROWS):
        if lod == 2 and r == 1:
            continue
        n = count if lod < 2 else count // 2
        for i in range(n):
            y = -26.5 + (55.0 / n) * (i + 0.5) + step_ * 0.9
            b = side(t_at(y), z)
            s_ = sw + 0.03 * sin(i * 0.9 + r)
            el = math.asin(max(-0.2, min(0.8, (z + 1.0) / L - (0.24 * max(0, -sin(p)) ** 0.7))))
            for h in (-1, 1):
                a = V((h * (b.x + out), y, z))
                d = V((h * cos(el) * cos(s_), cos(el) * sin(s_), -sin(el)))
                e = a + d * L
                m = a + d * L * 0.80
                if lod == 0:
                    g.tube(a - d * 1.2, m, 0.13, "#d9b27a", 6, 0.10)
                else:
                    g.beam(a - d * 0.4, m, 0.24 if lod == 1 else 0.5, 0.18 if lod == 1 else 0.2, "#d9b27a")
                w = V((0, 0, 1)).cross(d).normalized() * (0.36 if lod < 2 else 0.8)
                u = d.cross(w).normalized() * 0.09
                c = ("#c23a36", "#e8c04a", "#3a6cc0")[r]
                if lod == 0:
                    for q in (1, -1):
                        g.panel(
                            [m + w * 0.5 + u * q, e + w + u * q, e - w + u * q, m - w * 0.5 + u * q][::q],
                            c,
                            uv=[(0, 0)] * 4,
                        )
                    g.beam(m - d * 0.2, m + d * 0.25, 0.4, 0.3, GOLD)
                else:
                    g.panel([m + w * 0.6, e + w, e - w, m - w * 0.6], c, uv=[(0, 0)] * 4)


def hull(lod, royal=False, kind=0):
    g = Mesh()
    nt = (52, 22, 9)[lod]
    ts = [(i / nt) for i in range(nt + 1)]
    zs = [[-4 + 0.95 * i for i in range(15)], [-3, 0, 1.6, 3.6, 5.6, 7.4, 9.3], [-2, 1.2, 6.2, 9.3]][lod]

    def tone(z, i, k):
        if royal:
            c = GOLD if z > 6.2 else "#d99a2e" if z > 1.3 else "#7d1d2c"
        else:
            c = (
                TAR
                if z < 1.0
                else ("#7a4a2e", "#5b3a2c", "#8a5534", "#4a4038")[kind]
                if z < 6.3
                else (RED, "#6d2a86", BLUE, "#0f6d6a")[kind]
            )
        return _c(c, 0.88 + 0.22 * random.Random(k * 77 + (i + k * 3) // 5).random())

    for h in (-1, 1):
        for k, (z0, z1) in enumerate(zip(zs, zs[1:])):
            for i in range(nt):
                P = [side(ts[i], z0), side(ts[i + 1], z0), side(ts[i + 1], z1), side(ts[i], z1)]
                m = lambda p: (h * p.x, p.y, p.z)
                out = V((0.13, 0, 0))
                lo = [p + out if p.x > 0.3 else p for p in P[:2]] if lod == 0 else P[:2]
                c = tone((z0 + z1) / 2, i, k)
                g.panel([m(lo[0]), m(lo[1]), m(P[2]), m(P[3])][::h], c, uv=[(0, 0)] * 4)
                if lod == 0:
                    g.panel([m(P[0]), m(P[1]), m(lo[1]), m(lo[0])][::h], tuple(x * 0.4 for x in c), uv=[(0, 0)] * 4)
    # stern closes, deck
    e = [side(1, z) for z in zs]
    [
        g.panel([(-a.x, a.y, a.z), (a.x, a.y, a.z), (b.x, b.y, b.z), (-b.x, b.y, b.z)], RED, uv=[(0, 0)] * 4)
        for a, b in zip(e, e[1:])
    ]
    for i in range(nt):
        a, b = side(ts[i], TOP - 0.7), side(ts[i + 1], TOP - 0.7)
        for k in range(8 if lod == 0 else 1):
            n = 8 if lod == 0 else 1
            u0, u1 = 2 * k / n - 1, 2 * (k + 1) / n - 1
            g.panel(
                [(a.x * u0, a.y, a.z), (a.x * u1, a.y, a.z), (b.x * u1, b.y, b.z), (b.x * u0, b.y, b.z)],
                _c("#c4955c", 0.86 + 0.2 * random.Random(k * 13 + i // 4).random()),
                uv=[(0, 0)] * 4,
            )
    if lod == 0:  # life on the deck: gratings, coils of rope, chests, jars
        dz = lambda y: side(t_at(y), TOP - 0.7).z
        for y in (-13, 5, 13, 21) if not royal else (5, 13, 21):
            z = dz(y)
            g.box((0, y, z + 0.14), (3.4, 4.6, 0.28), "#6b4529", 0.03)
            [g.box((-1.3 + 0.52 * i, y, z + 0.30), (0.20, 4.2, 0.10), "#3a2620") for i in range(6)]
            [g.box((0, y - 1.75 + 0.7 * i, z + 0.34), (3.0, 0.18, 0.10), "#8a5a34") for i in range(6)]
        for i, (x_, y) in enumerate(
            ((3.5, 1.5), (-3.6, 8.8), (3.4, 17.2), (-3.4, 25), (3.2, 27), (-3.7, -7), (3.8, -10))
        ):
            z = dz(y)
            if i % 3 == 0:
                [
                    [
                        g.beam(
                            (
                                x_ + (0.8 - 0.05 * k) * cos(a * tau / 12),
                                y + (0.8 - 0.05 * k) * sin(a * tau / 12),
                                z + 0.16 + 0.24 * k,
                            ),
                            (
                                x_ + (0.8 - 0.05 * k) * cos((a + 1.1) * tau / 12),
                                y + (0.8 - 0.05 * k) * sin((a + 1.1) * tau / 12),
                                z + 0.16 + 0.24 * k,
                            ),
                            0.24,
                            0.24,
                            "#c9a66b",
                        )
                        for a in range(12)
                    ]
                    for k in range(3)
                ]
            elif i % 3 == 1:
                g.box((x_, y, z + 0.6), (1.5, 2.3, 1.2), RED if not royal else "#6d2a86", 0.08)
                for d in (-0.7, 0.7):
                    g.box((x_, y + d, z + 0.62), (1.58, 0.2, 1.28), GOLD, 0.02)
            else:
                for dx, dy in ((0, 0), (0.95, 0.3), (0.3, 1.0)):
                    with g.at(T((x_ + dx - 0.4, y + dy, z))):
                        g.turned(
                            [(0, 0.18), (0.3, 0.42), (1.0, 0.52), (1.5, 0.30), (1.7, 0.18), (1.95, 0.26), (1.96, 0.05)],
                            "#b8653c",
                            14,
                        )
    # the box for the upper rowers
    x = lambda y: side(t_at(y), 7.4).x
    n = (26, 6, 2)[lod]
    Y = [-28 + 57 * i / n for i in range(n + 1)]
    for h in (-1, 1):
        for a, b in zip(Y, Y[1:]):
            for z0, z1, o0, _o1, c in (
                (6.3, 8.6, 1.7, 1.7, "#e0b25a" if royal else ("#d9a648", "#caa052", "#d9a648", "#caa052")[kind]),
                (8.6, 8.9, 1.9, 1.9, GOLD),
                (6.0, 6.3, 1.9, 1.9, TAR if not royal else GOLD),
            ):
                xa, xb = x(a) + o0, x(b) + o0
                g.panel([(h * xa, a, z0), (h * xb, b, z0), (h * xb, b, z1), (h * xa, a, z1)][::h], c, uv=[(0, 0)] * 4)
            g.panel(
                [
                    (h * (x(a) - 0.3), a, 8.9),
                    (h * (x(a) + 1.9), a, 8.9),
                    (h * (x(b) + 1.9), b, 8.9),
                    (h * (x(b) - 0.3), b, 8.9),
                ][::h],
                PLANK,
                uv=[(0, 0)] * 4,
            )
            g.panel(
                [
                    (h * (x(a) - 0.3), a, 6.0),
                    (h * (x(a) + 1.9), a, 6.0),
                    (h * (x(b) + 1.9), b, 6.0),
                    (h * (x(b) - 0.3), b, 6.0),
                ][::-h],
                TAR,
                uv=[(0, 0)] * 4,
            )
        for y in (Y[0], Y[-1]):
            g.box((h * (x(y) + 0.8), y, 7.45), (2.4, 0.35, 2.9), RED)
        if lod == 0:
            for r, (z, _L, out, st_) in enumerate(ROWS):
                for i in range(20):
                    y = -26.5 + 55.0 / 20 * (i + 0.5) + st_ * 0.9
                    if r == 0:
                        g.box((h * (x(y) + 1.74), y, z), (0.14, 0.95, 0.95), "#17110f")
                    else:
                        with g.at(skin(y, z, h)):
                            g.box((0, 0.13, 0), (0.95, 0.12, 0.95), "#17110f")
                            g.box((0, 0.13, 0.60), (1.25, 0.18, 0.18), GOLD if royal else "#6b4529")
            for i in range(19):  # painted band: rosettes and lozenges
                y = -27 + 3.0 * i
                with g.at(T((h * (x(y) + 1.72), y, 7.45)) @ R("Z", h * pi / 2)):
                    pass
            for i in range(17):  # round and oval shields hung on the rail
                y = -25.5 + 3.15 * i
                c = (("#e4b83c", BLUE), ("#f3e6c8", "#6d2a86"), (RED, "#f3e6c8"))[i % 3]
                with g.at(T((h * (x(y) + 2.02), y, 10.0)) @ R("Z", h * pi / 2)):
                    g.box((0, 0, 0), (0.1, 0.1, 0.1), c[0])
                    for rx, yy, cc in (
                        (1.36, 0.02, "#6b4529"),
                        (1.22, 0.07, c[0]),
                        (0.78, 0.11, c[1]),
                        (0.34, 0.16, GOLD),
                    ):
                        _disc(g, 0, 0, rx, rx * 1.12, -yy, cc, 14)
                    _disc(g, 0, 0, 1.36, 1.5, 0.05, "#4a3226", 14)
        elif lod == 1:
            for i in range(9):
                y = -24 + 6 * i
                g.box((h * (x(y) + 1.9), y, 9.9), (0.2, 2.5, 2.5), ("#e4b83c", "#f3e6c8", RED)[i % 3])
    if lod < 2:  # gold lines and rails
        nn = 30 if lod == 0 else 10
        for z, w, c in (
            (9.25, 0.42, GOLD if royal else "#8a5a34"),
            (1.2, 0.30, GOLD if royal else "#caa052"),
            (4.0, 0.22, GOLD if royal else "#caa052"),
        ):
            P = [side(i / nn, z) + V((0.10, 0, 0)) for i in range(nn + 1)]
            [g.beam((h * a.x, a.y, a.z), (h * b.x, b.y, b.z), w, w * 0.8, c) for h in (-1, 1) for a, b in zip(P, P[1:])]
    # bow: ram, stem, eye
    y0 = side(0, 0).y
    g.loft(
        [
            [(0.95 * sx, y0 + 5.0, z) for sx, z in ((-1, -0.9), (1, -0.9), (1, 1.4), (-1, 1.4))],
            [(0.70 * sx, y0 - 2.5, z) for sx, z in ((-1, -0.7), (1, -0.7), (1, 1.2), (-1, 1.2))],
            [(0.42 * sx, y0 - 6.6, z) for sx, z in ((-1, -0.35), (1, -0.35), (1, 0.75), (-1, 0.75))],
        ],
        BRONZE,
    )
    if lod < 2:
        for z in (-0.55, 0.25, 1.05):
            g.box((0, y0 - 5.2, z), (2.3, 3.4, 0.26), BRONZE, 0.05 if lod == 0 else 0)
    stem = [V((0, side(0, z).y + 0.1, side(0, z).z)) for z in (-1, 2, 5, 9)]
    b = stem[-1]
    stem += [
        b + V((0, dy, dz))
        for dy, dz in ((-0.7, 2.6), (-0.3, 5.2), (1.4, 7.2), (3.6, 7.6), (4.8, 6.4), (4.2, 5.2), (3.0, 5.4))
    ]
    if lod == 2:
        stem = stem[::2]
    for i, (a, c) in enumerate(zip(stem, stem[1:])):
        w = 1.15 - 0.07 * i
        g.beam(a, c + (c - a) * 0.12, w, w * 1.1, GOLD if royal or i > 5 else "#6b3f2a", 0.10 if lod == 0 else 0)
    if lod < 2:
        for h in (-1, 1):
            with g.at(skin(-39.4, 6.3, h)):
                k = 1.0
                g.at(Matrix.Identity(4))
                [
                    _disc(g, 0.0, 0, rx, rz, y, c, 22 if lod == 0 else 10, sq)
                    for rx, rz, y, c, sq in (
                        (3.05, 1.85, 0.16, "#1b1416", 0.30),
                        (2.70, 1.52, 0.20, "#fff6e2", 0.32),
                        (1.28, 1.28, 0.24, "#1f6fd0" if not royal else "#0f8f8a", 0),
                        (0.70, 0.70, 0.28, "#0b0a10", 0),
                    )
                ]
                _disc(g, 0.42, 0.45, 0.26, 0.26, 0.32, "#ffffff", 10)
                if lod == 0:
                    [
                        g.beam(
                            (-3.2 + 1.6 * i, 0.2, 1.95 + 0.55 * sin(pi * i / 4)),
                            (-1.6 + 1.6 * i, 0.2, 1.95 + 0.55 * sin(pi * (i + 1) / 4)),
                            0.42,
                            0.2,
                            "#1b1416",
                        )
                        for i in range(4)
                    ]
    # stern: the fan of planks, steering oars, a little house
    a = side(1, TOP)
    nfan = (5, 3, 1)[lod]
    for i in range(nfan):
        x_ = (i - (nfan - 1) / 2) * (0.85 if lod == 0 else 1.2)
        P = [
            V((x_ * 0.6, a.y - 1.2, a.z)),
            V((x_, a.y + 1.6, a.z + 3.6)),
            V((x_ * 1.4, a.y + 1.8, a.z + 7.6)),
            V((x_ * 1.9, a.y - 0.6 - 0.4 * i, a.z + 10.6 + 0.5 * i)),
            V((x_ * 2.2, a.y - 3.8 - 0.6 * i, a.z + 11.6 + 0.7 * i)),
        ]
        for j, (p, r) in enumerate(zip(P, P[1:])):
            g.beam(
                p,
                r + (r - p) * 0.08,
                0.62 if lod < 2 else 2.0,
                0.95 - 0.12 * j,
                (GOLD if royal else (RED, "#caa052", BLUE, "#caa052", RED)[i % 5]) if j else "#6b3f2a",
                0.06 if lod == 0 else 0,
            )
    if lod < 2:
        for h in (-1, 1):
            g.tube((h * 5.0, 36.5, 13.5), (h * 6.8, 42.5, 0.5), 0.26, "#8a5a34", 6 if lod else 8)
            g.beam((h * 6.4, 41.2, 3.2), (h * 7.1, 43.8, -2.4), 0.30, 1.9, GOLD if royal else RED)
        g.box((0, 34, 13.2), (5.4, 6.0, 4.2), "#7a4a2e")
        [
            g.beam(
                (-3.4 + 6.8 * i / 6, 30.4, 15.4 + 1.5 * sin(pi * i / 6)),
                (-3.4 + 6.8 * i / 6, 37.6, 15.8 + 1.5 * sin(pi * i / 6)),
                1.25,
                0.18,
                (RED, "#f3e6c8")[i % 2] if not royal else ("#6d2a86", GOLD)[i % 2],
            )
            for i in range(7)
        ]
    if royal and lod == 0:  # the king's place at the bow: a platform with steps, rail, lions and a carpet
        z = ROYAL[2]
        y1 = ROYAL[1]
        g.box((0, y1, z - 0.6), (10.6, 15.5, 1.2), "#d99a2e", 0.10)
        g.box((0, y1, z + 0.03), (9.6, 14.5, 0.08), "#7d1d2c")
        g.box((0, y1, z + 0.08), (4.4, 14.5, 0.06), "#6d2a86")
        [g.box((e * 2.3, y1, z + 0.10), (0.22, 14.5, 0.06), GOLD) for e in (-1, 1)]
        for y in range(6):
            g.box((0, y1 + 8.3 + 0.95 * y, z - 0.5 - 0.62 * y), (6.0, 1.0, 1.0), "#e0b25a", 0.05)
        for e in (-1, 1):
            for j in range(8):
                y = y1 - 7.3 + 2.0 * j
                g.tube((e * 5.0, y, z), (e * 5.0, y, z + 1.9), 0.20, GOLD, 8, 0.15)
                g.ball((e * 5.0, y, z + 1.0), (0.32, 0.32, 0.42), GOLD, 8)
            g.box((e * 5.0, y1 - 0.2, z + 2.05), (0.5, 15.2, 0.32), "#8a1f30", 0.05)
            g.box((e * 5.32, y1, z - 0.55), (0.16, 15.2, 0.8), "#1f6fae")
            for j in range(9):
                with g.at(T((e * 5.42, y1 - 6.6 + 1.65 * j, z - 0.55)) @ R("Z", e * pi / 2)):
                    [
                        _disc(g, 0, 0, r_, r_, -0.02 * i, c, 10)
                        for i, (r_, c) in enumerate(((0.34, "#f3e6c8"), (0.22, GOLD), (0.10, RED)))
                    ]
        for e in (-1, 1):
            g.box((e * 1.0, y1 - 7.6, z + 1.0), (0.1, 0.1, 0.1), GOLD)
            g.tube((e * 5.0, y1 - 7.5, z), (e * 5.0, y1 - 7.5, z + 3.0), 0.28, GOLD, 10)
            g.ball((e * 5.0, y1 - 7.5, z + 3.3), (0.45, 0.45, 0.45), GOLD, 10)
        for i in range(26):  # carved gold bosses along the wale
            for h in (-1, 1):
                with g.at(skin(-33 + 2.6 * i, 4.9, h)):
                    g.box((0, 0.1, 0.0), (0.12, 0.1, 0.12), GOLD)
    return g


ROYAL = (0.0, -27.5, 14.2)  # the platform in the ship's own space before it is scaled


def rig(lod, kind=0, royal=False, sail=True, part=None):
    """Mast, yard, sail, ropes. part: "low" or "top" gives the mast below or above the breaking point (z 22)."""
    m, c = Mesh(), Mesh()
    H, ym = 50.0, -3.0
    n = (12, 8, 5)[lod]
    stripe, base = CLOTHS[kind] if not royal else ("#6d2a86", GOLD)
    zb, zt, w = 17.5, 43.0, 17.5
    if part != "top":
        m.tube((0, ym, 7), (0, ym, 22), 0.85, "#a8703c", n, 0.75, lod == 0)
        if lod == 0:
            for z in (11, 14, 17):
                m.tube((0, ym, z), (0, ym, z + 0.5), 0.92, "#3a2620", n)
            m.box((0, ym, 8.8), (3.0, 3.0, 1.2), "#6b4529", 0.1)
    if part != "low":
        m.tube((0, ym, 22), (0, ym, H), 0.75, "#a8703c", n, 0.42, lod == 0)
        m.tube((-w - 1.2, ym - 1.0, zt), (0, ym - 1.0, zt), 0.28, "#8f5c30", n, 0.5)
        m.tube((0, ym - 1.0, zt), (w + 1.2, ym - 1.0, zt), 0.5, "#8f5c30", n, 0.28)
        m.ball((0, ym, H + 0.4), (0.8, 0.8, 0.8), GOLD, 8 if lod else 12)
        if lod < 2:
            k = 6
            [
                m.panel(
                    [
                        (0.3 + 1.6 * i, ym + 0.4 * sin(i), H - 0.8 - 0.12 * i),
                        (0.3 + 1.6 * (i + 1), ym + 0.4 * sin(i + 1), H - 0.8 - 0.12 * (i + 1)),
                        (0.3 + 1.6 * (i + 1), ym + 0.4 * sin(i + 1), H - 3.0 + 0.16 * (i + 1)),
                        (0.3 + 1.6 * i, ym + 0.4 * sin(i), H - 3.0 + 0.16 * i),
                    ][::q],
                    stripe,
                    uv=[(0, 0)] * 4,
                )
                for i in range(k)
                for q in (1, -1)
            ]
            for h in (-1, 1):
                for i in range(3 if lod == 0 else 1):
                    m.beam((h * 5.8, ym + 3 + 2.2 * i, 8.8), (0, ym, 41), 0.13, 0.13, "#2a2022")
                m.beam((h * w, ym - 1, zt), (h * 6.5, ym + 14, 9), 0.11, 0.11, "#2a2022")
                m.beam((h * w * 0.98, ym - 3, zb), (h * 6.2, ym + 9, 9), 0.11, 0.11, "#2a2022")
                m.beam((h * w * 0.6, ym - 1, zt), (0, ym, H - 1.5), 0.11, 0.11, "#2a2022")
            m.beam((0, ym, H - 2), (0, -44, 14), 0.14, 0.14, "#2a2022")
            m.beam((0, ym, H - 2), (0, 42, 17), 0.14, 0.14, "#2a2022")
        if sail:
            nx, nz = ((21, 12), (14, 5), (7, 2))[lod]
            bl = 6.4
            P = lambda a, b: V(
                (
                    (w * (0.96 + 0.04 * b)) * (2 * a - 1),
                    ym - 1.2 - bl * sin(pi * min(1, 0.08 + 0.92 * b) ** 0.85) * (1 - 0.62 * (2 * a - 1) ** 2),
                    zb + (zt - zb) * b + 1.6 * (1 - b) * (1 - (2 * a - 1) ** 2),
                )
            )
            for X in range(nx):
                for Z in range(nz):
                    c.panel(
                        [
                            P(X / nx, Z / nz),
                            P((X + 1) / nx, Z / nz),
                            P((X + 1) / nx, (Z + 1) / nz),
                            P(X / nx, (Z + 1) / nz),
                        ],
                        stripe if X * 7 // nx % 2 == 0 else base,
                        uv=[(0, 0)] * 4,
                    )
            if lod < 2:
                if lod == 0:
                    for a in [i / 20 for i in range(20)]:
                        m.beam(P(a, 0.02) + V((0, -0.06, 0)), P(a + 0.05, 0.02) + V((0, -0.06, 0)), 0.3, 0.2, "#c9a66b")
                q = lambda u, v, off: P(0.5 + u / (2 * w), (v - zb) / (zt - zb)) + V((0, off, 0))
                cx = 31.5  # a gold sun with wings on both faces
                for off in (-0.22, 0.22):
                    nn = 20 if lod == 0 else 10
                    for r, e, col in (
                        (3.5, 1, "#8a1f30" if royal else GOLD),
                        (2.7, 1.3, "#ffd76a" if not royal else "#f3e6c8"),
                    ):
                        c.panel(
                            [q(r * cos(i * tau / nn), cx + r * sin(i * tau / nn), off * e) for i in range(nn)],
                            col,
                            uv=[(0, 0)] * nn,
                        )
                    for h in (-1, 1):
                        for j in range(3):
                            c.panel(
                                [
                                    q(h * 3.4, cx + 0.9 - 1.0 * j, off),
                                    q(h * (10.5 - 1.9 * j), cx + 1.5 - 1.2 * j, off),
                                    q(h * (10.0 - 1.9 * j), cx + 0.55 - 1.2 * j, off),
                                    q(h * 3.4, cx + 0.05 - 1.0 * j, off),
                                ],
                                ("#ffd76a", GOLD, "#d99a2e")[j] if not royal else ("#8a1f30", "#a32530", "#7d1d2c")[j],
                                uv=[(0, 0)] * 4,
                            )
        elif lod < 2:  # furled: a long roll of cloth tied to the yard
            n_ = 22
            for i in range(n_):
                u = 2 * (i + 0.5) / n_ - 1
                m.ball(
                    (u * w * 0.94, ym - 1.5, zt - 1.35 - 0.7 * (1 - u * u)),
                    (w / n_ * 1.25, 0.95 + 0.45 * (1 - u * u), 1.05 + 0.75 * (1 - u * u)),
                    stripe if i % 4 < 2 else base,
                    10 if lod == 0 else 6,
                )
            for i in range(0, n_ + 1, 2):
                u = 2 * i / n_ - 1
                if lod == 0:
                    m.tube(
                        (u * w * 0.94, ym - 1.4, zt - 3.4 - 1.0 * (1 - u * u)),
                        (u * w * 0.94, ym - 1.4, zt + 0.6),
                        0.16,
                        "#2a2022",
                        6,
                    )
    return m, c


def _sailcloth():
    m = bpy.data.materials.get("Fleet sails")
    if m:
        return m
    m = material().copy()
    m.name = "Fleet sails"
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.9
    N = Net(nt)
    src = b.inputs["Base Color"].links[0].from_socket
    p = N.n("TexCoord").outputs["Object"]
    nt.links.new(
        N.mix(
            1.0,
            src,
            N.mix(N.step(N.noise(p, 0.5, 4, 0.6), 0.3, 0.7), (0.80, 0.78, 0.76), (1.08, 1.07, 1.05)),
            "MULTIPLY",
        ),
        b.inputs["Base Color"],
    )
    t = N.n("BsdfTranslucent")
    nt.links.new(b.inputs["Base Color"].links[0].from_socket, t.inputs[0])
    mx = N.n("MixShader")
    mx.inputs[0].default_value = 0.42
    nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(t.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], nt.nodes["Material Output"].inputs[0])
    return m


def _timber(royal=False):
    name = "Fleet gold" if royal else "Fleet timber"
    m = bpy.data.materials.get(name)
    if m:
        return m
    m = material().copy()
    m.name = name
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    N = Net(nt)
    src = b.inputs["Base Color"].links[0].from_socket
    p = N.n("TexCoord").outputs["Object"]
    a = N.noise(N.v("MULTIPLY", p, (1.6, 0.22, 2.4)), 1.0, 5, 0.62, 0.6)
    nt.links.new(
        N.mix(
            1.0,
            src,
            N.mix(
                N.step(a, 0.3, 0.72),
                (0.70, 0.68, 0.66) if not royal else (0.94, 0.90, 0.84),
                (1.12, 1.10, 1.06) if not royal else (1.32, 1.24, 1.12),
            ),
            "MULTIPLY",
        ),
        b.inputs["Base Color"],
    )
    b.inputs["Roughness"].default_value = 0.30 if royal else 0.7
    if royal:
        s_ = N.n("SeparateColor")
        nt.links.new(src, s_.inputs[0])
        N.put(
            b.inputs["Metallic"],
            N.m("MULTIPLY", N.step(N.m("SUBTRACT", s_.outputs[0], s_.outputs[2]), 0.35, 0.6), 0.42),
        )
    bp = N.n("Bump")
    bp.inputs["Strength"].default_value = 0.3
    bp.inputs["Distance"].default_value = 0.05
    nt.links.new(a, bp.inputs["Height"])
    nt.links.new(bp.outputs[0], b.inputs["Normal"])
    return m


STROKE = 32  # frames for one stroke of the oars


def _made(name, make, mat=None):
    if name in bpy.data.meshes:
        return bpy.data.meshes[name]
    o = make().finish(name, None, mat)
    me = o.data
    me.name = name
    bpy.data.objects.remove(o)
    return me


def ship(s, at, yaw=0, kind=0, royal=False, rowing=True, sail=True, speed=0.0, k=1.0, bob=1.0, seed=0):
    """at: (x, y). She floats on s.water and moves speed studs a frame ahead."""
    K = k * (1.34 if royal else 1.0)
    tag = "royal" if royal else f"{kind}"
    root = empty("Trireme " + tag, (*at, SEA), yaw)
    root.scale = (K,) * 3
    q = random.Random(seed + 3)
    parts = {}
    o = object_in("Hull", _made("Trireme hull " + tag, lambda: hull(0, royal, kind), _timber(royal)))
    o.parent = root
    parts["hull"] = o
    foot = empty("Mast foot", (0, -3, 8.6), 0, root)
    top = empty("Mast break", (0, 0, 13.4), 0, foot)
    parts["mast"], parts["top"] = foot, top
    for part, dad, z in (("low", foot, -8.6), ("top", top, -22.0)):
        for i, nm in enumerate(("spars", "sail")):
            if i and (part == "low" or not sail):
                continue
            o = object_in(
                f"Trireme {nm}",
                _made(
                    f"Trireme {nm} {part} {tag}{'' if sail else ' bare'}",
                    lambda: rig(0, kind, royal, sail, part)[i],
                    _sailcloth() if i else _timber(),
                ),
            )
            o.parent = dad
            o.location = (0, 3, z)

    def one(p):
        g = Mesh()
        oars(g, p / STROKE, 0)
        return g

    if rowing:
        o = loop("Oars " + root.name, one, STROKE, [(0, 0, 0, 0, q.randrange(STROKE))])
    else:
        o = object_in("Oars at rest", _made("Oars at rest", lambda: one(STROKE * 3 // 4), _timber()))
    o.parent = root
    parts["oars"] = o
    W = s.water
    d = V((sin(yaw), -cos(yaw)))
    out = {}
    for f in range(1, s.n + 4, 3):
        x, y = at[0] + d.x * speed * f, at[1] + d.y * speed * f
        zs = [W.z(x + d.x * e, y + d.y * e, f) for e in (-26 * K, 0, 26 * K)]
        w = V((-d.y, d.x))
        r = (W.z(x + w.x * 7, y + w.y * 7, f) - W.z(x - w.x * 7, y - w.y * 7, f)) / 14
        loc = (x, y, SEA + bob * (sum(zs) / 3 - SEA) * 0.9)
        rot = (-bob * 0.8 * atan2(zs[2] - zs[0], 52 * K), bob * (0.55 * r + 0.02 * sin(f * 0.05 + seed)), yaw)
        key(root, f, location=loc, rotation_euler=rot)
        out[f] = (loc, rot)
    linear(root)
    root["bow"] = L2 * K
    s.__dict__.setdefault("ships", {})[root.name] = parts

    class Ship:  # the object plus its parts
        obj = root
        throne = ROYAL
        hulls = (root, L2 * 0.98, 6.4, 0.0)

        def __getattr__(me, n):
            return getattr(root, n)

        def stand(me, x, y, f=1):
            loc, rot = out.get(f, out[1])
            return Matrix.LocRotScale(V(loc), Euler(rot), V((K,) * 3)) @ V((x, y, ROYAL[2] + 0.1))

    r = Ship()
    r.parts = parts
    r.K = K
    r.yaw = yaw
    return r


# ---------------------------------------------------------------- the thousand
def _swarm(col, period, variants, speed, W, roll, sink):
    """Geometry nodes: every point is a ship. It moves ahead, rides the waves, rows, and (sink) heels over and goes under at its own moment."""
    g = bpy.data.node_groups.new("Swarm • " + col.name, "GeometryNodeTree")
    g.interface.new_socket(name="In", in_out="INPUT", socket_type="NodeSocketGeometry")
    g.interface.new_socket(name="Out", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = Net(g)
    new = g.nodes.new
    L = g.links.new

    def at(k):
        a = new("GeometryNodeInputNamedAttribute")
        a.data_type = "FLOAT"
        a.inputs[0].default_value = k
        return a.outputs[0]

    a, z = new("NodeGroupInput"), new("NodeGroupOutput")
    t = new("GeometryNodeInputSceneTime").outputs["Frame"]
    p = new("GeometryNodeInputPosition").outputs[0]
    yaw, ph = at("yaw"), at("phase")
    go = N.m("MULTIPLY", t, speed)
    mv = N.n("CombineXYZ")
    N.put(mv.inputs[0], N.m("MULTIPLY", N.m("SINE", yaw), go))
    N.put(mv.inputs[1], N.m("MULTIPLY", N.m("COSINE", yaw), N.m("MULTIPLY", go, -1.0)))
    q = N.v("ADD", p, mv.outputs[0])
    lift = slope = heel = 0.0
    for kx, ky, amp, pp, om, _, _ in W.w[:4]:
        th = N.m("ADD", N.v("DOT_PRODUCT", q, (kx, ky, 0), out=1), N.m("SUBTRACT", pp, N.m("MULTIPLY", t, om)))
        lift = N.m("ADD", lift, N.m("MULTIPLY", N.m("SINE", th), amp * W.amp))
        slope = N.m("ADD", slope, N.m("MULTIPLY", N.m("COSINE", th), amp * W.amp * hypot(kx, ky)))
    pitch = N.m("MULTIPLY", slope, 0.7 * roll)
    heel = N.m(
        "ADD",
        N.m("MULTIPLY", slope, 0.5 * roll),
        N.m("MULTIPLY", N.m("SINE", N.m("ADD", N.m("MULTIPLY", t, 0.05), N.m("MULTIPLY", ph, 0.7))), 0.03 * roll),
    )
    if sink:
        u = N.step(N.m("SUBTRACT", t, at("sink")), 0.0, 42.0)
        w = N.step(N.m("SUBTRACT", t, at("sink")), 12.0, 56.0)
        heel = N.m("ADD", heel, N.m("MULTIPLY", N.m("MULTIPLY", u, 1.45), at("side")))
        pitch = N.m("ADD", pitch, N.m("MULTIPLY", N.m("MULTIPLY", w, 0.75), at("tip")))
        lift = N.m("SUBTRACT", lift, N.m("MULTIPLY", w, 46.0))
    up = N.n("CombineXYZ")
    N.put(up.inputs[2], lift)
    sp = new("GeometryNodeSetPosition")
    L(a.outputs[0], sp.inputs[0])
    L(N.v("ADD", mv.outputs[0], up.outputs[0]), sp.inputs["Offset"])
    r = N.n("CombineXYZ")
    N.put(r.inputs[0], pitch)
    N.put(r.inputs[1], heel)
    L(yaw, r.inputs[2])
    c = new("GeometryNodeCollectionInfo")
    c.inputs["Collection"].default_value = col
    c.inputs["Separate Children"].default_value = c.inputs["Reset Children"].default_value = True
    i = new("GeometryNodeInstanceOnPoints")
    i.inputs["Pick Instance"].default_value = True
    L(sp.outputs[0], i.inputs["Points"])
    L(c.outputs[0], i.inputs["Instance"])
    L(r.outputs[0], i.inputs["Rotation"])
    L(at("size"), i.inputs["Scale"])
    frame = N.m("FLOORED_MODULO", N.m("FLOOR", N.m("ADD", N.m("DIVIDE", t, STROKE / period), ph)), float(period))
    L(N.m("ADD", N.m("ADD", N.m("MULTIPLY", at("pick"), float(period)), frame), 0.01), i.inputs["Instance Index"])
    L(i.outputs[0], z.inputs[0])
    return g


def fleet(
    s,
    n=1000,
    box=(120, 2900, -1300, 1100),
    yaw=-pi / 2,
    speed=0.10,
    sink=None,
    calm=1.0,
    seed=2,
    gap=(74, 128),
    eyes=None,
    skip=lambda x, y: False,
    sail=True,
    mid=420.0,
):
    """yaw: the way they sail (-pi/2 = towards the road). mid: closer than this to a camera a ship has all its oars."""
    q = random.Random(seed)
    W = s.water
    eyes = eyes or [m[1] for m in s.marks] or [(0, 0, 0)]
    pts = {1: [], 2: []}
    x0, x1, y0, y1 = box
    d = V((sin(yaw), -cos(yaw)))
    w = V((d.y, -d.x))
    C_ = V(((x0 + x1) / 2, (y0 + y1) / 2))
    R_ = hypot(x1 - x0, y1 - y0) / 2
    cand = []
    i = -int(R_ // gap[0]) - 1
    while i * gap[0] < R_:
        j = -int(R_ // gap[1]) - 1
        while j * gap[1] < R_:
            p = (
                C_
                + w * (i + q.uniform(-0.26, 0.26)) * gap[0]
                + d * (j + (0.5 if i % 2 else 0) + q.uniform(-0.25, 0.25)) * gap[1]
            )
            j += 1
            if (
                x0 < p.x < x1
                and y0 < p.y < y1
                and coast(p.x, p.y) > 62
                and coast(p.x + d.x * 60, p.y + d.y * 60) > 22
                and not skip(p.x, p.y)
            ):
                cand.append((min(hypot(p.x - e[0], p.y - e[1]) for e in eyes), p.x, p.y))
        i += 1
    cand.sort()
    cand = cand[:n]
    for r, x, y in cand:
        pts[1 if r < mid else 2].append((x, y, r))
    for lod, P in pts.items():
        if not P:
            continue
        period = {1: 16, 2: 8}[lod]
        col = bpy.data.collections.new(f"Fleet {lod}")
        for kind in range(4):
            H, (m, c) = hull(lod, False, kind), rig(lod, kind, False, sail)
            for f in range(period):
                g = Mesh()
                oars(g, f / period, lod)
                for part in (H, m):
                    b = len(g.v)
                    g.v += part.v
                    g.f += [tuple(i + b for i in q_) for q_ in part.f]
                    g.col += part.col
                    g.uv += part.uv
                    g.smooth += part.smooth
                b, nf = len(g.v), len(g.f)
                g.v += c.v
                g.f += [tuple(i + b for i in q_) for q_ in c.f]
                g.col += c.col
                g.uv += c.uv
                g.smooth += c.smooth
                o = g.finish(f"Fleet {lod} {kind} {f:02d}", col, _timber())
                o.data.materials.append(_sailcloth())
                o.data.polygons.foreach_set("material_index", [0] * nf + [1] * len(c.f))
        me = bpy.data.meshes.new(f"Fleet {lod}")
        me.from_pydata([(x, y, SEA) for x, y, _ in P], [], [])
        A = dict(
            yaw=[yaw + q.uniform(-0.10, 0.10) for _ in P],
            phase=[q.uniform(0, period) for _ in P],
            pick=[q.randrange(4) for _ in P],
            size=[q.uniform(0.92, 1.12) for _ in P],
            dye=[q.uniform(-0.1, 0.1) for _ in P],
        )
        if sink:
            A["sink"] = [q.uniform(sink[0], max(sink[0], sink[1] - 40)) if q.random() < 0.94 else 9999 for _ in P]
            A["side"] = [q.choice((-1, 1)) * q.uniform(0.7, 1.1) for _ in P]
            A["tip"] = [q.choice((-1, 1)) * q.uniform(0.4, 1.0) for _ in P]
        for k_, v in A.items():
            me.attributes.new(k_, "FLOAT", "POINT").data.foreach_set("value", [float(x) for x in v])
        o = object_in(f"Fleet {lod}", me)
        o.modifiers.new("Swarm", "NODES").node_group = _swarm(col, period, 4, speed, W, calm, sink)
        o.visible_shadow = lod == 1
    print("SHIPS", len(pts[1]), len(pts[2]), flush=True)
    return pts


# ---------------------------------------------------------------- the storm
def break_up(s, root, f0, length=44, side=1, delay=8, deep=1.0):
    """root: what ship() gave back. The mast snaps at f0, from f0 + delay she heels over and goes down, stern last."""
    top, _foot, o = root.parts["top"], root.parts["mast"], root.obj
    ease_ = lambda u: u * u * (3 - 2 * u)
    for f in range(max(1, f0), s.n + 1, 2):
        u = min(1, max(0, (f - f0) / 13))
        key(
            top,
            f,
            rotation_euler=(0.35 * u * u, side * 1.75 * u**2.0, 0.3 * u),
            location=(side * 0.6 * u, 0, 13.4 - 0.5 * u),
        )
    if f0 > 1:
        key(top, 1, rotation_euler=(0, 0, 0), location=(0, 0, 13.4))
        key(top, f0, rotation_euler=(0, 0, 0), location=(0, 0, 13.4))
    base = {}
    for f in range(max(1, f0 + delay), s.n + 4, 3):
        s.s.frame_set(min(s.n, f))
        base[f] = (o.location.copy(), o.rotation_euler.copy())
    for f, (p, r) in base.items():
        u = ease_(min(1, max(0, (f - f0 - delay) / length)))
        v = ease_(min(1, max(0, (f - f0 - delay - length * 0.25) / (length * 0.9))))
        key(
            o,
            f,
            location=p + V((0, 0, -deep * 44 * v * root.K)),
            rotation_euler=(r.x + 0.62 * v, r.y + side * 1.25 * u, r.z + 0.12 * u),
        )
    linear(o)
    s.s.frame_set(1)


def lightning(s, frames, at=None, to=None, power=16.0, bolt=True, seed=1):
    """frames: when it flashes. at=(x, y) where the bolt comes down (default: far out at sea in the picture)."""
    q = random.Random(seed)
    m = s.glow_mat("Mote bolt", (0.78, 1.0, 0.92), 14)
    lamp = bpy.data.lights.new("Flash", "SUN")
    lamp.color = (0.78, 1.0, 0.93)
    lamp.use_shadow = True
    lamp.angle = 0.02
    o = object_in("Flash", lamp)
    aim(o, (-0.55, 0.35, -0.75) if not at else tuple(V((-at[0], -at[1], -900)).normalized()))
    lamp.energy = 0
    lamp.keyframe_insert("energy", frame=1)
    for f in frames:
        for df, e in ((-1, 0), (0, 1.0), (1, 0.25), (2, 0.8), (3, 0.3), (6, 0)):
            if f + df >= 1:
                lamp.energy = power * e
                lamp.keyframe_insert("energy", frame=f + df)
        if not bolt:
            continue
        x, y = at if at else (q.uniform(500, 1500), q.uniform(-700, 700))
        g = Mesh()
        k = 0.0011 * hypot(x - s.marks[0][1][0], y - s.marks[0][1][1]) if s.marks else 1.0

        def branch(p, end, w, depth):
            n = 13 if depth == 0 else 6
            for i in range(n):
                r = (
                    p
                    + (end - p) * (1 / (n - i))
                    + V((q.uniform(-1, 1), q.uniform(-1, 1), q.uniform(-0.4, 0.4))) * (end - p).length * 0.055
                )
                r = end if i == n - 1 else r
                g.beam(p, r, w, w, "#ffffff")
                if depth < 2 and q.random() < 0.42:
                    branch(
                        r,
                        r + V((q.uniform(-1, 1) * 150, q.uniform(-1, 1) * 150, -q.uniform(60, 200))),
                        w * 0.5,
                        depth + 1,
                    )
                p = r
                w *= 0.95

        branch(V((x + q.uniform(-160, 160), y + q.uniform(-160, 160), 760)), V((x, y, SEA)), 5.5 * k + 1.2, 0)
        b = g.finish("Bolt", None, m)
        b.visible_shadow = False
        s.only(b, max(1, f), f + 2)
    return o


def anchored(s, royal=True, **kw):
    """The king's ship where he can look down on Napoleon's table: off the shore, bow towards the rise."""
    return ship(s, (146, -156), yaw=-pi / 2 + 0.16, royal=royal, rowing=False, sail=False, **kw)
