"""From the beaten king, on one knee without his shield, up to the foot of the mountain: Napoleon has come down from the ledge and stands on the last rock above him; behind him his men and a gun still come down the slope. Now he may say it."""

import random
from math import atan2, cos, sin

import bpy
import numpy as np
from engine.anim import object_in
from films.spartans.stage import road
from films.spartans.stage.common import blur, fr
from films.spartans.stage.ground import ground
from films.spartans.stage.last_stand import guards, kneel
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS
from library.people.greeks.kings import arms, leonidas
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

K = V((0.0, -12.6, 0))
RK = V((-13.5, -28.5, 0))
U = (RK - K).normalized()
RT = V((U.y, -U.x, 0))
P = lambda ah, sd, z=0: tuple(K + U * ah + RT * sd + V((0, 0, z)))
L = (RK - K).length
s.mark_f(1, P(-8.4, -4.6, 5.4), P(0.3, -0.2, 3.7), 31)
s.mark_f(9, P(-8.2, -4.4, 5.6), P(11, 0.4, 6.4), 33)
s.mark_f(20, P(-6.6, -4.4, 4.6), P(L, 0.7, 7.8), 56)
s.mark_f(s.n, P(-4.2, -4.6, 4.4), P(L, 0.35, 8.1), 74)
narrows(
    s,
    "seven",
    clear=[(-22, 22, -80, 70), (-46, -20, -62, -14)],
    fine=[(-40, 24, -50, 12, 0.42)],
    near=(-10, -24, 18),
    look=dict(sunway=(-0.52, 0.74, -0.30), exposure=0.05),
)
BL = [road.boulder(i) for i in range(5)]
ST = []
q = random.Random(4)


def bury(x, y, rx, ry, top, i=0, yaw=0.0, base=None):
    """A rock whose widest part is under the ground, so that nothing hangs over: top = height above the ground there."""
    me = BL[i % 5]
    zs = [v.co.z for v in me.vertices]
    z0 = ground(x, y) if base is None else base
    c = z0 - 0.22 * top
    o = object_in("Foot of the mountain", me)
    o.location = (x, y, c)
    o.scale = (rx, ry, (top + z0 - c) / max(zs))
    o.rotation_euler.z = yaw
    ST.append(o)
    return o


bury(RK.x, RK.y, 6.8, 5.6, 5.6, 1, 0.5)
bury(RK.x - 6.0, RK.y - 3.5, 7.0, 6.0, 7.4, 3, 1.1, 0)
bury(RK.x - 3.0, RK.y + 6.5, 5.0, 5.4, 3.4, 2, 2.0)
bury(RK.x - 11.0, RK.y - 6.5, 7.5, 7.0, 14.0, 0, 0.3, 0)
bury(RK.x - 9.5, RK.y + 4.0, 6.0, 6.5, 9.0, 4, 2.4, 0)
bury(RK.x + 5.8, RK.y - 3.0, 4.0, 3.6, 2.2, 4, 0.9)
for _ in range(34):
    t = q.uniform(-0.6, 2.6)
    rr = q.uniform(6.6, 10.0)
    k = q.uniform(0.35, 1.1)
    bury(
        RK.x + rr * cos(t), RK.y + rr * 0.9 * sin(t), k, k * q.uniform(0.7, 1), k * 0.7, q.randrange(5), q.uniform(0, 6)
    )
bpy.context.view_layer.update()
TR = [
    (
        o.matrix_world.inverted(),
        o.matrix_world,
        BVHTree.FromPolygons([v.co for v in o.data.vertices], [p.vertices for p in o.data.polygons]),
    )
    for o in ST
]


def zz(x, y):
    z = ground(x, y)
    for I, M, T_ in TR:
        a, b = I @ V((x, y, 90)), I @ V((x, y, -20))
        h = T_.ray_cast(a, (b - a).normalized())
        if h[0] is not None:
            z = max(z, (M @ h[0]).z)
    return z


top = zz(RK.x, RK.y)
print("ROCK", top)
n = s.actor("Napoleon", (RK.x, RK.y, top - 0.05), atan2(-U.x, U.y) - 0.10)
s.gesture(n, (0, 10, 0, 0), (fr(s, 5), 8, 0, 0), (fr(s, 16), -3, 0, -4), (fr(s, 31), -5, 0, -2), (1, 9, 0, 0))
s.face(n, "closed", fr(s, 36), "smug")
a = leonidas(s, (K.x, K.y, ground(K.x, K.y)), atan2(U.x, -U.y) + 0.06, "fierce", shield=False, wind=0.3)
a.aims["spear"] = (-0.10, -0.25, 1)
arms(s, a, right=(-1.55, -1.05, 1.8), left=(1.45, -1.25, 0.05))
s.gesture(a, (0, 26, 0, 0), (fr(s, 8), 20, 0, 0), (fr(s, 20), -12, 0, 0), (1, -14, 0, 0))
s.gesture(a, (0, 14, 0, 0), (1, 10, 0, 0), bone="UpperTorso")
kneel(s, a, (1, 1), (s.n, 1))
# the Guard on the road behind the rock
X, Y = ROWS(9, 9, (0, 0), 0, 3.5, 4.1, 0.15)
C = [V(P(L + 9.5 + b, -4.5 - a_)) for a_, b in zip(X, Y)]
C = [c for c in C if ground(c.x, c.y) < 0.8 and c.x > -20 and (c - RK).length > 7.5]
ya = atan2(-U.x, U.y)
G = guards(s, [(c.x, c.y, ya) for c in C], "stand")
G.put(hero=50, flag=lambda i: i in (1, 5, 12, 22))
# and the men who come down after him, on the slope
f = np.arange(1, s.n + 2)[:, None]
W = [
    (-19.0, -32.4),
    (-21.0, -26.0),
    (-22.6, -36.0),
    (-25.0, -33.0),
    (-24.4, -23.5),
    (-27.5, -38.0),
    (-29.0, -31.0),
    (-30.5, -26.0),
    (-33.0, -36.5),
    (-35.5, -31.5),
    (-38.5, -37.0),
    (-41.0, -32.0),
]
D_ = guards(s, [(x, y, ya + q.uniform(-0.3, 0.3)) for x, y in W], "stand")
D_.fixed = np.tile(np.array([zz(x, y) for x, y in W]), (s.n + 1, 1))
D_.put(hero=60, flag=lambda i: i in (3, 9))
gx, gy = -23.4, -29.2
o = object_in("Gun on the slope", road.cannon(0, True))
o.location = (gx, gy, zz(gx, gy) + 0.1)
o.rotation_euler = (0, 0, ya + 0.35)
R0 = guards(s, [(*P(3.4, 6.6)[:2], 0), (*P(-0.4, 8.8)[:2], 0), (*P(5.4, -6.4)[:2], 0), (*P(2, -9.2)[:2], 0)])
[R0.yaw.__setitem__((slice(None), i), atan2(K.x - R0.X[0, i], -(K.y - R0.Y[0, i]))) for i in range(4)]
R0.put(hero=40)
fc = V((RK.x, RK.y, top + 4.6))
s.spot(tuple(fc), tuple(-U * 8 - RT * 5 + V((0, 0, 2))), (1, 0.84, 0.62), 1500, 5)
s.spot(tuple(fc), tuple(U * 8 - RT * 5 + V((0, 0, 5))), (1, 0.62, 0.34), 1800, 4)
s.motes(24, (-18, 6, -30, -8, 2, 12), (0.04, 0, 0.04), 0.05, color=(1, 0.5, 0.16), seed=5, power=2.0)
blur(s, 3.4)
