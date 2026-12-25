"""The gap on the secret path: two cliffs, four men wide.

G = Gap(s)               G.P(ahead, left, up) a place on the path, ahead = the way the Persians go; the Spartans' shields stand at ahead 8.
                         G.at(d, left) follows the bends, G.go and G.face are the two directions
cliffs(s, G)             the rock on both sides
block(s, G, ranks=12)    the fifty in the gap
persians(s, G, ...)      the army on the path behind Xerxes, with torches
spot(s, name, at, to, f) a lamp that goes on at frame f"""

import random
from math import atan2, hypot, pi

import bpy
import numpy as np
from mathutils import Vector as V

from engine.anim import aim, key, linear, object_in
from films.spartans.stage import road
from films.spartans.stage.ground import ground
from films.spartans.stage.xerxes import on_path
from library.armies.herd import Herd

D0 = 500.0


class Gap:
    def __init__(g, d0=D0):
        g.d0 = d0
        p, q = on_path(d0), on_path(d0 + 9)
        g.o = V((p[0], p[1], 0))
        g.d = V((q[0] - p[0], q[1] - p[1], 0)).normalized()
        g.l = V((-g.d.y, g.d.x, 0))
        g.go = atan2(g.d.x, -g.d.y)
        g.face = atan2(-g.d.x, g.d.y)
        g.x, g.y = p[0], p[1]

    def P(g, a, b=0, c=0):
        v = g.o + g.d * a + g.l * b
        return V((v.x, v.y, ground(v.x, v.y) + c))

    def at(g, a, b=0):
        """x, y, yaw of the march at a studs past the zero point, along the bends"""
        p, u = on_path(g.d0 + a), on_path(g.d0 + a + 6) - on_path(g.d0 + a - 6)
        n = hypot(u[0], u[1])
        u = u / n
        return p[0] - u[1] * b, p[1] + u[0] * b, atan2(u[0], -u[1])

    def grid(g, A, B):
        """arrays in, arrays out"""
        q = np.array([[*on_path(g.d0 + a), 0] for a in np.arange(-460, 75, 1.0)])
        k = np.arange(-460, 75, 1.0)
        A = np.asarray(A, float)
        x, y = np.interp(A, k, q[:, 0]), np.interp(A, k, q[:, 1])
        ux, uy = (
            np.interp(A + 6, k, q[:, 0]) - np.interp(A - 6, k, q[:, 0]),
            np.interp(A + 6, k, q[:, 1]) - np.interp(A - 6, k, q[:, 1]),
        )
        n = np.hypot(ux, uy)
        ux, uy = ux / n, uy / n
        return x - uy * B, y + ux * B, np.arctan2(ux, -uy)


def cliffs(s, G, tall=1.0, HALF=4.4):
    M = [road.boulder(i) for i in range(5)]
    r = random.Random(5)
    #        ahead, side, size along, size across, height
    B = [
        (9, 1, 17, 15, 27),
        (23, 1, 18, 17, 31),
        (37, 1, 17, 15, 24),
        (-3, 1, 11, 12, 15),
        (16, 1, 26, 24, 40, 17),
        (34, 1, 26, 24, 34, 18),
        (9, -1, 16, 15, 30),
        (22, -1, 18, 16, 26),
        (36, -1, 18, 16, 28),
        (-2, -1, 10, 11, 12),
        (14, -1, 28, 26, 42, 17),
        (32, -1, 26, 24, 36, 18),
        (50, 1, 14, 13, 14, 3),
        (49, -1, 13, 12, 12, 3),
        (2, 1, 20, 20, 26, 14),
        (2, -1, 20, 20, 28, 14),
    ]
    for i, b in enumerate(B):
        a, sd, L, W, H = b[:5]
        out = b[5] if len(b) > 5 else 0
        x, y, w = G.at(a, 0)
        h = HALF + W * 0.46 + out
        x, y, w = G.at(a, sd * h)
        z = min(ground(x + u * W * 0.3, y + v * W * 0.3) for u in (-1, 0, 1) for v in (-1, 0, 1))
        o = object_in("Cliff of the gap", M[i % 5])
        o.scale = (W / 2, L / 2 * 1.12, H * tall / 2 * 1.2)
        o.location = (x, y, z + H * tall * 0.38)
        o.rotation_euler = (
            r.uniform(-0.05, 0.05),
            r.uniform(-0.05, 0.05),
            w + r.uniform(-0.12, 0.12) + (pi if i % 2 else 0),
        )


def clear_box(G, k=46):
    return [(G.x - k, G.x + k, G.y - k, G.y + k)]


