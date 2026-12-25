"""Three ranks of the Guard on the road, one breath, one volley into the open side."""

import numpy as np
from films.spartans.stage.common import N_, W_
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd
from library.armies.volley import volley

A = 7
s.mark_f(1, (13.0, -47.0, 21.5), (-1.5, -9, 1.6), 29)
s.mark_f(s.n, (11.5, -43.0, 20.0), (-1.5, -7, 1.8), 29)
narrows(
    s,
    "seven",
    clear=[(-22, 22, -70, 60)],
    fine=[(-24, 24, -46, 12, 0.45)],
    near=(4, -24, 18),
    look=dict(sunway=(-0.80, 0.42, -0.34), exposure=0.10),
)
f = np.arange(1, s.n + 2)[:, None]
r = np.random.default_rng(2)
X, Y = ROWS(13, 5, (-1, -21), 0, 3.1, 3.7, 0.08)
Y = 2 * -21 - Y
G = Herd(s, "Guard", X, Y, N_, "aim")
G.Y -= 0.28 * np.exp(-np.maximum(f - A, 0) * 0.25) * (f >= A) + 0.24 * np.exp(-np.maximum(f - 26, 0) * 0.25) * (f >= 26)
G.put(hero=60, flag=None)
volley(s, [(x, y, N_) for x, y in zip(X[:39], Y[:39])], A, puffs=2, smoke=0.8)
B = 26
volley(s, [(x, y, N_) for x, y in zip(X[13:52], Y[13:52])], B, puffs=1, smoke=0.6, seed=3)
X, Y = ROWS(20, 15, jitter=0.14)
w = Herd(s, "Spartan", X, Y, W_ + r.normal(0, 0.05, 300), "up")
for i in range(300):
    row = i // 20
    if r.random() < (0.72, 0.45, 0.22, 0.08)[row] if row < 4 else False:
        t = A + 2 + int(r.integers(0, 6)) + row
        w.fling(
            i,
            t,
            (r.uniform(-0.05, 0.05), r.uniform(0.20, 0.42), r.uniform(0.28, 0.55)),
            spin=(r.uniform(0.10, 0.18), r.uniform(-0.06, 0.06)),
            floor=0.2,
        )
for i in range(20, 140):
    row = i // 20
    if not w.loose[-1, i] and r.random() < (0, 0.45, 0.40, 0.30, 0.20, 0.12, 0.06)[row]:
        t = B + 2 + int(r.integers(0, 5)) + row
        w.fling(
            i,
            t,
            (r.uniform(-0.05, 0.05), r.uniform(0.20, 0.42), r.uniform(0.28, 0.55)),
            spin=(r.uniform(0.10, 0.18), r.uniform(-0.06, 0.06)),
            floor=0.2,
        )
w.put(hero=40, flag=lambda i: i // 20 in (5, 9) and i % 20 in (3, 10, 16))
s.shake(A, A + 10, 0.3)
s.shake(B, B + 8, 0.22)
