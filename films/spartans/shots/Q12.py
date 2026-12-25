"""Every cannon he has, in one row. He stands at the first one and does not blink. They go off one after the other."""

import random

from engine.anim import object_in
from films.spartans.stage import road
from films.spartans.stage.common import N_, REST, SOUTH_SUN, fr, gunners, kid, nap
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from library.effects.gunfire import fire
from library.effects.smoke import Smoke

s.mark_f(1, (45.0, -88.5, 13.5), (20.0, -109.6, 4.4), 28)
s.mark_f(16, (44.4, -88.8, 13.2), (20.0, -109.6, 4.4), 28)
s.mark_f(s.n, (42.6, -89.6, 12.4), (19.5, -109.2, 4.6), 28)
narrows(s, "day", clear=[(-46, 40, -130, -70)], near=(28, -112, 20), look=SOUTH_SUN)
G = [(30.5 - 7.2 * i, -104) for i in range(8)]
T0 = 16
S = Smoke(s, lit=(1.0, 0.97, 0.92), dark=(0.52, 0.52, 0.62), power=1.25)
for i, (x, y) in enumerate(G):
    o = object_in(f"Gun {i}", road.cannon(0, i < 5))
    o.location = (x, y, ground(x, y))
    o.rotation_euler.z = N_
    fire(s, (o, x, y, N_), T0 + 3 * i, S, 1.35, 9000, seed=i)
S.done()
gunners(s, [(x, y, N_) for x, y in G[1:]])
gunners(s, [(*G[0], N_)], crew=(1,))
r = random.Random(3)
s.troops(
    "French",
    300,
    (0, -121, 0),
    16,
    N_,
    "stand",
    spacing=(3.6, 4.2),
    ground=ground,
    flags=lambda g, q, k: q % 4 == 1 and k % 7 == 3,
)
n = nap(s, 28.8, -109.0, N_ - 0.75)
s.gesture(n, (0, 0, 0, 0), (fr(s, T0), 0, 0, 0), (1, -2, 0, -4))
h = kid(s, "Hero", 23.6, -110.8, N_ - 0.75, mood="neutral", **REST)
U = dict(right_hand=(-0.95, -0.45, 2.6), left_hand=(0.95, -0.45, 2.6))
for f, q in ((1, REST), (T0 - 6, REST), (T0 - 2, U), (s.n, U)):
    s.pose_at(h, f, head=(0 if q is REST else 14, 0, 0), **q)
s.mood(h, (1, "neutral"), (T0 - 3, "scared"))
s.spot((28.8, -109, 5), (9, 7, 2), (1, 0.82, 0.62), 520, 4)
s.shake(T0, s.n, 0.28)
