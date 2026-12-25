"""Caesar in front, and behind him ten thousand men, to the end of the plain."""

from films.spartans.stage.camp import resting
from films.spartans.stage.common import N_, fr
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows

s.mark_f(1, (2.4, -101.5, 3.4), (0, -112, 5.0), 34)
s.mark_f(36, (2.6, -101.0, 3.6), (0, -112, 5.2), 34)
s.mark_f(s.n, (9, -74, 40), (-2, -160, 0), 28)
narrows(s, "day", clear=[(-60, 60, -330, -90)], focus=(60, -160), look=dict(sunway=(-0.50, -0.50, -0.62)))
a = s.actor("Caesar", (0, -112, ground(0, -112)), N_)
s.faces(a, "proud", "roar")
s.show(a, 1, 0)
s.hold(s.gladius(), a, "Right", rot=(135, 0, 0))
s.gesture(a, (0, -40, 0, 0), (fr(s, 26), -40, 0, 0), (fr(s, 36), -150, -20, 0), (1, -154, -24, 0), bone="RightUpperArm")
s.gesture(a, (0, -10, 0, 0), (1, -16, 0, 0))
s.gesture(a, (0, -50, 0, 0), (1, -60, 0, 0), bone="LeftLowerArm")
s.show(a, 36, 1)
s.troops(
    "Roman",
    48 * 80,
    (-4, -120, 0),
    48,
    N_,
    "stand",
    spacing=(2.9, 3.3),
    ground=ground,
    hero=lambda g, r, k: r < 3,
    flags=lambda g, r, k: r % 6 == 2 and k % 8 == 3,
)
resting(s, box=(-150, -80, -290, -170))
s.spot((0, -112, 5.4), (3, 7, 2), (1, 0.84, 0.66), 420, 4)
s.dust(lambda f: [(x, -118, 0.5) for x in range(-50, 51, 14)] if f % 9 == 1 else [], 3.0, density=0.25)
