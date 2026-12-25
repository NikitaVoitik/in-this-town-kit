"""And all the others: from above the masts the whole fleet goes down, ships on their side, bows in the air, white water where they were."""

import random
from math import hypot, pi

from films.spartans.stage.fleet import break_up, fleet, lightning, ship
from films.spartans.stage.ground import SEA
from films.spartans.stage.road import narrows
from films.spartans.stage.wreck import sink_halves

s.mark_f(1, (196, -330, 66), (400, -40, -26), 25)
s.mark_f(s.n, (214, -306, 58), (412, -30, -30), 25)
narrows(s, "storm", focus=(270, -210), parts=("sea",), look=dict(exposure=0.72))
H = (
    (262, -232, -6, 62, 1),
    (322, -250, -12, 50, -1),
    (300, -150, 2, 66, 1),
    (372, -176, -9, 55, -1),
    (392, -70, 0, 60, 1),
    (470, -130, -5, 58, 1),
)
q = random.Random(5)
for i, (x, y, f0, up, sd) in enumerate(H):
    r = ship(s, (x, y), yaw=-pi / 2 + q.uniform(-0.7, 0.7), kind=i % 4, seed=i, bob=1.4, rowing=False)
    if i % 3 == 1:
        break_up(s, r, 1, length=26, side=sd, delay=0)
    else:
        sink_halves(s, r, f0, up=up, side=sd, seed=i, rise=11, hold=8, fall=20)
near = lambda x, y: any(hypot(x - a, y - b) < 62 for a, b, *_ in H) or x < 236 and y < -190
fleet(s, 1000, skip=near, sink=(-46, 34), calm=1.7, gap=(60, 104))
lightning(s, (4, 15), at=(700, 260))
s.dust(
    lambda f: (
        [
            (x + random.Random(f + 31 * i).uniform(-16, 16), y + random.Random(f + 17 * i).uniform(-16, 16), SEA + 1)
            for i, (x, y, *_) in enumerate(H)
        ]
        if f % 2
        else []
    ),
    7.5,
    density=0.5,
    rise=0.16,
    color=(1.0, 1.08, 1.12),
    life=20,
    grow=1.7,
)
o = s.rain((188, 262, -294, -262, 30, 78), 1100, power=0.5, seed=3)
