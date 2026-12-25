"""The gold ship. The king of Persia on his throne at the bow, Leo beside him as if he owned the sea."""

from math import pi

from films.spartans.stage.common import fr
from films.spartans.stage.fleet import anchored, fleet, ship
from films.spartans.stage.road import narrows
from films.spartans.stage.xerxes import bow, court
from mathutils import Vector as V

narrows(s, "day", parts=("land", "sea"), focus=(120, -150), look=dict(sunway=(0.55, 0.30, -0.62)))
r = anchored(s, seed=4)
x, l, c = court(s, r)
B = bow(r)
s.mark_f(1, B(9.0, 5.6, 4.0), B(-0.4, 4.3, 5.0), 36)
s.mark_f(22, B(9.4, 5.4, 4.0), B(-0.4, 4.1, 5.1), 36)
s.mark_f(38, B(12.5, 4.4, 3.8), B(0, 1.5, 5.6), 32)
s.mark_f(s.n, B(25, 9.5, 8.4), B(0, 0.5, 6.4), 28)
fleet(s, 1000, skip=lambda x, y: x < 330 and -300 < y < 0, seed=2)
a = ship(s, (265, -210), yaw=-pi / 2, kind=1, speed=0.2, seed=1)
b = ship(s, (290, -95), yaw=-pi / 2, kind=2, speed=0.2, seed=2)
s.gesture(x, (0, 0, 0, 10), (fr(s, 26), -3, 0, 0), (1, -5, 0, -6))
s.gesture(l, (0, 0, 0, 0), (fr(s, 30), -6, 0, 14), (1, -8, 0, 16))
s.spot(B(0, 1, 6), V(B(9, -4, 9)) - V(B(0, 1, 6)), (1, 0.86, 0.68), 900, 5)
