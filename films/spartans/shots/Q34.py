"""The storm takes them, close: lightning, the ship breaks in the middle, the bow rears up as high as a house, stands there, and goes under."""

import random
from math import pi

from films.spartans.stage.fleet import break_up, fleet, lightning, ship
from films.spartans.stage.ground import SEA
from films.spartans.stage.road import narrows
from films.spartans.stage.wreck import sink_halves

CR = 5
s.mark_f(1, (246, -190, 1.0), (292, -124, 13), 25)
s.mark_f(CR, (246, -190, 1.0), (292, -124, 13), 25)
s.mark_f(16, (244, -192, 2.0), (284, -128, 19), 25)
s.mark_f(s.n, (245, -191, 2.4), (284, -128, 5), 25)
narrows(s, "storm", focus=(270, -150), parts=("sea",), look=dict(exposure=0.72))
a = ship(s, (300, -120), yaw=-pi / 2 + 0.50, kind=1, seed=1, bob=1.5, rowing=False)
sink_halves(s, a, CR, side=-1)
b = ship(s, (392, -40), yaw=-pi / 2 - 0.2, kind=2, seed=2, bob=1.4, rowing=False)
sink_halves(s, b, -4, up=48, side=1, seed=3)
c = ship(s, (396, -150), yaw=-pi / 2, kind=0, seed=5, bob=1.4)
break_up(s, c, 3, length=26, side=1, delay=2)
fleet(s, 1000, skip=lambda x, y: x < 460 and -270 < y < 30, sink=(-30, 50), calm=1.6)
lightning(s, (3, 17), at=(560, 60))
s.dust(
    lambda f: (
        [
            (
                292 + random.Random(f * 9 + j).uniform(-9, 9),
                -124 + random.Random(f * 7 + j).uniform(-8, 8),
                SEA + random.Random(f * 5 + j).uniform(0, 8),
            )
            for j in range(6)
        ]
        if CR <= f <= CR + 5 or f % 3 == 0 and f > CR + 5
        else []
    ),
    6.5,
    density=0.62,
    rise=0.30,
    color=(1.0, 1.08, 1.12),
    life=16,
    grow=1.7,
)
o = s.rain((236, 300, -181, -118, -14, 44), 1300, power=0.5, seed=2)
s.spot((290, -126, 14), (-46, -62, 24), (0.80, 1, 0.95), 26000, 14)
s.shake(CR, CR + 12, 0.9)
