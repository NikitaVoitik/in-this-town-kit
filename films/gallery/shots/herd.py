"""A crowd in which everybody goes his own way: a wedge of Spartans, three of them fly."""

import numpy as np
from library.armies.herd import ROWS, Herd

s.sun("afternoon", face="enemy", fill=1.7)
s.air()
s.move(((8, -4, 10), (0, 24, 3)), ((7, -6, 9), (0, 20, 3)), lens=32)  # first, a Herd needs to know
x, y = ROWS(14, 8, (0, 40), dx=4.6, dy=5.2, jitter=0.8)
f = np.arange(s.n + 1)[:, None]
speed = np.random.default_rng(1).uniform(0.34, 0.5, len(x))
herd = Herd(s, "Spartan", x + 0.06 * f * np.sign(x), y - speed * f)
for i, frame in ((6, 10), (8, 14), (4, 18)):
    herd.fling(i, frame, (0.1 * (i - 6), 0.5, 0.8), (0.2, 0.05), floor=0.3)
herd.put()
s.dust(lambda f: [(x, 34 - 0.4 * f, 0.4) for x in (-12, -4, 4, 12)] if f % 3 == 0 else [], 2.4)
