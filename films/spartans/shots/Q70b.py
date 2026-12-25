"""His face. He has seen it: he is the last one. He lowers his head and shuts his eyes. Then they open, and he takes the shield up again."""

import random

from films.spartans.stage.common import blur, fr
from films.spartans.stage.ground import ground
from films.spartans.stage.last_stand import beaten, last
from library.effects.smoke import Smoke
from library.people.greeks.formations import act
from library.people.greeks.kings import arms, leonidas

A = 9
B = 21
s.mark_f(1, (0.9, -9.4, 5.0), (0, 0, 5.75), 44)
s.mark_f(s.n, (0.7, -7.4, 5.0), (0, 0, 5.7), 46)
last(s, near=(2, -6, 14))
a = leonidas(s, (0, 0, ground(0, 0)), 0.10, "neutral", wind=0.4)
act(s, a, (1, "neutral"), (A + 2, "shut"), (B, "fierce"))
arms(s, a, right=(-1.9, -0.5, 1.2), left=(1.7, -0.5, 0.2), f=1)
arms(s, a, right=(-1.9, -0.5, 1.2), left=(1.7, -0.5, 0.2), f=B - 1)
arms(s, a, right=(-1.9, -0.6, 1.6), left=(1.42, -0.92, 0.9), f=B + 7)
s.gesture(
    a,
    (0, 6, 0, -40),
    (fr(s, 4), 8, 0, -36),
    (fr(s, A + 3), 24, 0, -4),
    (fr(s, B - 1), 26, 0, 0),
    (fr(s, B + 5), 13, 0, 0),
    (1, 15, 0, 0),
)
s.gesture(
    a,
    (0, 4, 0, -10),
    (fr(s, A + 3), 13, 0, 0),
    (fr(s, B - 1), 14, 0, 0),
    (fr(s, B + 6), -2, 0, 0),
    (1, 0, 0, 0),
    bone="UpperTorso",
)
beaten(s, 210, clear=[(-1, 6, -20, 0), (-3, 7, -8, -1)], box=(-20, 20, -9, 46))
S = Smoke(s, lit=(1.0, 0.86, 0.70), dark=(0.50, 0.42, 0.46), power=1.15)
r = random.Random(8)
S.bank([(r.uniform(-24, 24), r.uniform(12, 34), r.uniform(1, 7)) for _ in range(24)], 6.5, 0.4)
S.done()
s.spot((0, 0, 6.4), (5, -7, 2), (1, 0.78, 0.54), 520, 4)
s.spot((0, 0, 6.4), (-6, 8, 6), (1, 0.60, 0.34), 1400, 3)
s.motes(40, (-6, 6, -7, 8, 2, 10), (0.05, 0, 0.05), 0.05, color=(1, 0.5, 0.16), seed=5, power=2.2)
blur(s, 2.4)
