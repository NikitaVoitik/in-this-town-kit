"""While some eat, others guard the road.

guard(s, rows=7)     140 men across the road, y 0 to 20, facing south, shields closed
loose(s, n)          men with their bowls round the fires, north and west of the table"""

import random
from math import atan2, cos, hypot, sin

import numpy as np

from films.spartans.stage.common import wall
from library.armies.herd import Herd


def guard(s, rows=7, hero=0):
    return wall(s, rows=rows, hero=hero)


def loose(s, n=44, seed=6, box=((-34, 22, 146, 170), (-44, -28, 118, 146), (14, 30, 112, 140)), clear=()):
    q = random.Random(seed)
    P = []
    while len(P) < n:
        b = box[len(P) % len(box)]
        cx, cy = q.uniform(b[0], b[1]), q.uniform(b[2], b[3])
        for _k in range(q.randint(2, 4)):
            a = q.uniform(0, 6.3)
            x, y = cx + 2.6 * cos(a), cy + 2.6 * sin(a)
            if not any(x0 < x < x1 and y0 < y < y1 for x0, x1, y0, y1 in clear) and all(
                hypot(x - u, y - v) > 2.6 for u, v, _ in P
            ):
                P.append((x, y, atan2(cx - x, -(cy - y))))
    h = Herd(
        s,
        "Spartan 2 bare",
        np.array([p[0] for p in P]),
        np.array([p[1] for p in P]),
        np.array([[p[2] for p in P]] * (s.n + 1)),
        "stand",
    )
    h.put(hero=34)
    return h
