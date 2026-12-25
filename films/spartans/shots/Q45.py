"""The ambush of the end, the other way round (Q64, same rocks, same men, same side): the army runs away down the road, but his best men throw themselves flat behind the rocks. We see them from above, then the camera sinks to the eyes of a Spartan: there are only rocks."""

from math import pi, sin

import numpy as np
from films.spartans.stage.camp import flat
from films.spartans.stage.common import N_
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd, smooth

s.mark_f(1, (-17.4, -74.0, 13.6), (-16.0, -108, 1.0), 27)
s.mark_f(27, (-17.2, -74.6, 12.6), (-16.0, -108, 1.4), 27)
s.mark_f(s.n, (-16.4, -77.0, 4.2), (-14.6, -106, 4.0), 27)
narrows(
    s,
    "day",
    clear=[(-46, 40, -240, -66)],
    fine=[(-44, -2, -122, -74, 0.45)],
    near=(-16, -92, 18),
    look=dict(sunway=(-0.55, -0.42, -0.62)),
)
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
X, Y = ROWS(8, 60, (12, -112), 0, 3.6, 4.2, 0.7)
Y = 2 * -112 - Y
v = r.uniform(0.56, 0.66, len(X))
R = Herd(s, "French", X, Y - v * f, None, "charge")
R.put(hero=40, flag=lambda i: i % 8 == 3 and i // 8 % 5 == 1)
X, Y = ROWS(8, 3, (-23.2, -103.6), 0, 3.7, 7.6, 0.16, 1)
Y = 2 * -103.6 - Y
row = np.arange(len(X)) // 8
G = Herd(s, "Guard", X, Y, N_, "stand")
G.size[:, np.array([ground(x, y) > 1.6 for x, y in zip(X, Y)])] = 0
t0 = 5 + row * 3.0 + r.uniform(0, 4.0, len(X))
a = np.clip((f - t0) / 4, 0, 1)
b = np.clip((f - t0 - 3) / 7, 0, 1)
b = b * b
G.pitch[:] = 0.22 * smooth(a) + 1.30 * b
G.lift[:] = -1.3 * smooth(a) * (1 - b) + 0.62 * b + 0.10 * np.sin(np.clip((f - t0 - 10) / 4, 0, 1) * pi)
G.put(hero=60, flag=None)
s.dust(
    lambda f: (
        [(x, -120 - (f * 7) % 50, 0.5) for x in (4, 10, 18)]
        if f % 4 == 0
        else [(-23 + 5 * sin(f * 2.1), -98.6 - 2 * (f % 3), 0.3)]
        if 14 < f < 28
        else []
    ),
    2.6,
    density=0.35,
)
