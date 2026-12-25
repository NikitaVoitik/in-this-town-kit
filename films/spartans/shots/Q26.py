"""'But take from them everything!' He runs in front, the whole wall behind him, every spear levelled, straight at us."""

import numpy as np
from films.spartans.stage.caesar import F
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd
from library.people.greeks.kings import arms, leonidas, upright
from library.people.running import run

T0, V0 = 9, 0.46
D = [0.0]
for f in range(1, s.n + 3):
    D.append(D[-1] + V0 * min(1, max(0, (f - T0) / 6)))
Y = lambda f: 30 - D[min(len(D) - 1, int(f))]
s.mark_f(1, (3.0, 18.6, 5.2), (0, 30, 5.3), 40)
s.mark_f(T0 + 4, (3.0, 18.0, 5.0), (0, 30, 5.2), 39)
s.mark_f(s.n, (5.4, Y(s.n) - 15.6, 6.2), (-0.6, Y(s.n), 4.6), 29)
narrows(s, "day", clear=[(-26, 26, -60, 120)], fine=[(-24, 24, -14, 44, 0.45)], focus=(50, 20))
f = F(s)
r = np.random.default_rng(9)
X, Y0 = ROWS(20, 15, (0, 34.2), 0, 2.2, 3.2)
row = np.arange(300) // 20
t0 = T0 + 1 + (Y0 - 34) * 0.10 + r.uniform(0, 2.5, 300)
t = np.maximum(0, f - t0)
v = V0 * r.uniform(0.98, 1.06, 300)
L = Herd(
    s,
    "Spartan",
    X + r.uniform(-0.4, 0.4, 300) * np.clip(t / 10, 0, 1),
    Y0 - v * np.where(t < 6, t * t / 12, t - 3),
    0.0,
    "wall",
)
L.mode[:] = np.where(t <= 0, np.where(row == 0, "wall", "wall2"), "charge")
L.phase = np.where(t > 0, L.phase * 0 + (t * 0.062 + r.uniform(0, 1, 300)), L.phase)
L.put(hero=24, flag=None)
a = leonidas(s, (0, 30, 0), 0.0, "fierce", wind=0.4)
run(
    s,
    a,
    lambda f: (0, Y(f)),
    step=2.3,
    fwd=46,
    back=30,
    knee=70,
    bounce=0.24,
    waddle=4,
    lean=10,
    twist=5,
    pump=0,
    arms=(),
    top=V0,
    turn=lambda f: 0.05,
)
arms(s, a, right=(-1.9, -0.4, 1.3), f=1)
upright(s, a, "spear", (1, (0.02, -1, 0.20)), (s.n, (0.02, -1, 0.10)))
s.dust(lambda f: [(x, Y(f) + 4, 0.4) for x in range(-16, 17, 6)] if f % 5 == 1 and f > T0 else [], 2.4, density=0.35)
s.spot((0, 24, 6.4), (4, -9, 2), (1, 0.84, 0.66), 420, 4)
