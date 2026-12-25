"""The table is empty: every man has his shield again and walks to the wall, in step, nobody runs. The best plate stays behind and steams."""

import numpy as np
from films.spartans.stage.breakfast import feast
from films.spartans.stage.breakfast_guard import guard
from films.spartans.stage.common import blur
from films.spartans.stage.ground import ground
from library.armies.herd import Herd

b = feast(s, eaters=False, near=(-6, 124, 16), look=dict(sunway=(-0.86, 0.10, -0.34)))
c = b.chop
s.mark_f(1, (c.x + 0.2, c.y + 6.6, b.top + 3.3), (c.x - 1.3, c.y - 6, b.top + 1.9), 28)
s.mark_f(s.n, (c.x + 0.1, c.y + 5.4, b.top + 2.7), (c.x - 0.9, c.y - 6, b.top + 1.7), 29)
f = np.arange(1, s.n + 2)[:, None]
r = np.random.default_rng(5)
X0 = np.r_[r.uniform(-24, 9, 26), r.uniform(-30, 16, 60)]
Y0 = np.r_[r.uniform(126.5, 130.2, 26), r.uniform(60, 124, 60)]
t0 = np.r_[r.uniform(-9, 0, 26), r.uniform(-20, -2, 60)]
ok = np.array([all(ground(x + a, y - 4 * k) < 0.9 for k in range(6) for a in (-1.6, 0, 1.6)) for x, y in zip(X0, Y0)])
print("RUNNERS", len(ok), ok.sum())
X0, Y0, t0 = X0[ok], Y0[ok], t0[ok]
g_ = np.maximum(0, f - t0)
H = Herd(s, "Spartan", X0 - X0 * 0.004 * g_, Y0 - 0.38 * g_, 0.0, "march", phase0=r.uniform(0, 0.25, len(X0)))
H.put(hero=46)
guard(s, rows=9)
s.dust(
    lambda f: [(r.uniform(-16, 12), 126 - 0.38 * f, 0.5) for _ in range(2)], 1.6, density=0.22, color=(1.4, 1.05, 0.74)
)
s.spot(tuple(b.chop), (4, 6, 5), (1, 0.84, 0.60), 260, 3)
blur(s, 2.2)
