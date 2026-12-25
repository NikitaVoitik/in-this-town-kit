"""Marengo, the evening of 14 June 1800: wheat, smoke, a burning village. Three shots for one memory.

plain(s, mood)              the land: flat for y < 50, then a long slope that carries the white army. North = the Austrians, south = the French
AU(s, X, Y, yaw, mode)      a Herd of white Austrians with yellow standards         RID(s, X, Y, yaw)      French cuirassiers at the gallop
flee(kind), fall(h, i, f)   French soldiers who run, and who go down                village(s, places)     stone houses on fire"""

import random
from math import cos, pi, sin, tau

from mathutils import Vector as V
from mathutils import noise

from engine.anim import object_in
from engine.mesh import Mesh, mesh_of
from films.spartans.stage.common import N_
from library.armies import soldiers
from library.armies.herd import Herd
from library.armies.palette import ARMIES, SKINS
from library.effects import fire
from library.nature import fields

_RGB = lambda h: tuple(int(h[i : i + 2], 16) / 255 for i in (1, 3, 5))
_MAP = [
    (_RGB(a), _RGB(b))
    for a, b in (("#1956c9", "#f3f0e6"), ("#102762", "#a8242c"), ("#eb283a", "#b8202c"), ("#fff7dc", "#ece6d6"))
]


def _u(corner):
    return int(corner[0] * 8), int((1 - corner[1]) * 8)


def whites(g, flag=False):
    """The French soldier in an Austrian coat: white, red collar, black belts, a yellow standard with a black eagle's shadow."""
    k = 0
    cells = []
    for f in g.f:
        n = len(f)
        uv = g.uv[k]
        col, row = _u(uv)
        if abs(uv[0] - 0.5) < 1e-6 and abs(uv[1] - 0.0625) < 1e-6:
            c = g.col[k][:3]
            for a, b in _MAP:
                if max(abs(p - q) for p, q in zip(a, c)) < 0.02:
                    g.col[k : k + n] = [(*b, 1.0)] * n
                    break
        elif col in (0, 1, 5):
            g.uv[k : k + n] = [(0.5, 0.0625)] * n
            g.col[k : k + n] = [(*_RGB("#f3f0e6" if col != 5 else "#b8202c"), 1.0)] * n
        elif col == 2:
            U = [((q[0] * 8) % 1, (q[1] * 8) % 1) for q in g.uv[k : k + n]]
            _cu, _cv = sum(q[0] for q in U) / n, sum(q[1] for q in U) / n
            if n == 4:
                cells.append(([g.v[i] for i in f], U))
            g.uv[k : k + n] = [(0.5, 0.0625)] * n
            g.col[k : k + n] = [(*_RGB("#f2bd1e"), 1.0)] * n
        k += n
    k = 0
    for f in g.f:  # the hat: white felt, yellow plume, so that nobody takes them for the French
        n = len(f)
        P = [g.v[i] for i in f]
        z = sum(p[2] for p in P) / n
        if (
            z > 5.02
            and max(abs(p[0]) for p in P) < 1.0
            and max(abs(p[1]) for p in P) < 1.3
            and abs(g.uv[k][0] - 0.5) < 1e-6
        ):
            c = g.col[k][:3]
            lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
            if lum < 0.24:
                g.col[k : k + n] = [(*_RGB("#efe8d4"), 1.0)] * n
            elif c[0] > 0.6 and c[1] < 0.35:
                g.col[k : k + n] = [(*_RGB("#f2bd1e"), 1.0)] * n
        k += n
    if flag:
        eagle(g, cells)
    return g


def _bird(u, v):
    """The black eagle with two heads, u and v 0..1 over the cloth."""
    x, y = abs(u - 0.5) * 1.62, 0.5 - v
    b = (x / 0.085) ** 2 + ((y + 0.02) / 0.22) ** 2 < 1
    head = (
        (x - 0.085) ** 2 + (y - 0.27) ** 2 < 0.058**2
        or 0.10 < x < 0.19
        and abs(y - 0.265) < 0.022
        or 0.03 < x < 0.10
        and 0.12 < y < 0.27
    )
    wing = (
        0.05 < x < 0.46
        and y < 0.36 - 1.5 * max(0, 0.30 - x) * 0.5 - 2.2 * max(0, x - 0.40)
        and y > -0.20 + 0.62 * abs(x - 0.16) + 0.07 * ((x * 13) % 1)
    )
    tail = -0.40 < y < -0.18 and x < 0.03 + 0.42 * (-0.18 - y)
    leg = 0.08 < x < 0.17 and abs(y + 0.16 + (x - 0.08) * 0.9) < 0.025
    return b or head or wing or tail or leg


