"""From the road, low: every shield looks at the mountain. On this side there is nothing but open flank."""

import numpy as np
from films.spartans.stage.common import W_
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd

s.mark_f(1, (6.5, -36, 2.6), (-3, 0, 5.6), 27)
s.mark_f(s.n, (5.0, -25, 3.0), (-3, 2, 5.4), 27)
narrows(
    s,
    "seven",
    clear=[(-22, 22, -60, 60)],
    fine=[(-24, 24, -40, 10, 0.45)],
    near=(0, -14, 18),
    look=dict(sunway=(-0.80, 0.42, -0.34), exposure=0.12),
)
r = np.random.default_rng(2)
X, Y = ROWS(20, 15, jitter=0.14)
w = Herd(s, "Spartan", X, Y, W_ + r.normal(0, 0.05, 300), "up")
w.put(hero=40, flag=lambda i: i // 20 in (3, 9) and i % 20 in (3, 10, 16))
