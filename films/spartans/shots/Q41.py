"""One slow flight over the model: the red block on the road, the ship tipped over in the sea, the red block on the path."""

from math import atan2, pi

from films.spartans.stage.common import blur
from films.spartans.stage.ground import PATH
from films.spartans.stage.road import narrows
from films.spartans.stage.table import table
from films.spartans.stage.things import block, toy_ship
from mathutils import Vector as V

narrows(s, "day", clear=[(-46, 24, -170, -112)], near=None, look=dict(sunway=(-0.50, 0.42, -0.62)))
t = table(s)
W = lambda c, k=0: next((w["start"] for i, w in enumerate(c) if i == k), 0)
q = [w for w in s.spec["cues"]]
f0 = s.spec["start"]
FR = [round(w["start"] * 24 - f0) + 1 for w in q]
A, B, C = 1, FR[4] if len(FR) > 4 else 32, FR[8] if len(FR) > 8 else 62
block(t, 0, 2, "red", 2)
block(t, -14, -135, "blue", 2)
toy_ship(t, 74, -92, -1.4, 82, 1.2)
toy_ship(t, 92, -30, -1.9, 74)
toy_ship(t, 96, -140, -1.1, 86, 0.9)
p = PATH[40]
e = PATH[34]
block(t, e[0], e[1], "red", 1, atan2(e[1] - PATH[33][1], e[0] - PATH[33][0]) + pi / 2)
block(t, -9, -62, "white", 1, 0.9)


def look(x, y, d=(0, -2.1, 1.9)):
    v = t.spot(x, y)
    return tuple(v + V(d)), tuple(v)


for f, x, y, d, L in (
    (1, -4, -4, (0.5, -2.3, 1.7), 36),
    (B - 7, -2, 0, (0.45, -2.0, 1.6), 36),
    (B + 5, 72, -88, (-0.3, -2.0, 1.5), 36),
    (C - 8, 76, -84, (-0.4, -1.9, 1.5), 36),
    (C + 6, e[0] + 8, e[1] - 6, (-0.8, 1.7, 1.6), 36),
    (s.n, e[0] + 6, e[1] - 4, (-0.7, 1.6, 1.5), 36),
):
    a, b = look(x, y, d)
    s.mark_f(f, a, b, L)
s.spot(tuple(t.spot(-80, 0)), (-3, -3, 6), (1, 0.88, 0.72), 120, 2)
s.cam.data.clip_start = 0.02
blur(s, 5)
