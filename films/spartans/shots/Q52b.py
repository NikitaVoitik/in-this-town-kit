"""The snow has turned into powder smoke. It opens: the same man, the same pose, but the sky burns: Marengo."""

import random

from engine.anim import object_in
from films.spartans.stage import road
from films.spartans.stage.common import N_, blur
from films.spartans.stage.marengo import plain, village
from library.armies import gunners
from library.armies.herd import ROWS, Herd
from library.effects.gunfire import fire
from library.effects.smoke import Smoke

X, Y = 1.5, 0.0
s.mark_f(1, (3.6, 9.2, 4.5), (X, Y, 4.5), 43)
s.mark_f(12, (3.8, 10.4, 4.6), (X, Y, 4.8), 40)
s.mark_f(s.n, (5.4, 17.5, 6.6), (X - 0.6, Y - 6, 5.6), 33)
plain(s, "embers", exposure=0.32)
n = s.actor("Napoleon", (X, Y, s.z(X, Y)), N_ - 0.10)
s.gesture(n, (0, 0, 0, -4), (1, -5, 0, 6))
village(s, [(-34, -66, 2.9, 0), (-58, -84, 2.6, 1), (30, -72, -2.8, 2), (54, -90, -2.6, 4)])
S = Smoke(s, lit=(1.0, 0.80, 0.60), dark=(0.42, 0.30, 0.38), power=1.05)
for i, (x, y, t) in enumerate(((-6.8, -11, 10), (9.6, -13, 17), (-17, -14, 24), (20, -17, 29))):
    o = object_in(f"Gun {i}", road.cannon(0, i < 2))
    o.location = (x, y, s.z(x, y))
    o.rotation_euler.z = N_
    fire(s, (o, x, y, N_), t, S, 1.15, 9000, seed=i)
    for pose, dx, dy, tw in gunners.CREW[:3]:
        a, b = gunners.local(x, y, N_, -dx, dy)
        q = object_in("Gunner", gunners.gunner("French", pose, i < 2))
        q.location = (a, b, s.z(a, b))
        q.rotation_euler.z = N_ + tw
S.veil(((-1, 1.0), (4, 0.0)), n=30, d=(2.5, 7.0), size=0.66, thick=1.0, hole=(0, 0.1), spread=4)
S.bank([(x, y, s.z(x, y) + 2) for x in range(-46, 50, 9) for y in (-24, -46)], 5.0, 0.42)
S.done()
R_ = random.Random(3)
for x0, y0 in ((-26, -34), (14, -36), (-46, -58), (0, -60), (44, -56)):
    A, B = ROWS(9, 5, (x0, y0), N_, 3.4, 4.0, 0.3, seed=int(x0) + 60)
    H = Herd(s, "French", A, B, N_, "stand")
    H.put(hero=26, flag=lambda i: i in (13, 31), z=s.z)
s.spot((X, Y, 5.2), (4, 7, 2), (1, 0.74, 0.48), 260, 3)
s.motes(60, (-14, 14, -20, 8, 1, 14), (0.06, 0, 0.05), 0.06, color=(1, 0.42, 0.10), seed=5, power=2.4)
s.shake(11, s.n, 0.16)
blur(s, 2.4)
