"""He has sat down at the Spartans' table. One plate steams. He looks at it, then at us. The last line, the last picture."""

from math import pi

from films.spartans.stage.breakfast import B0
from films.spartans.stage.common import N_, blur, fr
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from films.spartans.stage.things import breakfast, camp_chair
from library.armies.herd import ROWS, Herd

narrows(
    s,
    "seven",
    parts=("land", "sea", "plants", "rocks", "camp"),
    focus=(60, 120),
    clear=[(-34, 20, 100, 160)],
    near=(-8, 128, 14),
    look=dict(sunway=(-0.72, 0.34, -0.36)),
)
b = breakfast(s, B0, 0.0, n=9, benches=False, bare=2.7)
c = b.chop
s.mark_f(1, (c.x + 2.6, c.y + 8.6, b.top + 3.6), (c.x, c.y - 1.6, b.top + 1.7), 33)
s.mark_f(s.n, (c.x + 1.9, c.y + 7.0, b.top + 3.0), (c.x, c.y - 1.6, b.top + 2.0), 38)
camp_chair(s, (c.x, c.y - 2.1), pi - 0.06)
n = s.actor("Napoleon", (c.x, c.y - 1.75, ground(c.x, c.y - 1.75) - 0.15), N_ - 0.04)
s.freeze(n)
for sd in ("Right", "Left"):
    s.gesture(n, (0, -86, 0, 0), (1, -86, 0, 0), bone=sd + "UpperLeg")
    s.gesture(n, (0, 88, 0, 0), (1, 88, 0, 0), bone=sd + "LowerLeg")
s.gesture(n, (0, 24, 0, 0), (fr(s, 26), 24, 0, 0), (fr(s, 38), 2, 0, -8), (1, 0, 0, -10))
s.face(n, "closed", fr(s, s.n - 20), "smug")
X, Y = ROWS(9, 4, (c.x, 113), 0, 4.2, 4.2, 0.15)
Y = 226 - Y
H = Herd(s, "French", X, Y, N_, "stand")
H.put(hero=60, flag=lambda i: i in (11, 15))
s.spot((c.x, c.y - 2, b.top + 2), (4, 7, 3), (1, 0.84, 0.62), 360, 4)
blur(s, 2.2)