def block(s, G, ranks=12, first=8.0, lead=None, mode="wall", hero=60, skip=(), files=4, seed=3, w=2.35):
    """Four files, shields towards the Persians. lead: array (s.n + 1) of studs they have pushed forward. Returns the Herd before put when hero is None."""
    A = np.repeat(first + np.arange(ranks) * 3.0, files)
    B = np.tile((np.arange(files) - (files - 1) / 2) * w, ranks)
    keep = [i for i in range(len(A)) if i not in skip]
    A, B = A[keep], B[keep]
    r = np.random.default_rng(seed)
    push = np.zeros(s.n + 1) if lead is None else np.asarray(lead, float)
    X, Y, yaw = G.grid(A[None, :] - push[:, None], np.broadcast_to(B, (s.n + 1, len(B))))
    h = Herd(s, "Spartan", X, Y, yaw + pi, mode, phase0=r.uniform(0, 0.6, len(A)))
    row = np.array(keep) // files
    if mode == "wall":
        h.mode[:] = np.where(row == 0, "wall", np.where(row == 1, "wall2", "wall3"))
    h.row, h.file = row, np.array(keep) % files
    if hero is not None:
        h.put(hero=hero, flag=None)
    return h


def persians(
    s,
    G,
    head=-6.0,
    ranks=60,
    files=6,
    w=2.9,
    dr=4.0,
    mode="stand",
    move=None,
    torch=0.30,
    out=None,
    seed=4,
    hero=46,
    lights=8,
    flee=None,
    narrow=True,
    extra=None,
    bright=900,
):
    """The king's guard along the path, head = where the first rank stands. move: array (s.n + 1, men) added to the distance. out: per man the frame on which his torch goes out. Returns dict of what was built."""
    r = np.random.default_rng(seed)
    A = np.repeat(head - np.arange(ranks) * dr, files) + r.uniform(-0.7, 0.7, ranks * files)
    c = np.tile((np.arange(files) - (files - 1) / 2), ranks)
    wide = np.where(A > -4, 2.25 * 4 / files if narrow else w, w)
    B = c * wide + r.uniform(-0.35, 0.35, len(A))
    m = len(A)
    mv = np.zeros((s.n + 1, m)) if move is None else move(A, B, r)
    D = A[None, :] + mv
    X, Y, yaw = G.grid(D, np.broadcast_to(B, D.shape))
    back = np.gradient(mv, axis=0) < -0.12
    yaw = yaw + np.where(back, pi, 0) + r.normal(0, 0.08, m)
    kind = np.where(
        r.uniform(0, 1, m) < torch, "Immortal torch", np.where(r.uniform(0, 1, m) < 0.45, "Immortal gold", "Immortal")
    )
    kind[1] = "Immortal torch"
    o_ = np.full(m, 9999) if out is None else out(A, r)
    H = {}
    for k in ("Immortal", "Immortal gold", "Immortal torch", "off"):
        I = np.where(kind == ("Immortal torch" if k == "off" else k))[0]
        if not len(I) or (k == "off" and out is None):
            continue
        h = Herd(
            s,
            "Immortal" if k == "off" else k,
            X[:, I],
            Y[:, I],
            yaw[:, I],
            mode if isinstance(mode, str) else mode(A, mv, r)[:, I],
            still="stop",
            run="charge",
            phase0=r.uniform(0, 1, len(I)),
        )
        h.I = I
        H[k] = h
        for j, i in enumerate(I):
            if k == "off":
                h.size[: max(0, min(s.n + 1, int(o_[i]) - 1)), j] = 0
            elif k == "Immortal torch" and o_[i] <= s.n:
                h.hide(j, int(o_[i]))
    if extra:
        extra(H, A, B, X, Y, r)
    for h in H.values():
        h.put(hero=hero, flag=None)
    T = np.where(kind == "Immortal torch")[0]
    T = sorted(T, key=lambda i: -A[i])
    T = T[:3] + T[3:][:: max(1, len(T[3:]) // max(1, lights - 3))][: lights - 3]
    for i in T:
        d = bpy.data.lights.new("Torch light", "POINT")
        d.color = (1.0, 0.50, 0.16)
        d.shadow_soft_size = 0.4
        o = object_in("Torch light", d)
        for f in range(1, s.n + 2, 3):
            x, y = X[f - 1, i], Y[f - 1, i]
            key(o, f, location=(x, y, ground(x, y) + 7.4))
            key(d, f, energy=bright * r.uniform(0.8, 1.15) if f < o_[i] else 0)
        linear(o)
    return dict(A=A, B=B, X=X, Y=Y, kind=kind, out=o_, H=H)


def spot(s, name, at, to, f_e, color=(1, 0.55, 0.2), size=1.5):
    l = bpy.data.lights.new(name, "SPOT")
    l.color = color
    l.spot_size = size
    l.shadow_soft_size = 0.6
    o = object_in(name, l)
    o.location = at
    aim(o, V(to) - V(at))
    for f, e in f_e:
        key(l, f, energy=e)
    return o
