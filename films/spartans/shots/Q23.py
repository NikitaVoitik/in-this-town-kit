"""He sends everybody after them. Seen from above the neat red block pulls out into one long thin line. The Spartans stay on this side of their two banners: there they will stop (Q24)."""

from math import pi

import numpy as np
from films.spartans.stage.caesar import F, gladius_up, runner
from films.spartans.stage.common import N_
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd

s.mark_f(1, (-2.6, -45.5, 8.8), (0, -31, 5.4), 30)
s.mark_f(16, (-2.2, -47, 11), (0, -26, 4.8), 29)
s.mark_f(s.n, (2, -64, 72), (0, 12, 0), 27)
narrows(s, "day", clear=[(-26, 26, -130, 160)], focus=(50, 20))
f = F(s)
r = np.random.default_rng(6)
X, Y = ROWS(17, 30, (0, -10), pi, 2.4, 3.0, 0.3)
rank = np.clip((-10 - Y) / 87, 0, 1)
v = 0.62 - 0.44 * rank**0.8 + r.uniform(-0.09, 0.09, len(X))
t0 = 3 + 10 * rank + r.uniform(0, 5, len(X))
t = np.maximum(0, f - t0)
y = Y + v * np.where(t < 6, t * t / 12, t - 3)
x = X * (1 - 0.35 * np.clip(t / 45, 0, 1) * r.uniform(0.2, 1, len(X))) + r.uniform(-3, 3, len(X)) * np.clip(
    t / 40, 0, 1
)
keep = ~((np.abs(X) < 3.4) & (Y > -50) & (Y < -25.5))
R = Herd(s, "Roman", x[:, keep], y[:, keep], N_, None)
R.put(hero=30, flag=lambda i: i % 61 == 7 and abs(X[keep][i]) > 7)
X, Y = ROWS(20, 11, (0, 1), 0, 2.2, 2.7, 0.4)
L = Herd(s, "Spartan", X, Y + 0.40 * f, N_, "run")
L.put(hero=0)
a = s.actor("Caesar", (0, -32, 0), N_)
s.faces(a, "roar", "proud")
s.show(a, 1, 0)
gladius_up(s, a, 1, 7)
runner(s, a, lambda f: (0, -32 + 0.30 * max(0, f - 9), N_ + 0.0))
s.dust(
    lambda f: [(r_, -8 + f * 0.5 - 12 * k, 0.5) for k, r_ in enumerate((-12, 8, -4, 12, 2))] if f % 4 == 1 else [],
    3,
    density=0.35,
)
