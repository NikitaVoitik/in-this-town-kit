"""They run away from us. Then three hundred men stop, turn as one, and the shields close with one bang."""

import numpy as np
from films.spartans.stage.caesar import F
from films.spartans.stage.common import N_
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd, smooth

T0 = 17
s.mark_f(1, (-4.5, 2.5, 3.4), (-0.5, 24, 4.0), 30)
s.mark_f(T0, (-3.6, 13.0, 3.6), (0, 34, 3.8), 30)
s.mark_f(s.n, (-1.6, 17.2, 4.2), (0, 34, 3.9), 32)
narrows(s, "day", clear=[(-26, 26, -30, 120)], fine=[(-24, 24, 0, 56, 0.4)], focus=(50, 30))
f = F(s)
r = np.random.default_rng(7)
X, Y = ROWS(20, 15, (0, 31), 0, 2.2, 3.2)
mess = r.uniform(-1, 1, 300) * 1.4
off = r.uniform(-1.6, 1.6, 300)
t = np.minimum(f - T0, 0)
k = smooth((f - 4) / 18)
d = T0 + r.uniform(-1.5, 1.5, 300) + (Y - 31) * 0.03
v = 0.66
yy = Y + v * np.minimum(f - d, 0) + mess * (1 - k)
xx = X + off * (1 - k)
L = Herd(s, "Spartan", xx, yy, 0.0, "run")
L.mode[:] = np.where(f < d, "run", np.where(f < d + 12, "turn", "wall"))
L.yaw = np.where(L.mode == "run", N_, 0.0) + 0 * L.yaw
L.phase = np.where(L.mode == "turn", np.clip((f - d) / 12, 0, 0.99), L.phase)
L.put(hero=26, flag=None)
s.dust(
    lambda f: (
        [(x, 29.5 - max(0, T0 - f) * 0.6, 0.35) for x in range(-16, 17, 4)]
        if f in (4, 8, 12)
        else [(x, 28.6, 0.4) for x in range(-18, 19, 3)]
        if f in (T0 + 3, T0 + 5)
        else []
    ),
    2.0,
    density=0.5,
)
s.shake(T0 + 11, T0 + 18, 0.32)
