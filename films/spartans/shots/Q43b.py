"""His face: he looks up. Then the camera goes round him, and over his hat stands what he is looking at."""

from math import cos, pi, sin

from films.spartans.stage.cheering import whiter
from films.spartans.stage.common import N_, REST, blur, fr, kid, nap, wall, way
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from mathutils import Vector as V

X, Y = 26.0, -230.0
A = N_ + 0.60
D = way(A)
L = V((-D.y, D.x, 0))
P = lambda d, k, z=0: V((X, Y, z)) + D * d + L * k
M = V((-70, -90, 96))
for f in [*range(1, s.n + 1, 2), s.n]:
    u = max(0, min(1, (f - 36) / 28))
    u = u * u * (3 - 2 * u)
    a = 0.10 + u * (pi - 0.28)
    q = min(1, f / 36)
    R_ = 12.5 - 2.6 * q + 5.0 * u
    e = P(cos(a) * R_, sin(a) * R_, 4.3 + 1.0 * u)
    t0 = P(0, -0.9 * (1 - u), 5.4)
    t = t0.lerp(V(e) + (M - V(e)).normalized() * (t0 - V(e)).length, 0.62 * max(0, (u - 0.72) / 0.28) ** 1.0)
    s.mark_f(f, tuple(e), tuple(t), 34 - 9 * u)
narrows(s, "day", clear=[(-70, 90, -300, -110)], near=(X, Y, 24), look=dict(sunway=(-0.62, 0.10, -0.60)))
whiter(24)
n = nap(s, X, Y, A)
s.gesture(n, (0, -8, 0, 0), (fr(s, 6), -10, 0, 0), (fr(s, 20), -14, 0, 0), (1, -16, 0, 0))
s.face(n, "closed", fr(s, 50), "smug")
q = P(-1.8, -4.4)
h = kid(s, "Hero", q.x, q.y, A - 0.05, mood="scared", **REST)
s.gesture(h, (0, -20, 0, 0), (fr(s, 24), -20, 0, 0), (fr(s, 32), 0, 0, -34), (1, 0, 0, -38))
q = P(-33, 0)
s.troops(
    "French",
    200,
    (q.x, q.y, 0),
    20,
    A,
    "stand",
    spacing=(4.1, 4.5),
    ground=ground,
    flags=lambda g, a, k: a % 4 == 1 and k % 6 == 3,
)
s.troops(
    "French",
    176,
    (-34, -168, 0),
    22,
    N_,
    "stand",
    spacing=(4.0, 4.4),
    ground=ground,
    flags=lambda g, q, k: q % 4 == 1 and k % 7 == 3,
)
wall(s, hero=0)
s.spot((X, Y, 6), tuple(D * 8 + L * 3 + V((0, 0, 2))), (1, 0.84, 0.66), 1500, 5)
blur(s, 3.4)
