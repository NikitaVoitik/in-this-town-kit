"""Over the crests of the wall: one man with a white flag comes up the empty road. Then from behind him: he alone, and the closed wall."""

from math import sin

from engine.anim import key
from films.spartans.stage.common import N_, wall
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from mathutils import Vector as V

C = 34
s.mark_f(1, (4.2, 6.9, 9.7), (-0.6, -21.5, 3.8), 32)
s.mark_f(C - 1, (3.7, 6.1, 9.5), (-0.6, -21.5, 3.9), 34)
s.mark_f(C, (6.4, -36.5, 7.6), (0.9, -10, 5.7), 28)
s.mark_f(s.n, (5.8, -33.5, 7.0), (0.7, -10, 5.7), 29)
narrows(s, "day", clear=[(-30, 30, -170, 60)], fine=[(-24, 24, -36, 14, 0.4)], drop=11)
wall(s, hero=4)
o = s.one("Truce", (-1.2, -21.5, 0), N_, "stand", 0)
p = V(o.location)
for f in range(1, 13):
    key(o, f, location=(p.x, p.y - 2.2 + 2.2 * min(1, f / 11), 0.18 * abs(sin(f * 0.55)) * (f < 11)))
s.troops(
    "French",
    240,
    (0, -108, 0),
    20,
    N_,
    "stand",
    spacing=(3.6, 4.2),
    ground=ground,
    flags=lambda g, q, k: q % 4 == 1 and k % 7 == 3,
)
s.spot((-1.2, -21, 5), (4, -6, 2), (1, 0.84, 0.66), 320, 3)

s.spot((-1.2, -21, 8), (3, 9, 3), (1, 0.95, 0.90), 1100, 5)
