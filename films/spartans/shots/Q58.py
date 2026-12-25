"""Flat on his stomach, head over the edge: 'Sir'. Cut. Past his head straight down into the camp: at the table they have jumped up, they point at us, all the others walk to the wall."""

from math import cos, pi, sin

import numpy as np
from engine.anim import key
from films.spartans.stage.breakfast import B0
from films.spartans.stage.common import fr
from films.spartans.stage.last_stand import drifts
from films.spartans.stage.ledge import LZ, ledge
from films.spartans.stage.things import breakfast
from library.armies.herd import Herd
from mathutils import Vector as V

C = 15
X0, Y0, A = -69.4, 35.6, 2.56
D = V((sin(A), -cos(A), 0))
H_ = V((X0, Y0, 0)) + D * 5.0
s.mark_f(1, tuple(H_ + D * 4.6 + V((1.6, -1.2, LZ - 1.6))), tuple(H_ + V((0, 0, LZ + 1.5))), 30)
s.mark_f(C - 1, tuple(H_ + D * 4.1 + V((1.4, -1.1, LZ - 1.3))), tuple(H_ + V((0, 0, LZ + 1.5))), 31)
s.mark_f(C, (-69.8, 30.6, 116.4), (-29, 90, 60), 32)
s.mark_f(s.n, (-67.8, 33.0, 114.0), (-27, 94, 53), 43)
G = ledge(
    s, skip=(3, 8, 9), crew=(5, 6, 7), wall_=False, near=(-70, 38, 14), parts=("land", "sea", "plants", "rocks", "camp")
)
h = s.actor("Hero", (X0, Y0, LZ + 1.0), A, mood="scared", right_hand=(-1.3, -0.9, 3.1), left_hand=(1.3, -0.9, 3.1))
key(h.root, 1, rotation_euler=(pi / 2 - 0.06, 0, 0))
s.gesture(
    h, (0, -50, 0, -24), (fr(s, 4), -62, 0, 16), (fr(s, C - 1), -60, 0, 20), (fr(s, C), -16, 0, 0), (1, -10, 0, 0)
)
b = breakfast(s, B0, 0.0, n=9)
f = np.arange(1, s.n + 2)[:, None]
r = np.random.default_rng(5)
P = [(x + r.uniform(-0.4, 0.4), y + (2.4 if y > 134 else -2.4) + r.uniform(-0.5, 0.5)) for x, y, z, a in b.seats]
g = Herd(
    s,
    "Spartan 1 bare",
    np.array([p[0] for p in P]),
    np.array([p[1] for p in P]),
    np.tile(r.uniform(-0.25, 0.25, len(P)), (s.n + 1, 1)),
    "see",
)
g.clock("see", C - 30 + r.integers(0, 14, len(P)))
g.put(hero=0)
m = 110
x0 = r.uniform(-34, 16, m)
y0 = r.uniform(70, 158, m)
ok = ~((np.abs(x0 + 8) < 19) & (np.abs(y0 - 134) < 8))
x0, y0 = x0[ok], y0[ok]
R0 = Herd(s, "Spartan", x0 - x0 * 0.003 * f, y0 - 0.36 * f, 0.0, "march")
R0.put(hero=0)
drifts(s, [(-76, 40, 5), (-80, 33, 6), (-72.5, 42.5, 3), (-77, 30, 4)])
s.spot(tuple(H_ + V((0, 0, LZ + 2))), (5, 1, 2), (1, 0.82, 0.60), 260, 3)
