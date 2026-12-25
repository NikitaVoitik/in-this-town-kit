"""The mountain top, empty. A blue block comes down on it."""

from math import pi

from engine.anim import key
from films.spartans.stage.common import N_, blur, nap
from films.spartans.stage.ground import PATH
from films.spartans.stage.road import narrows
from films.spartans.stage.table import TX, TY, table
from films.spartans.stage.things import block, toy_ship
from mathutils import Vector as V

narrows(s, "day", clear=[(-46, 24, -170, -112)], near=None, look=dict(sunway=(-0.50, 0.42, -0.62)))
t = table(s)
LAND = 24
block(t, 0, 2, "red", 2)
toy_ship(t, 74, -92, -1.4, 82, 1.2)
e = PATH[34]
block(t, e[0], e[1], "red", 1)
x, y = -112, -8
b = block(t, x, y, "blue", 1, pi / 2)
L0 = V(b.location)
for f, z in ((1, 1.5), (LAND - 9, 1.5), (LAND - 2, 0.10), (LAND, 0), (LAND + 2, 0.03), (LAND + 4, 0)):
    key(b, f, location=L0 + V((0, 0, z)))
v = t.spot(x, y)
s.mark_f(1, tuple(v + V((-1.5, -2.5, 1.5))), tuple(v + V((0.1, 0.1, -0.2))), 34)
s.mark_f(s.n, tuple(v + V((-0.7, -2.2, 0.85))), tuple(v + V((0.15, 0, 0.02))), 36)
s.spot(tuple(v), (-3, -3, 6), (1, 0.88, 0.72), 120, 2)
s.cam.data.clip_start = 0.02
blur(s, 5)
s.shake(LAND, LAND + 5, 0.02)
n = nap(s, TX - 1.2, TY - 4.0, N_ + 0.04)
