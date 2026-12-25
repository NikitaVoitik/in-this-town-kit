"""He turns his head, slowly. Lightning, and for a moment his face is white."""

import bpy
from engine.anim import key, object_in
from films.spartans.stage.common import fr
from films.spartans.stage.fleet import anchored, fleet, lightning
from films.spartans.stage.road import narrows
from films.spartans.stage.xerxes import bow, court
from library.people.greeks.formations import act
from mathutils import Vector as V

narrows(s, "storm", parts=("land", "sea"), focus=(120, -150))
r = anchored(s, seed=4, bob=1.4)
x, l, c = court(s, r, "neutral")
B = bow(r)
s.mark_f(1, B(8.6, 2.4, 6.0), B(0, 0.2, 6.5), 40)
s.mark_f(s.n, B(8.0, 2.2, 6.1), B(0, 0.1, 6.6), 42)
s.gesture(x, (0, 0, 0, -34), (fr(s, 5), 0, 0, -30), (fr(s, 13), -2, 0, 8), (1, -2, 0, 12))
act(s, x, (1, "neutral"), (11, "shocked"))
fleet(s, 600, skip=lambda x, y: x < 330 and -300 < y < 0, seed=2, calm=1.6)
lightning(s, (9,), at=(360, -190))
s.rain((B(0)[0] - 20, B(0)[0] + 16, B(0)[1] - 16, B(0)[1] + 16, -4, 30), 700, power=0.5)
l_ = bpy.data.lights.new("White flash", "POINT")
l_.color = (0.86, 0.93, 1)
l_.shadow_soft_size = 2
o = object_in("White flash", l_)
o.location = B(10, -4, 12)
for f, e in ((1, 0), (8, 0), (9, 26000), (10, 9000), (11, 22000), (13, 3000), (17, 0)):
    key(l_, f, energy=e)
s.spot(B(0, 0, 6.5), V(B(8, 5, 9)) - V(B(0, 0, 6.5)), (0.75, 0.9, 1), 500, 4)
