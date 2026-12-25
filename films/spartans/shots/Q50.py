"""From the air in front of the cliff: the rope tears, the gun slides back down the ridge, mows down the men who pushed it and goes over the edge, towards us, with them."""

import random

import numpy as np
from engine.anim import R, T, key, linear
from films.spartans.stage.common import way
from films.spartans.stage.ground import ground
from films.spartans.stage.mountain import mountain
from films.spartans.stage.things import climb, haul, slope_frame, wind
from library.armies.herd import Herd
from mathutils import Matrix
from mathutils import Vector as V

U = 0.27
x, y, z, a = climb(U)
d = way(a)
w = V((-d.y, d.x, 0))
C = V((x, y, 0))
G = lambda ah, sd, up=0: tuple(C + d * ah + w * sd + V((0, 0, ground(*(C + d * ah + w * sd).xy) + up)))
A = lambda ah, sd, h: tuple(C + d * ah + w * sd + V((0, 0, z + h)))
s.mark_f(1, A(-7, -27, 9), A(-1.5, -4, 0.8), 30)
s.mark_f(11, A(-7, -27, 8.6), A(-2.6, -4, 0.2), 30)
s.mark_f(s.n, A(-7.5, -26.5, 6.5), A(-8, -8, -6.5), 29)
mountain(s, "five", dict(exposure=0.30))
T0 = 4
h = haul(s, G(3.5, 0)[:2], a, speed=0.05, stop=T0, n=10)
o = h.sledge
o.parent = None
o.matrix_parent_inverse = Matrix.Identity(4)
o.rotation_mode = "XYZ"
run_ = lambda f: 0.5 * 0.115 * max(0, f - T0) ** 2


def spot_(f):
    e = run_(f)
    return 3.5 - e, -0.62 * max(0, e - 2.5) ** 1.08


fall = None
vz = 0
zz = 0
E0 = None  # the turn on the frame before
for f in range(1, s.n + 3):
    ah, sd = spot_(f)
    p = C + d * ah + w * sd
    t = max(0, f - T0)
    M = slope_frame(p.x, p.y, a + 0.055 * t)
    gz = ground(p.x, p.y)
    if sd < -8.6 and fall is None:
        fall = f
        zz = ground(*(C + d * ah + w * -8.4).xy)
    if fall is not None:
        vz -= 0.07
        zz += vz
        M = T((p.x, p.y, zz)) @ R("Z", a + 0.055 * t) @ R("Y", -0.09 * (f - fall) - 0.3) @ R("X", 0.06 * (f - fall))
    key(
        o,
        f,
        location=M.translation,
        rotation_euler=(M.to_euler().x, M.to_euler().y, M.to_euler().z) if f == 1 else tuple(M.to_euler("XYZ", E0)),
    )
    E0 = M.to_euler("XYZ")
linear(o)
q = random.Random(3)
P0 = [(-2.4, -1.5), (-2.6, 1.4), (-5.4, -2.2), (-5.7, 0.9), (-8.2, -4.4), (-8.4, -0.6), (-10.4, -6.4), (-3.6, -4.2)]
X = np.array([(C + d * p[0] + w * p[1]).x for p in P0])
Y = np.array([(C + d * p[0] + w * p[1]).y for p in P0])
H = Herd(s, "French", X, Y, a, "march")
H.fixed = np.array([[ground(x_, y_) for x_, y_ in zip(X, Y)]] * (s.n + 1))
H.pitch[:] = -0.0
for i, (ah, sd) in enumerate(P0):
    t = next((f for f in range(T0, s.n + 2) if spot_(f)[0] - 3.4 < ah), None)
    if t:
        v = -d * q.uniform(0.30, 0.50) - w * q.uniform(0.42, 0.80)
        H.fling(i, t, (v.x, v.y, q.uniform(0.34, 0.58)), spin=(q.uniform(-0.24, -0.14), q.uniform(-0.12, 0.12)))
H.put(hero=60, z=ground)
s.dust(
    lambda f: (
        [
            tuple(
                C
                + d * (spot_(f)[0] - 2.5 + k)
                + w * (spot_(f)[1] + e)
                + V((0, 0, ground(*(C + d * (spot_(f)[0] - 2) + w * max(-8, spot_(f)[1])).xy) + 0.4))
            )
            for k, e in ((0, -1.4), (0, 1.4), (1.6, 0))
        ]
        if f > T0 + 1
        else []
    ),
    1.9,
    density=0.8,
    color=(1.0, 1.08, 1.3),
    rise=0.07,
    life=22,
)
wind(s, 0.8, at=A(-7, -27, 9))
p = V(A(-12, -26, 14))
s.spot(p, V(A(-2, 0, 1)) - p, (0.95, 0.88, 1), 12000, 7)
s.shake(T0, s.n, 0.30)
