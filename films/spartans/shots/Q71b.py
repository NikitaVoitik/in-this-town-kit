"""He runs at them alone and leaps: over the bayonets of the first rank, shield first, spear drawn back, the red cloak behind him, into the middle of the Guard."""

import random
from math import pi, sin

from films.spartans.stage.common import N_
from films.spartans.stage.ground import ground
from films.spartans.stage.last_stand import beaten, last
from library.armies.herd import ROWS, Herd
from library.effects.smoke import Smoke
from library.people.greeks.kings import arms, leonidas
from library.people.running import run

CX = 4.65
s.mark_f(1, (CX, -22.5, 3.0), (0.6, 0, 5.0), 26)
s.mark_f(12, (CX, -22.3, 2.9), (0.6, -4, 6.6), 25)
s.mark_f(20, (CX, -22.2, 2.8), (0.5, -7.5, 9.6), 25)
s.mark_f(29, (CX, -22.4, 3.0), (0.3, -12, 7.0), 25)
s.mark_f(s.n, (CX, -23.0, 3.4), (0.2, -14, 4.6), 26)
last(s, near=(0, -10, 16))
J0, J1 = 8, 30
Y_ = lambda f: 5.0 - 0.69 * (min(f, J1) - 1) - 0.10 * max(0, f - J1)
hop = lambda f: 7.6 * sin(pi * min(1, max(0, (f - J0) / (J1 - J0)))) ** 0.9
a = leonidas(s, (0, 5, ground(0, 5)), 0, "fierce", wind=1.0)
a.aims.update(spear=(-0.04, -1, -0.30), shield=(0.75, -0.8, 0.05))
arms(s, a, right=(-1.8, 0.45, 2.8), left=(2.15, -0.75, 0.95))
run(
    s,
    a,
    lambda f: (0.0, Y_(f)),
    step=2.5,
    fwd=62,
    back=44,
    lean=13,
    twist=5,
    waddle=2,
    arms=(),
    extra=hop,
    ground=lambda x, y: ground(x, y),
    head=lambda f: (-10, 0, 0),
    turn=lambda f: 0.0,
)
X, Y = ROWS(13, 4, (0, -12), 0, 3.1, 3.7, 0.06)
Y = 2 * -12 - Y
G = Herd(s, "Guard", X, Y, N_, "level")
L0 = lambda i, x, k: abs(X[i] - x) < 1.2 and i // 13 == k
for i in range(len(X)):
    k = i // 13
    x = X[i]
    if k >= 2 and abs(x - CX) < 3.4 or k == 1 and abs(x - 4.65) < 2.6 or k == 0 and abs(x - 3.1) < 1.2 or k == 3:
        G.hide(i, 1)
    elif k == 0 and abs(x) < 1.2:
        G.fling(i, 27, (-0.10, -0.16, 0.30), spin=(-0.12, 0.02), floor=0.2)
    elif k == 1 and abs(x) < 1.2:
        G.fling(i, 29, (-0.12, -0.30, 0.34), spin=(-0.14, 0.03), floor=0.2)
    elif k == 1 and abs(x + 3.1) < 1.2:
        G.fling(i, 31, (-0.34, -0.14, 0.30), spin=(-0.06, -0.13), floor=0.2)
G.put(hero=40)
beaten(s, 110, clear=[(-3, 3, -8, 8)])
s.dust(
    lambda f: [(random.Random(f + j).uniform(-2.5, 2.5), Y_(J1), 0.4) for j in range(5)] if f in (J1, J1 + 1) else [],
    2.6,
    density=0.6,
    color=(1.2, 0.95, 0.7),
)
S = Smoke(s, lit=(1.0, 0.86, 0.70), dark=(0.50, 0.42, 0.46), power=1.15)
r = random.Random(3)
S.bank([(r.uniform(-24, 24), r.uniform(12, 40), r.uniform(1, 7)) for _ in range(30)], 6.5, 0.5)
S.done()
s.spot((0, -7, 11), (5, -11, -1), (1, 0.82, 0.58), 1500, 5)
s.spot((0, -7, 11), (-7, 9, 6), (1, 0.60, 0.34), 2600, 4)
s.shake(J1, J1 + 7, 0.4)
s.motes(30, (-8, 8, -16, 6, 1, 14), (0.05, 0, 0.05), 0.06, color=(1, 0.5, 0.16), seed=5, power=2.4)
