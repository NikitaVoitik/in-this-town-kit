"""From above: the whole plain full of men, and a road that takes twenty. Sand in a funnel."""

import numpy as np
from films.spartans.stage.caesar import F, half, legion_flags
from films.spartans.stage.common import N_, wall
from films.spartans.stage.road import narrows
from library.armies.herd import Herd

s.mark_f(1, (26, -290, 118), (-4, -128, 0), 27)
s.mark_f(s.n, (18, -236, 112), (-2, -76, 0), 27)
narrows(s, "day", clear=[(-70, 60, -340, 60)], focus=(60, -90))
q = np.random.default_rng(3)
y0, x0 = [], []
y = -9.0
while y > -330:
    w = half(y)
    k = max(8, int(2 * w / 2.75))
    u = np.linspace(-1, 1, k)
    y0 += list(y + q.uniform(-0.5, 0.5, k))
    x0 += list(u)
    y -= 3.3
u, y0 = np.array(x0), np.array(y0)
f = F(s)
front = np.clip((y0 + 9) / -240, 0, 1)
go = f * 0.50 * (0.35 + 0.65 * front)  # the back still pushes, the front already stands in the crowd
Y = np.minimum(y0 + go, -8 - (np.abs(y0) - 8) * 0.82)
X = u * half(Y)
X += 0.5 * np.sin(Y * 0.35 + u * 9)
h = Herd(s, "Roman", X, Y, N_, mode=None)
h.put(hero=30, flag=legion_flags)
wall(s, hero=0)
s.dust(lambda f: [(x, -100 - 26 * abs(x) / 18, 1) for x in range(-36, 37, 12)] if f % 8 == 1 else [], 5, density=0.18)