def eagle(g, cells, nu=3, nv=6):
    for P, U in cells:
        us = [q[0] for q in U]
        vs = [q[1] for q in U]
        u0, u1, v0, v1 = min(us), max(us), min(vs), max(vs)

        def at(u, v):
            a = lambda s_, t_: next(p for p, q in zip(P, U) if abs(q[0] - s_) < 1e-6 and abs(q[1] - t_) < 1e-6)
            A, B, C, D = a(u0, v0), a(u1, v0), a(u0, v1), a(u1, v1)
            return V(A).lerp(V(B), u).lerp(V(C).lerp(V(D), u), v)

        N = (at(1, 0) - at(0, 0)).cross(at(0, 1) - at(0, 0)).normalized() * 0.035
        for i in range(nu):
            for j in range(nv):
                if _bird(u0 + (i + 0.5) / nu * (u1 - u0), 1 - (v0 + (j + 0.5) / nv * (v1 - v0))):
                    q = [
                        at(i / nu, j / nv),
                        at((i + 1) / nu, j / nv),
                        at((i + 1) / nu, (j + 1) / nv),
                        at(i / nu, (j + 1) / nv),
                    ]
                    g.panel([tuple(p + N) for p in q], "#16110f")
                    g.panel([tuple(p - N) for p in q[::-1]], "#16110f")


def flee(kind, hero, ph):
    """A French soldier who runs for his life: bent, no musket. kind: hat (one hand holds the hat), bare (no hat), panic (both hands over his head)."""
    skin = SKINS[ARMIES.index("French")]
    w = cos(ph * tau)

    def pump(h):
        a = h * w
        return (h * 1.45, -0.45 - 0.72 * a, 0.98 + 0.36 * a)

    r, l = {
        "hat": ((-0.72, -0.40, 3.05), pump(1)),
        "bare": (pump(-1), pump(1)),
        "panic": ((-0.95, -0.55 - 0.15 * w, 3.15), (0.95, -0.55 + 0.15 * w, 3.15)),
    }[kind]

    def hat(g, a, hero_, writing=False):
        if kind == "hat":
            soldiers.helmet(g, a, hero_)
        else:
            g.box((0, 0.06, 0.50), (1.27, 1.24, 0.34), "#3b2530", 0.14 if hero_ else 0, 3)
            g.box((0, -0.52, 0.43), (1.05, 0.22, 0.22), "#3b2530", 0.08 if hero_ else 0)
        if hero_:  # the scared face
            g.box((0, -0.585, -0.05), (1.02, 0.05, 0.92), skin, 0.02)
            for h in (-1, 1):
                g.ball((h * 0.25, -0.61, 0.07), (0.155, 0.03, 0.19), "#ffffff", 14)
                g.ball((h * 0.24, -0.635, 0.05), (0.062, 0.02, 0.078), "#1b2440", 10)
                g.beam((h * 0.40, -0.62, 0.27), (h * 0.13, -0.62, 0.36), 0.07, 0.03, "#3b2530")
            g.ball((0, -0.612, -0.31), (0.115, 0.025, 0.15), "#4a1016", 14)

    pole = lambda h, H: (h * 1.1, 0.5, -0.5) if H[2] < 2 else (h * 1.6, -0.2, 0)
    stance = soldiers.Stance(
        soldiers.arms_to("French", r, l, pole, elbows=False, padded=False),
        hat,
        lean=0.46 + 0.06 * sin(ph * tau * 2),
        twist=0.10 * sin(ph * tau),
        nod=-0.42,
        look=0.10 * sin(ph * tau),
    )
    return soldiers.soldier("French", hero, ph, "charge", stance=stance)


def fall(h, i, f, v, side=0.0):
    """Man i goes down at frame f and lies there."""
    T = next(j for j in range(1, 300) if v[2] * j - 0.045 * j * j / 2 < -0.5)
    h.fling(i, f, v, spin=(-pi / 2 / T, side / T), floor=-0.5)


