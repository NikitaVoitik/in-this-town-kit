"""From under the cliff: guns, hats and men come over the edge above us, fall past and are swallowed by the cloud."""

import random

import numpy as np
from engine.anim import key, linear, object_in
from engine.mesh import Mesh, mesh_of
from films.spartans.stage.common import way
from films.spartans.stage.mountain import mountain
from films.spartans.stage.things import climb, sledge, wind
from library.armies.herd import Herd
from library.effects.smoke import Smoke
from mathutils import Vector as V

U = 0.27
x, y, z, a = climb(U)
d = way(a)
w = V((-d.y, d.x, 0))
C = V((x, y, 0))
A = lambda ah, sd, h: C + d * ah + w * sd + V((0, 0, h))
E_Z = z
s.mark_f(1, tuple(A(1, -26, E_Z - 32)), tuple(A(-1, -10.5, E_Z - 6)), 24)
s.mark_f(24, tuple(A(1, -26, E_Z - 32)), tuple(A(-1, -10.8, E_Z - 9)), 24)
s.mark_f(s.n, tuple(A(1, -26.3, E_Z - 31.5)), tuple(A(-0.5, -11.5, E_Z - 21)), 24)
mountain(s, "five", dict(exposure=0.42))
q = random.Random(7)
g_ = 0.085


def way_down(ah, sd, f0, v0, out=0.16, side=0.0):
    """Over the edge at frame f0, then free fall."""

    def at(f):
        t = f - f0
        return A(ah + side * t, sd - out * t, E_Z + 1.0 + v0 * t - g_ * t * t / 2) if t > 0 else A(ah, sd + 5, E_Z - 12)

    return at


for i, (ah, f0, out, sx, sz) in enumerate(
    (
        (-4.0, -20, 0.20, 0.10, 0.07),
        (4.0, -9, 0.16, -0.09, 0.05),
        (-1.5, 4, 0.24, 0.12, -0.06),
        (5.5, 13, 0.20, -0.10, 0.08),
    )
):
    o = sledge(s, tuple(A(ah, -8, 0).xy), a, flat=True)
    o.rotation_mode = "XYZ"
    fn = way_down(ah, -7.6, f0, 0.25, out)
    for f in range(1, s.n + 3):
        p = fn(f)
        t = max(0, f - f0)
        key(o, f, location=p, rotation_euler=(sx * t, sz * t, a + 1.2 + 0.02 * t))
    linear(o)
    if f0 > 1:
        key(o, 1, hide_render=True)
        key(o, f0 + 1, hide_render=False)
m = 26
f = np.arange(1, s.n + 2)
X = np.zeros((s.n + 1, m))
F0 = []
Y = X.copy()
Z_ = X.copy()
PT, RL = X.copy(), X.copy()
for i in range(m):
    f0 = -27 + i * 2.1 + q.uniform(-1, 1)
    fn = way_down(q.uniform(-10, 11), -7.4, f0, q.uniform(0.1, 0.4), q.uniform(0.14, 0.36), q.uniform(-0.06, 0.06))
    F0.append(f0)
    a1, a2 = q.uniform(-0.16, 0.16), q.uniform(-0.14, 0.14)
    for k in f:
        p = fn(k)
        X[k - 1, i], Y[k - 1, i], Z_[k - 1, i] = p
        t = max(0, k - f0)
        PT[k - 1, i], RL[k - 1, i] = a1 * t, a2 * t
H = Herd(s, "French", X, Y, np.array([q.uniform(-3, 3) for _ in range(m)])[None, :].repeat(s.n + 1, 0), "charge")
H.loose[:] = True
H.pitch, H.roll, H.fixed = PT, RL, Z_
H.size[:] = np.arange(1, s.n + 2)[:, None] > np.array(F0)[None, :]
H.put(hero=80, z=lambda a_, b_: 0)
g = Mesh()
g.turned([(0, 0.02), (0, 0.56), (0.12, 0.58), (0.98, 0.74), (1.02, 0.02)], "#1c1e36", 20)
g.turned([(0.90, 0.745), (1.0, 0.765)], "#f0b43c", 20, True, False)
g.ball((0, -0.62, 1.15), (0.17, 0.17, 0.22), "#e3202f", 10)
g.ball((0, -0.70, 0.62), (0.20, 0.06, 0.26), "#f3b63a", 10)
g.box((0, -0.66, 0.10), (0.9, 0.5, 0.07), "#14162a")
hat = mesh_of(g, "Shako alone")
for i in range(20):
    f0 = -26 + i * 2.3
    o = object_in("Lost hat", hat)
    if f0 > 0:
        key(o, 1, hide_render=True)
        key(o, int(f0) + 2, hide_render=False)
    fn = way_down(q.uniform(-11, 12), -7.8, f0, q.uniform(0.2, 0.7), q.uniform(0.12, 0.40), q.uniform(-0.08, 0.08))
    r1, r2 = q.uniform(-0.2, 0.2), q.uniform(-0.2, 0.2)
    for k in range(1, s.n + 3, 2):
        key(o, k, location=fn(k), rotation_euler=(r1 * k, r2 * k, i))
    linear(o)
S = Smoke(s, lit=(0.86, 0.90, 1.05), dark=(0.40, 0.46, 0.70), power=1.0)
S.bank(
    [(*A(q.uniform(-34, 34), q.uniform(-40, -10), 0).xy, E_Z - q.uniform(48, 62)) for _ in range(70)],
    10.0,
    0.95,
    vel=(0.05, 0.02, 0.0),
)
S.done()
s.dust(
    lambda f: [tuple(A(q.uniform(-7, 8), -9, E_Z - 0.5)) for _ in range(2)] if f < 24 else [],
    2.4,
    density=0.7,
    color=(1.0, 1.08, 1.3),
    rise=-0.35,
    life=26,
)
wind(s, 0.8, at=tuple(A(1, -29, E_Z - 32)))
p = A(2, -34, E_Z - 20)
s.spot(tuple(p), A(0, -8, E_Z - 14) - p, (0.86, 0.90, 1), 9000, 8)
