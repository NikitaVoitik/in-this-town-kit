"""The king steps out of the wall. 'Come and get them!'"""

from films.spartans.stage.common import blur, fr, wall
from films.spartans.stage.road import narrows
from library.people.greeks.kings import leonidas

s.mark_f(1, (1.8, -14.6, 5.0), (0.1, -4, 5.4), 38)
s.mark_f(s.n, (1.0, -12.4, 5.0), (0, -4, 5.7), 42)
narrows(s, "day", clear=[(-24, 24, -40, 60)], fine=[(-24, 24, -20, 14, 0.35)])
wall(s, at=(0, 2.4, 0), hero=5)
a = leonidas(s, (0, -4.2, 0), 0.06, "fierce")
s.gesture(a, (0, 6, 0, 0), (fr(s, 6), -4, 0, 0), (fr(s, 24), 2, 0, -4), (1, 4, 0, 0))
s.spot((0, -4, 6.4), (4, -7, 2), (1, 0.84, 0.66), 360, 3)
blur(s, 2.4)
