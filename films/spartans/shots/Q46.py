"""Over the heads of the three hundred, from the top of the road: they cheer, their king in front. Below them, at the foot of the slope, the French hurry away, he is the last one on his white horse."""

import numpy as np
from engine.anim import key, linear
from films.spartans.stage.camp import flat
from films.spartans.stage.cheering import crest
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from library.armies import cavalry
from library.armies.herd import ROWS, Herd

s.mark_f(1, (3.4, -6.0, 12.6), (-0.6, -60, -0.6), 28)
s.mark_f(s.n, (3.8, -3.4, 14.2), (-0.6, -60, -0.8), 28)
narrows(s, "day", clear=[(-40, 34, -240, 0)], near=(0, -36, 24), look=dict(sunway=(-0.50, -0.45, -0.62)), drop=11)
crest(s)
flat(
    s,
    [
        (-37, -96, 7, 4.2),
        (-31, -95.5, 6, 3.4),
        (-25.5, -96.4, 7, 3.6),
        (-19.6, -96, 6, 3.2),
        (-14.6, -97, 5, 3.0),
        (-8.6, -98, 5, 3.0),
    ],
    seed=5,
)
f = np.arange(1, s.n + 2)[:, None]
r = np.random.default_rng(3)
X, Y = ROWS(12, 26, (4, -112), 0, 3.4, 4.2, 0.5)
Y = 2 * -112 - Y
R = Herd(s, "French", X, Y - 0.46 * f, None, "charge")
R.put(hero=0, flag=lambda i: i % 12 == 6 and i // 12 % 5 == 1)
n = s.actor("Napoleon", (0, 0, 0))
h = s.actor("Hero", (0, 0, 0), mood="scared")
m = cavalry.ride(s, n, h, "gallop", yaw=0, peek=1, phase=lambda f: 0.50 * (f - 1) / cavalry.TRAVEL["gallop"])
for f_ in (*range(1, s.n, 4), s.n):
    y = -84 - 0.50 * (f_ - 1)
    key(m.root, f_, location=(6.0, y, ground(6.0, y)), rotation_euler=(0, 0, 0.05))
linear(m.root)
s.dust(
    lambda f: [(x, -108 - 0.46 * f, ground(x, -108 - 0.46 * f) + 0.4) for x in (-6, 2, 10, 18)] if f % 5 == 1 else [],
    3.2,
    density=0.35,
)
