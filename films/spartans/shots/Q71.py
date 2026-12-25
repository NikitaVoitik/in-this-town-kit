"""The smoke opens. All his men lie on the ground, one is still standing. He screams it, then he lowers his spear at us."""

import random

from films.spartans.stage.common import blur, fr
from films.spartans.stage.ground import ground
from films.spartans.stage.last_stand import beaten, last
from library.effects.smoke import Smoke
from library.people.greeks.kings import arms, leonidas

s.mark_f(1, (3.4, -15.5, 3.2), (0, 0, 4.6), 28)
s.mark_f(27, (2.6, -11.0, 3.8), (0, 0, 5.3), 34)
s.mark_f(54, (1.9, -8.8, 4.3), (0, 0, 5.8), 39)
s.mark_f(s.n, (1.8, -9.6, 4.0), (0, -0.4, 5.2), 35)
last(s, near=(2, -6, 14))
a = leonidas(s, (0, 0, ground(0, 0)), 0.16, "fierce", wind=0.45)
arms(s, a, right=(-1.9, -0.5, 1.4), f=1)
arms(s, a, right=(-1.9, -0.5, 1.4), f=18)
arms(s, a, right=(-2.0, 0.2, 2.6), f=29)
arms(s, a, right=(-2.0, 0.2, 2.6), f=52)
a.aims["spear"] = (-0.02, -1, -0.10)
arms(s, a, right=(-1.75, 0.35, 2.5), f=61)
s.gesture(
    a,
    (0, 18, 0, 0),
    (fr(s, 6), 14, 0, 0),
    (fr(s, 15), 4, 0, 0),
    (fr(s, 29), -13, 0, 0),
    (fr(s, 50), -14, 0, 4),
    (fr(s, 60), 6, 0, 0),
    (1, 8, 0, 0),
)
s.gesture(a, (0, 0, 0, 0), (fr(s, 52), 0, 0, 0), (fr(s, 62), 10, 0, -6), (1, 12, 0, -8), bone="UpperTorso")
beaten(s, 210, clear=[(-1, 6, -20, 0), (-3, 7, -8, -1)], box=(-20, 20, -9, 46))
r = random.Random(8)
S = Smoke(s, lit=(1.0, 0.86, 0.70), dark=(0.50, 0.42, 0.46), power=1.15)
for _i in range(46):
    x = r.uniform(-20, 20)
    y = r.uniform(-6, 30)
    k = 1 if x > 0 else -1
    mid = abs(x) < 8 and y < 5
    S.add(
        (x * 0.7, y, r.uniform(1.5, 8)),
        r.uniform(4.5, 8),
        vel=(k * r.uniform(0.05, 0.14), 0.03, 0.02),
        grow=0.01,
        thick=0.55 if mid else 0.5,
        a0=1,
        a1=0.0 if mid else 0.4,
        t0=0,
        t1=1,
        life=20 if mid else 1e6,
        birth=0 if mid else -999,
    )
S.done()
s.spot((0, 0, 6.4), (5, -7, 2), (1, 0.78, 0.54), 520, 4)
s.spot((0, 0, 6.4), (-6, 8, 6), (1, 0.60, 0.34), 1400, 3)
s.motes(46, (-10, 10, -8, 12, 1, 12), (0.05, 0, 0.05), 0.06, color=(1, 0.5, 0.16), seed=5, power=2.4)
s.shake(29, 54, 0.14)
blur(s, 3.2)
