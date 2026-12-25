"""Up and back: a thousand sails, to the end of the sea."""

from math import pi

from films.spartans.stage.fleet import anchored, fleet, ship
from films.spartans.stage.road import narrows
from films.spartans.stage.xerxes import bow, court

narrows(s, "day", parts=("land", "sea"), focus=(160, -150), look=dict(sunway=(0.55, 0.30, -0.62)))
r = anchored(s, seed=4)
x, l, c = court(s, r)
B = bow(r)
s.mark_f(1, B(30, 13, 11), B(-20, 0, 8), 27)
s.mark_f(s.n, B(66, 26, 66), B(-150, -10, 0), 25)
fleet(s, 1000, skip=lambda x, y: x < 300 and -290 < y < -30, seed=2, gap=(66, 104))
a = ship(s, (258, -214), yaw=-pi / 2, kind=1, speed=0.2, seed=1)
b = ship(s, (282, -98), yaw=-pi / 2, kind=2, speed=0.2, seed=2)
