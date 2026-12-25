"""The smoke goes. The wall stands exactly as before, and a hundred cannonballs lie in front of it."""

import random

from engine.anim import key, object_in
from films.spartans.stage.common import ball, wall
from films.spartans.stage.road import narrows

s.mark_f(1, (0.5, -27, 5.2), (0, 0, 4.2), 32)
s.mark_f(s.n, (0.3, -22.5, 4.8), (0, 0, 4.2), 32)
narrows(s, "day", clear=[(-24, 24, -60, 60)], fine=[(-24, 24, -30, 14, 0.4)])
wall(s, hero=5)
r = random.Random(8)
me = ball(0.5)
for _i in range(46):
    o = object_in("Ball", me)
    o.location = (r.uniform(-19, 19), -(r.uniform(3.6, 14) ** 1.0), 0.45)
q = random.Random(3)
P = [(q.uniform(-20, 20), q.uniform(-14, -3), q.uniform(1, 6)) for _ in range(34)]
for _i, p in enumerate(P):
    o = object_in("Smoke going", s.puff if hasattr(s, "puff") else (s.dust(lambda f: [], 1), s.puff)[1])
    o.visible_shadow = False
    c = o.constraints.new("COPY_ROTATION")
    c.target = s.cam
    z = q.uniform(5, 8)
    sd = 1 if p[0] > 0 else -1
    for f, a, sc in ((1, 0.85, 1), (8, 0.62, 1.15), (18, 0.22, 1.35), (28, 0, 1.6)):
        key(
            o,
            f,
            location=(p[0] + sd * (f - 1) * 0.34, p[1] - f * 0.03, p[2] + f * 0.07),
            scale=(z * sc, z * sc * 0.8, 1),
            color=(0.90, 0.83, 0.74, a),
        )
