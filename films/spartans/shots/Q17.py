"""He is already back at his map. Behind him Max runs in, stops, waves at us ('Max'), then runs on, and his Romans follow him, rank after rank."""

from math import pi

import numpy as np
from films.spartans.stage.camp import marching_off
from films.spartans.stage.common import E_, N_, kid, nap
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from films.spartans.stage.table import TX, TY, table
from films.spartans.stage.things import block
from library.armies.herd import ROWS, Herd, smooth
from library.people.running import run

s.mark_f(1, (-19.4, -126.0, 11.6), (-14.5, -140.5, 5.9), 28)
s.mark_f(s.n, (-19.0, -126.8, 11.4), (-14.2, -140.5, 6.0), 29)
narrows(s, "day", clear=[(-46, 24, -170, -112)], near=(-14, -136, 16), look=dict(sunway=(-0.45, -0.55, -0.62)))
t = table(s)
block(t, 0, 0, "red", 2)
block(t, -14, -135, "blue", 2)
n = nap(s, TX + 0.2, TY - 4.4, N_ + 0.04)
s.gesture(n, (0, 24, 0, 4), (1, 26, 0, -4))
f = np.arange(1, s.n + 2, dtype=float)[:, None]
m = kid(s, "Max", -30, -148, E_, mood="happy", left_hand=(1.7, -0.8, 3.4), right_hand=(-1.4, -0.6, 0.4))
XX = np.interp(
    np.arange(0, s.n + 4),
    [0, 1, 8, 10, 23, 27, s.n + 3],
    [-23.2, -22.8, -17.6, -17.1, -16.9, -15.8, -15.8 + 0.56 * (s.n - 24)],
)
tw = np.interp(np.arange(0, s.n + 4), [5, 10, 22, 27], [0, 1, 1, 0])
run(
    s,
    m,
    lambda f: (XX[int(f)], -142.6),
    step=1.7,
    fwd=46,
    back=30,
    knee=70,
    bounce=0.24,
    waddle=4,
    lean=8,
    twist=5,
    pump=0,
    arms=(),
    top=0.52,
    ground=ground,
    turn=lambda f: E_ + 0.10 + (pi / 2 + 0.05) * smooth(tw[int(f)]),
)
s.spot((-17.7, -142.6, 7), (3, 9, 2), (1, 0.84, 0.66), 320, 3)
X, Y = ROWS(6, 16, (-29, -159.5), E_, 4.4, 4.6, 0.3)
R = Herd(s, "Roman", X + 0.42 * f, np.broadcast_to(Y, (s.n + 1, len(Y))), E_, "charge")
R.put(hero=34, flag=lambda i: i % 23 == 9)
marching_off(s, at=(-24, -206))
s.spot((TX, TY - 4.4, 7.4), (4, 7, 1.6), (1, 0.84, 0.66), 300, 3)
s.dust(lambda f: [(-30 + 0.6 * f, -150, 0.4)] if f % 4 == 1 else [], 2.2, density=0.35)
