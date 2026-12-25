"""Night, wind, snow. From the side, over the drop: twelve men on two ropes drag a bronze barrel up the white slope, and the next gun behind them."""

from films.spartans.stage.mountain import mountain
from films.spartans.stage.things import climb, haul, wind

s.mark_f(1, (-90, -90, 164), (-121, -98.0, 148.5), 32)
s.mark_f(s.n, (-91, -84.5, 169), (-123, -91.5, 154.5), 32)
mountain(s)
x, y, z, a = climb(0.200)
haul(s, (x, y), a, speed=0.15)
x, y, z, a = climb(0.03)
haul(s, (x, y), a, hero=False, speed=0.15)
wind(s, 1.0, at=(-90, -90, 164))
