"""The last stand of Leonidas. He stands at (0, 0), leaps south over the first rank and lands at (0, -15); beaten he kneels at (0, -12.5).

beaten(s, clear=...)                his men and their shields on the ground, x -20 to 20, y -6 to 46
kneel(s, a, (f, 0..1), ...)         down on the right knee
guards(s, P, mode)                  Napoleon's Guard at P = [(x, y, yaw)], bayonets level
star(s, at, (f, k), ...)            a flash where metal hits metal"""

import random
from math import cos, hypot, pi, sin

import bpy
import numpy as np
from mathutils import Vector as V

from engine.anim import key, object_in
from engine.mesh import Mesh
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from library.armies.herd import Herd


def last(s, sunway=(-0.70, 0.62, -0.34), near=(0, -10, 16), exposure=0.05):
    narrows(
        s,
        "seven",
        clear=[(-22, 22, -60, 70)],
        fine=[(-24, 24, -34, 20, 0.38)],
        near=near,
        look=dict(sunway=sunway, exposure=exposure),
    )


def beaten(s, n=150, clear=(), seed=8, box=(-20, 20, -7, 46), hero=30, lift=-0.75):
    r = random.Random(seed)
    P = [(r.uniform(box[0], box[1]), r.uniform(box[2], box[3])) for _ in range(n)]
    P = [p for p in P if hypot(*p) > 4.5 and not any(a < p[0] < b and c < p[1] < d for a, b, c, d in clear)]
    X, Y = np.array([p[0] for p in P]), np.array([p[1] for p in P])
    w = Herd(s, "Spartan", X, Y, np.random.default_rng(3).uniform(-3, 3, len(X)), "stand")
    w.pitch[:] = pi / 2 * np.where(np.arange(len(X)) % 2, 1, -1)
    w.loose[:] = True
    w.lift[:] = lift
    w.put(hero=hero)
    return w


def kneel(s, a, *beats, drop=1.12):
    F = lambda f: (f - 1) / (s.n - 1)
    base = a.root.location.copy()
    for b, th, kn, ft in (("Left", -84, 86, -4), ("Right", 8, 84, 34)):
        s.gesture(a, *[(F(f), th * u, 0, 0) for f, u in beats], bone=b + "UpperLeg")
        s.gesture(a, *[(F(f), kn * u, 0, 0) for f, u in beats], bone=b + "LowerLeg")
        s.gesture(a, *[(F(f), ft * u, 0, 0) for f, u in beats], bone=b + "Foot")
    for f, u in beats:
        key(a.root, f, location=base + V((0, 0, -drop * u)))


def star(s, at, *beats, size=3.0, name="Hit star", color=(1.0, 0.86, 0.55), power=16):
    g = Mesh()
    eye = V(s.marks[-1][1]) if s.marks else V((0, -30, 4))
    for q in range(4):
        a = q * pi / 4
        L = size if q % 2 == 0 else size * 0.5
        u, v = V((cos(a), sin(a), 0)), V((-sin(a), cos(a), 0)) * size * 0.05
        g.panel([tuple(u * L), tuple(v), tuple(-u * L), tuple(-v)], "#ffffff")
    o = g.finish(name, mat=s.glow_mat(name, color, power))
    o.location = at
    o.rotation_euler = (eye - V(at)).to_track_quat("Z", "Y").to_euler()
    o.visible_shadow = False
    for f, k in beats:
        key(o, f, scale=(max(k, 1e-3),) * 3)
    return o


def guards(s, P, mode="level"):
    return Herd(
        s,
        "Guard",
        np.array([p[0] for p in P], float),
        np.array([p[1] for p in P], float),
        np.tile(np.array([p[2] for p in P], float), (s.n + 1, 1)),
        mode,
    )


def drifts(s, places, seed=2):
    """Old snow that lies on flat ground: (x, y, size)."""
    q = random.Random(seed)
    m = bpy.data.meshes.get("Old snow")
    if not m:
        g = Mesh()
        g.turned([(-0.05, 1.0), (0.03, 0.96), (0.10, 0.80), (0.15, 0.5), (0.17, 0.02)], "#eef2ff", 26)
        m = g.finish("Old snow").data
    for x, y, k in places:
        for j in range(3):
            o = object_in("Old snow", m)
            a = q.uniform(0, 6.3)
            r = k * 0.45 * (j > 0)
            u, v = x + r * cos(a), y + r * sin(a)
            o.location = (u, v, ground(u, v) - 0.02)
            o.scale = (k * q.uniform(0.5, 0.9), k * q.uniform(0.4, 0.7), k * 0.28)
            o.rotation_euler.z = q.uniform(0, 3)
