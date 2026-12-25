"""The volley arrives: along the wall of shields, ball after ball bursts on bronze, smoke swallows everything."""

import random
from math import cos, pi, sin

import bpy
import numpy as np
from engine.anim import key, linear, object_in
from engine.mesh import Mesh
from films.spartans.stage.common import ball
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd
from mathutils import Vector as V

s.mark_f(1, (17.5, -15.5, 6.6), (-6, -1, 4.0), 27)
s.mark_f(s.n, (15.0, -13.5, 6.0), (-6, -1, 4.2), 27)
narrows(s, "day", clear=[(-24, 24, -60, 60)], fine=[(-24, 24, -30, 14, 0.4)])
X, Y = ROWS(20, 15)
w = Herd(s, "Spartan", X, Y, 0.0, "wall", phase0=np.random.default_rng(1).uniform(0, 0.3, 300))
r = random.Random(4)
puffs = {}
HIT = [
    (3, 9.9),
    (6, -3.3),
    (8, 14.3),
    (10, 3.3),
    (13, -9.9),
    (15, 7.7),
    (17, -14),
    (19, 0),
    (21, 12),
    (24, -6.6),
    (27, 5),
    (30, -12),
]
for f, x in HIT:
    k = np.arange(s.n + 1) - (f - 1)
    push = np.where(k >= 0, 0.55 * np.exp(-np.maximum(k, 0) * 0.32), 0)
    for i in range(60):
        g = max(0, 1 - abs(X[i] - x) / 3.2) * (1, 0.6, 0.3)[i // 20]
        w.Y[:, i] += push * g
    p = V((x, -2.5, 3.0 + r.uniform(-0.6, 0.8)))
    b = object_in("Ball", ball(0.5))
    v = V((-x * 0.012 + r.uniform(-0.4, 0.4), 5.2, 0.10))
    for q in (-4, -3, -2, -1):
        if f + q >= 1:
            key(b, f + q, location=p + v * q)
    key(b, 1, hide_render=f > 1)
    key(b, max(1, f - 4), hide_render=False)
    u = V((r.uniform(-0.5, 0.5), -0.62, 0.55))
    key(b, f, location=p)
    for q in range(1, s.n - f + 2, 1):
        key(
            b,
            f + q,
            location=p + u * q + V((0, 0, -0.045 * q * q))
            if p.z + u.z * q - 0.045 * q * q > 0.5
            else V((p.x + u.x * q, p.y + u.y * q, 0.5)),
        )
    linear(b)
    l = bpy.data.lights.new("Spark", "POINT")
    l.color = (1, 0.6, 0.25)
    o = object_in("Spark", l)
    o.location = p + V((0, -1.2, 0.4))
    for ff, e in ((max(1, f - 1), 0), (f, 2600), (f + 2, 900), (f + 6, 0)):
        key(l, ff, energy=e)
    st = Mesh()
    q_ = random.Random(f)
    for i in range(18):
        a = i * 2 * pi / 18 + q_.uniform(-0.15, 0.15)
        L = q_.uniform(1.4, 3.6)
        d = V((sin(a) * L, -q_.uniform(0.4, 2.6), cos(a) * L))
        side = V((cos(a), 0, -sin(a))) * 0.16
        st.solid(
            [tuple(side), tuple(-side), (0, -0.3, 0), tuple(d)],
            [(0, 1, 3), (1, 2, 3), (2, 0, 3)],
            [(0, 0, 0)] * 3,
            "#ffffff",
        )
    fo = st.finish("Spark star", mat=s.glow_mat("Spark star", (1, 0.55, 0.18), 7))
    fo.location = p
    fo.visible_shadow = False
    key(fo, 1, hide_render=f > 1)
    key(fo, f, hide_render=False, scale=(0.6,) * 3)
    key(fo, f + 2, scale=(1.2,) * 3)
    key(fo, f + 3, hide_render=True)
    for q in range(5):
        puffs.setdefault(f + q, []).append(tuple(p + V((r.uniform(-1.6, 1.6), -1.0 - 0.5 * q, r.uniform(-1.6, 1.2)))))
w.put(hero=26, flag=lambda i: i // 20 in (5, 11) and i % 20 in (3, 10, 16))
s.dust(
    lambda f: puffs.get(f, []),
    2.7,
    density=0.85,
    rise=0.06,
    drift=(0, -0.05),
    color=(0.88, 0.80, 0.70),
    life=34,
    grow=2.0,
)
s.shake(2, s.n, 0.30)