def dropped(s, n, box, keep, seed=3):
    """Muskets, shakos and drums on the ground."""
    r = random.Random(seed)
    g = Mesh()
    g.beam((0, -2.1, 0), (0, 0.3, 0), 0.20, 0.26, "#7a4a28", 0.03)
    g.beam((0, -2.7, -0.08), (0, -1.9, -0.03), 0.22, 0.50, "#7a4a28", 0.04)
    g.tube((0, 0.2, 0.05), (0, 2.6, 0.05), 0.075, "#b9c0cc", 8)
    g.tube((0, 2.6, 0.10), (0, 3.7, 0.10), 0.035, "#dfe5ee", 6)
    mus = mesh_of(g, "Musket dropped")
    g = Mesh()
    g.turned([(0, 0.02), (0, 0.56), (0.12, 0.58), (0.98, 0.74), (1.02, 0.02)], "#1c1e36", 20)
    g.turned([(0.90, 0.745), (1.0, 0.765)], "#f0b43c", 20, True, False)
    g.ball((0, -0.62, 1.15), (0.17, 0.17, 0.22), "#e3202f", 10)
    hat = mesh_of(g, "Shako dropped")
    g = Mesh()
    g.turned([(0, 0.02), (0, 0.82), (0.14, 0.82)], "#d8342c", 24, True, False)
    g.turned([(0.14, 0.78), (1.02, 0.78)], "#2b59b8", 24, True, False)
    g.turned([(1.02, 0.82), (1.16, 0.82), (1.18, 0.02)], "#d8342c", 24, True, False)
    g.turned([(1.165, 0.76), (1.20, 0.02)], "#efe6d0", 24, True, False)
    drum = mesh_of(g, "Drum dropped")
    k = 0
    while k < n:
        x, y = r.uniform(*box[:2]), r.uniform(*box[2:])
        if any(a < x < b and c < y < d for a, b, c, d in keep):
            continue
        o = object_in("Left behind", (mus, hat, mus, hat, mus, drum)[k % 6])
        z = s.z(x, y)
        o.location = (x, y, z + (0.14, 0.55, 0.14, 0.62, 0.14, 0.74)[k % 6])
        o.rotation_euler = (
            (0, 0, r.uniform(0, tau)) if k % 2 == 0 else (pi / 2 * 0.96, r.uniform(-0.2, 0.2), r.uniform(0, tau))
        )
        k += 1


soldiers.enlist(
    "Austrian", lambda army, hero, ph, mode, flag, slope: whites(soldiers.soldier("French", hero, ph, mode, flag), flag)
)
soldiers.enlist("French flee", lambda army, hero, ph, *_: flee(army.split()[-1], hero, ph))


def AU(s, X, Y, yaw=None, mode=None, **k):
    return Herd(s, "Austrian", X, Y, yaw, mode, **k)


def RID(s, X, Y, yaw=N_, coat="dark", **k):
    return Herd(s, "Cuirassier " + coat, X, Y, yaw, "gallop", **k)


def burnt(x, y):
    """The same field after a day of battle: trampled, brown, scorched."""
    n, f = noise.noise(V((x * 0.03, y * 0.03, 9))), noise.noise(V((x * 0.12, y * 0.12, 4)))
    c = fields.paint_wheat(x, y)
    b = fields.DIRT.lerp(fields.STUBBLE, max(0, min(1, 0.30 + 0.5 * n))) * 0.92
    k = max(0, min(1, (f + 0.5 * n - 0.22) / 0.18))
    return c.lerp(b, 0.90).lerp(V((0.055, 0.042, 0.036)), 0.72 * k)


fields.PAINT["wheat"] = burnt


def plain(s, mood="powder", trees=1.0, **look):
    s.use_look(mood, **look)
    fields.land(s, "wheat", trees)
    s.cam.data.clip_start = 0.08
    return s


def village(s, places, k=1.35, smoke=True, seed=2):
    P = []
    for i, (x, y, a, j) in enumerate(places):
        nm, b = fire.stone(j)[:2]
        o = fire.put(nm, b, (x, y, s.z(x, y) - 0.3), a, 0.92)
        o.data = fire.charred(o.data, 0.55)
        fire.blaze(s, o, i, a, None, k, seed=i + seed)
        fire.firelight(s, (x - 11 * sin(a) * -1, y - 11 * cos(a), s.z(x, y) + 9), 26000, seed=i)
        P.append((x, y + 9, s.z(x, y) + 26))
    if smoke:
        fire.smoke(s, P, 13, 0.60, (0.10, 0.08, 0.08), 0.62, (0.30, 0.02), 80, 6, grow=2.0)
