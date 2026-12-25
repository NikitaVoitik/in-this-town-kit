"""Morning. The two without commanders stand there with what is left of them: a wreath, a golden hat. The hero counts them up. Napoleon has not looked up from the map."""

from films.spartans.stage.common import N_, REST, fr, kid, kid_lips, nap, way
from films.spartans.stage.ground import ground
from films.spartans.stage.hat import golden_hat
from films.spartans.stage.road import narrows
from films.spartans.stage.rout import wreath
from films.spartans.stage.table import TX, TY, campsite, table
from films.spartans.stage.things import block
from mathutils import Vector as V

s.mark_f(1, (-14.6, -123.4, 10.4), (-14.0, -140.2, 6.6), 22.5)
s.mark_f(s.n, (-14.5, -124.2, 10.0), (-14.0, -140.2, 6.5), 22.8)
narrows(
    s,
    "day",
    clear=[(-46, 24, -170, -112)],
    near=(-14, -136, 16),
    look=dict(sunway=(-0.50, -0.55, -0.50), exposure=0.05),
)
t = table(s)
block(t, 0, 0, "red", 2)
block(t, -14, -135, "blue", 2)
n = nap(s, TX - 1.7, TY - 4.3, N_ + 0.04)
s.gesture(n, (0, 25, 0, 0), (1, 24, 0, 3))
h = kid(s, "Hero", TX - 5.3, TY - 5.4, N_ - 0.12, mood="skeptical", **REST)
s.gesture(h, (0, 4, 0, -18), (fr(s, 30), 2, 0, -22), (fr(s, 38), 2, 0, 0), (1, 6, 0, -26))
kid_lips(s, h)
KID = {}
HAND = dict(
    Max=dict(right_hand=(-0.7, -1.5, 0.3), left_hand=(0.7, -1.5, 0.3)),
    Leo=dict(right_hand=(-1.0, -1.35, 0.5), left_hand=(1.0, -1.35, 0.5)),
)
for who, x, y, w, md in (("Max", TX + 5.0, TY - 5.0, 0.18, "crying"), ("Leo", TX + 1.6, TY - 6.2, 0.10, "sad")):
    k = KID[who] = kid(s, who, x, y, N_ + w, mood=md, **HAND[who])
    s.gesture(k, (0, 14, 0, 0), (0.5, 20, 0, 8), (1, 12, 0, 0))
w = wreath()
w.scale = (0.62,) * 3
s.hold(w, KID["Max"], "Right", rot=(70, 0, 20))
w.scale = w.scale * 0.40
o = golden_hat()
o.scale = (1.0,) * 3
o.location = V((TX + 1.6, TY - 6.2, ground(TX + 1.6, TY - 6.2))) + way(N_ + 0.10) * 1.75 + V((0, 0, 2.5))
o.rotation_euler = (-0.12, 0.06, 0)
campsite(s)
s.spot((TX + 1, TY - 4.4, 7.4), (5, 8, 2), (1, 0.84, 0.66), 520, 5)
