"""From above down to the wall: three hundred men close their shields across the road, mountain on one side, sea on the other."""

from films.spartans.stage.common import wall
from films.spartans.stage.road import narrows

s.mark_f(1, (26, -92, 74), (-6, 4, 4), 25)
s.mark_f(40, (10, -52, 20), (-1, 2, 4), 27)
s.mark_f(s.n, (7, -44, 12), (-0.5, 2, 4.4), 28)
narrows(s, "day", clear=[(-24, 24, -80, 60)], fine=[(-24, 24, -40, 30, 0.5)], drop=11)
wall(s, hero=3)
s.dust(lambda f: [(x, -2.6, 0.3) for x in range(-20, 21, 5)] if f in (4, 7) else [], 2.0, density=0.4)
