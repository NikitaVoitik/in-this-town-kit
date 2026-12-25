"""Napoleon's side of the plain. Who stands where is the same in every shot.

resting(s)               the French while others fight: tents and loose groups in the west of the plain (x -150 to -74, y -290 to -190), never in the middle
marching_off(s, v=.2)    they leave the middle of the plain for that camp, right after "Tell the men to rest"
flat(s, places)          boulders that really lie on the ground: (x, y, size[, height]); a third of their height is in it"""

import random
from math import pi

import bpy
import numpy as np

from engine.anim import object_in
from engine.mesh import Mesh
from films.spartans.stage import road
from films.spartans.stage.common import E_, W_
from films.spartans.stage.ground import ground
from library.armies.herd import ROWS, Herd


def _spots(n, box, seed, gap=3.4):
    q = np.random.default_rng(seed)
    P = []
    while len(P) < n:
        c = np.array([q.uniform(box[0], box[1]), q.uniform(box[2], box[3])])
        for _ in range(int(q.integers(4, 9))):
            p = c + q.uniform(-6, 6, 2)
            if all(np.hypot(*(p - o)) > gap for o in P[-60:]):
                P.append(p)
    return np.array(P[:n])


def tent(s, x, y, yaw=0.0, k=1.0):
    m = bpy.data.meshes.get("French tent")
    if not m:
        g = Mesh()
        W, L, H = 4.2, 9.0, 6.4
        C, D = "#efe9da", "#cfc6b2"
        for h in (-1, 1):
            g.panel([(h * W, -L / 2, 0), (h * W, L / 2, 0), (0, L / 2, H), (0, -L / 2, H)][::h], C)
            g.panel(
                [(h * W * 0.985, -L / 2, 0), (h * W * 0.985, L / 2, 0), (0, L / 2, H - 0.1), (0, -L / 2, H - 0.1)][
                    ::-h
                ],
                D,
            )
        g.panel([(-W, L / 2, 0), (0, L / 2, H), (W, L / 2, 0)], D)
        g.panel([(-W, -L / 2, 0), (-1.0, -L / 2, 0), (0, -L / 2, H)], D)
        g.panel([(1.0, -L / 2, 0), (W, -L / 2, 0), (0, -L / 2, H)], D)
        g.panel([(-1.0, -L / 2 + 0.6, 0), (1.0, -L / 2 + 0.6, 0), (0, -L / 2 + 0.6, H * 0.98)], "#4a4238")
        g.tube((0, -L / 2 - 0.3, H), (0, L / 2 + 0.3, H), 0.14, "#6b4526", 8)
        g.panel([(0, -L / 2, H + 2.6), (0, -L / 2 - 2.6, H + 2.3), (0, -L / 2, H + 1.6)], "#c8202c")
        g.tube((0, -L / 2, H - 0.4), (0, -L / 2, H + 2.8), 0.08, "#6b4526", 6)
        o = g.finish("French tent")
        m = o.data
        m.name = "French tent"
        bpy.data.objects.remove(o)
    o = object_in("French tent", m)
    o.location = (x, y, ground(x, y))
    o.rotation_euler.z = yaw
    o.scale = (k,) * 3
    return o


def resting(s, n=300, seed=3, box=(-146, -76, -290, -190)):
    r = random.Random(seed)
    for i in range(22):
        tent(
            s,
            r.uniform(box[0], box[1]),
            box[2] + 6 + (i // 5) * 23 + r.uniform(-3, 3),
            r.uniform(-0.25, 0.25) + E_,
            1.1,
        )
    P = _spots(n, box, seed)
    q = np.random.default_rng(seed)
    h = Herd(s, "French", P[:, 0], P[:, 1], q.uniform(-pi, pi, n), "stand")
    h.put(hero=20, flag=lambda i: i % 60 == 7)
    return h


def marching_off(s, v=0.20, files=10, ranks=34, at=(-26, -168), hero=30):
    """A wide column that walks west, out of the middle of the plain."""
    f = np.arange(1, s.n + 2, dtype=float)[:, None]
    X, Y = ROWS(files, ranks, at, W_, 4.2, 4.6, 0.15)
    h = Herd(s, "French", X - v * f, np.broadcast_to(Y, (s.n + 1, len(Y))), W_, "march")
    h.put(hero=hero, flag=lambda i: i % 71 == 5)
    return h


def flat(s, places, seed=3):
    q = random.Random(seed)
    M = [road.boulder(i) for i in range(5)]
    for i, p in enumerate(places):
        k = p[2]
        h = p[3] if len(p) > 3 else k * 0.8
        o = object_in("Block of stone", M[i % 5])
        low = min(ground(p[0] + a * k * 0.4, p[1] + b * k * 0.4) for a in (-1, 0, 1) for b in (-1, 0, 1))
        o.scale = (k / 2, k / 2 * q.uniform(0.8, 1.1), h / 2 * 1.25)
        o.location = (p[0], p[1], low + h * 0.5 - h * 0.22)
        o.rotation_euler = (q.uniform(-0.08, 0.08), q.uniform(-0.08, 0.08), q.uniform(0, 6.3))
