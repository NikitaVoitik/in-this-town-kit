"""He rides away down the road and does not look back. Behind him the road climbs, and at the top of it, between the mountain and the sea, they cheer: the higher ground. Then the camera leaves them all and goes up to the white top of the mountain, which is higher still."""

from math import cos, sin

import numpy as np
from engine.anim import key, linear
from films.spartans.stage.camp import flat
from films.spartans.stage.cheering import crest, whiter
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from library.armies import cavalry
from library.armies.herd import ROWS, Herd

UP = 38
s.mark_f(1, (12.4, -118.5, 2.2), (-0.6, -60, -4.4), 36)
s.mark_f(UP, (12.0, -131, 2.6), (-1.6, -72, -3.6), 37)
s.mark_f(s.n, (20, -140, 3), (-62, -46, 88), 25)
narrows(s, "day", clear=[(-46, 40, -210, -20)], near=(4, -96, 26), look=dict(sunway=(-0.60, 0.30, -0.60)), drop=11)
whiter(24)
crest(s)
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
n = s.actor("Napoleon", (0, 0, 0))
h = s.actor("Hero", (0, 0, 0), mood="scared")
X = 8.6
RY = -0.20
VV = 0.38
dist = lambda f: VV * (f - 1)
at = lambda f: (X + sin(RY) * dist(f), -89 - cos(RY) * dist(f))
m = cavalry.ride(s, n, h, "gallop", yaw=0, peek=1, phase=lambda f: dist(f) * 1.25 / cavalry.TRAVEL["gallop"])
for f in range(1, s.n + 2):
    key(m.root, f, location=(*at(f), ground(*at(f))), rotation_euler=(0, 0, RY))
linear(m.root)
s.gesture(n, (0, 0, 0, 10), (1, 0, 0, 14))
f = np.arange(1, s.n + 2)[:, None]
r = np.random.default_rng(5)
A = [ROWS(5, 5, (-7.4, -92), 0, 3.5, 4.2, 0.6), ROWS(3, 5, (19.5, -87), 0, 3.4, 4.2, 0.6)]
x = np.concatenate([a[0] for a in A])
y = np.concatenate([2 * -88 - a[1] for a in A])
v = VV + r.uniform(-0.03, 0.04, len(x))
R = Herd(s, "French", x, y - v * (f - 1), 0.0, "charge")
R.put(hero=60, flag=lambda i: i in (12, 32))
s.dust(lambda f: [(at(f)[0], at(f)[1] + 2, ground(*at(f)) + 0.3)] if f % 5 == 1 else [], 2.2, density=0.3)
s.spot((X, -94, -2), (5, -9, 1), (1, 0.84, 0.66), 620, 4)
