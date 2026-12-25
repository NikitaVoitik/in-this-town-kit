"""The two great banners of the wall. One lies on the road already, the last one tips over towards us and strikes the ground. The French army stands where the wall was."""

import random

import numpy as np
from engine.anim import key, linear
from films.spartans.stage.common import E_, geo_banner
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd

HIT = 37
s.mark_f(1, (4.0, -4.0, 9.6), (-3.5, 52, 17.5), 28)
s.mark_f(20, (3.8, -3.6, 9.8), (-3.8, 50, 16.5), 28)
s.mark_f(36, (3.6, -3.0, 11.0), (-3.5, 40, 9.0), 28)
s.mark_f(s.n, (3.4, -2.4, 11.6), (-3.2, 36, 4.5), 28)
narrows(
    s,
    "seven",
    clear=[(-24, 24, -30, 110)],
    fine=[(-24, 24, 2, 40, 0.45)],
    near=(-4, 26, 18),
    look=dict(sunway=(-0.74, 0.30, -0.38), exposure=0.06),
)
b = geo_banner(s, (-11, 54, ground(-11, 54)), 0, 34, 14, wave=False)
for f, a in (
    (1, 0.02),
    (12, -0.03),
    (18, 0.06),
    (24, 0.26),
    (29, 0.62),
    (33, 1.02),
    (HIT, 1.50),
    (HIT + 3, 1.45),
    (HIT + 6, 1.50),
):
    key(b, f, rotation_euler=(a, 0.02, 0))
linear(b)
c = geo_banner(s, (12.5, 14, ground(12.5, 14) + 0.7), 0.28, 34, 14, k=2, wave=False)
c.rotation_euler = (-1.53, 0.03, -0.16)
X, Y = ROWS(13, 12, (0, 60), 0, 3.4, 4.1, 0.1)
K = [i for i in range(len(X)) if not abs(X[i] + 11) < 1.5 or Y[i] > 57]
X, Y = X[K], Y[K]
H = Herd(s, "French", X, Y, 0.0, "stand")
H.put(hero=40, flag=lambda i: i in (4, 9, 21, 33, 44))
x, y = zip(*([(-20.5, 24 + 3.4 * i) for i in range(9)]))
G = Herd(s, "Guard", np.array(x), np.array(y), E_, "stand")
G.put(hero=40)
r = random.Random(4)
s.dust(
    lambda f: (
        [(-11 + dx, 50 - 4.0 * q, 0.4) for dx in (-6, -2, 2, 6) for q in range(8)]
        if f in (HIT, HIT + 1, HIT + 3)
        else []
    ),
    2.4,
    density=0.22,
    color=(1.3, 1.05, 0.8),
    life=16,
)
s.spot((-11, 30, 9), (8, -12, 6), (1, 0.80, 0.56), 1800, 6)
s.shake(HIT, HIT + 9, 0.4)
