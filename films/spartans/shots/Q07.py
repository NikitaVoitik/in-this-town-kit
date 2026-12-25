"""Over their shoulders: the new place. A mountain, a road, the sea, and two banners as tall as houses."""

from films.spartans.stage.common import N_, REST, SOUTH_SUN, kid, nap, wall
from films.spartans.stage.road import narrows

s.mark_f(1, (-13.0, -161, -1.0), (-7.0, -40, 14), 36)
s.mark_f(s.n, (-13.0, -166, 3.0), (-8.5, -40, 16), 30)
narrows(s, "day", clear=[(-24, 26, -170, -60)], near=(-10, -140, 26), look=SOUTH_SUN, drop=11)
n = nap(s, -14.6, -138, N_ + 0.10)
s.gesture(n, (0, 0, 0, 6), (1, -4, 0, -4))
h = kid(s, "Hero", -9.3, -138.6, N_ - 0.06, mood="neutral", **REST)
s.gesture(h, (0, 4, 0, 0), (1, -12, 0, 6))
wall(s)
s.spot((-12, -138, -1), (3, -9, 2), (1, 0.84, 0.66), 700, 4)
