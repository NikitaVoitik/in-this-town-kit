"""It is quiet. From behind him: Leonidas is the only one still on his feet, all his men lie round him, and in front of him stands the whole French army. He looks to one side, to the other. Nobody."""

import random

from films.spartans.stage.common import N_, fr
from films.spartans.stage.ground import ground
from films.spartans.stage.last_stand import beaten, last
from library.armies.herd import ROWS, Herd
from library.effects.smoke import Smoke
from library.people.greeks.kings import arms, leonidas

s.mark_f(1, (4.6, 15.5, 11.6), (-0.4, -9, 2.2), 27)
s.mark_f(s.n, (3.8, 12.6, 10.2), (-0.4, -9, 2.6), 28)
last(s, near=(0, 2, 16))
a = leonidas(s, (0, 0, ground(0, 0)), 0.10, "neutral", wind=0.6)
arms(s, a, right=(-1.9, -0.5, 1.2), left=(1.7, -0.5, 0.3))
s.gesture(a, (0, 6, 0, 62), (fr(s, 8), 8, 0, 66), (fr(s, 17), 4, 0, -56), (1, 8, 0, -64))
s.gesture(a, (0, 6, 0, 16), (fr(s, 8), 6, 0, 18), (fr(s, 17), 5, 0, -14), (1, 6, 0, -16), bone="UpperTorso")
beaten(s, 230, clear=[(-2.6, 2.6, -3, 3), (1.6, 7, 8, 18)], box=(-20, 20, -8, 40))
X, Y = ROWS(13, 14, (0, -16), 0, 3.1, 3.7, 0.08)
Y = 2 * -16 - Y
G = Herd(s, "Guard", X, Y, N_, "level")
G.phase[:] = 0
G.put(hero=44, flag=lambda i: i in (32, 45, 71, 84))
S = Smoke(s, lit=(1.0, 0.86, 0.70), dark=(0.50, 0.42, 0.46), power=1.15)
r = random.Random(3)
S.bank([(r.uniform(-24, 24), r.uniform(-64, -44), r.uniform(1, 7)) for _ in range(26)], 6.5, 0.45)
S.done()
s.motes(30, (-10, 10, -10, 12, 1, 10), (0.05, 0, 0.05), 0.06, color=(1, 0.5, 0.16), seed=5, power=2.0)
s.spot((0, 0, 6), (6, 8, 5), (1, 0.74, 0.48), 900, 4)
