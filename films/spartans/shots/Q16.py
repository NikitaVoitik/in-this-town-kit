"""He looks up from the ball to the wall. The tone of a man who orders lunch."""

from films.spartans.stage.common import N_, blur, fr, nap
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows

X, Y = -14.2, -135.6
s.mark_f(1, (-12.4, -127.8, 7.2), (X + 0.1, Y, 6.7), 37)
s.mark_f(s.n, (-12.7, -128.6, 7.3), (X + 0.1, Y, 6.8), 40)
narrows(s, "day", clear=[(-24, 6, -134, -110)], near=(-14, -136, 24), look=dict(sunway=(-0.45, -0.55, -0.62)))
n = nap(s, X, Y, N_ - 0.16)
s.gesture(n, (0, 24, 0, 5), (fr(s, 3), 22, 0, 5), (fr(s, 9), -3, 0, 0), (1, 0, 0, -2))
s.face(n, "closed", fr(s, s.n - 3), "smug")
s.troops(
    "French",
    420,
    (-6, -158, 0),
    26,
    N_,
    "stand",
    spacing=(4.0, 4.4),
    ground=ground,
    flags=lambda g, q, k: q % 4 == 1 and k % 7 == 3,
)
s.fog([(x, -146 + (x % 5), 5) for x in range(-34, 10, 6)], 7, 0.10, 0.05, (1, 0.86, 0.72))
s.motes(18, (-20, -8, -136, -130, 4, 11), (0.05, 0, 0.03), 0.05, color=(1, 0.5, 0.16), seed=8, power=1.4)
s.spot((X, Y, 7.6), (4, 6, 1.4), (1, 0.84, 0.66), 300, 3)
blur(s, 1.8)
