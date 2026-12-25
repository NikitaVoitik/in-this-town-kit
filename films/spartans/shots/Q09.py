"""Eye height, right in front of them. Bronze, eyes in the dark, spear points."""

from films.spartans.stage.common import blur, wall
from films.spartans.stage.road import narrows

s.mark_f(1, (-9.5, -13.6, 4.4), (-4.5, 0, 3.6), 32)
s.mark_f(s.n, (7.5, -11.2, 4.0), (2.6, 0, 3.7), 32)
narrows(s, "day", clear=[(-24, 24, -40, 60)], fine=[(-24, 24, -20, 14, 0.35)])
wall(s, hero=5)
blur(s, 3.5)
s.motes(40, (-14, 14, -10, 4, 0, 9), (0.05, 0, 0.01), 0.05, color=(1, 0.7, 0.3), power=1.0, seed=4)
