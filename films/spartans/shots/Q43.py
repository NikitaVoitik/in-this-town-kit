"""The two of them, small, behind the whole army, and over all of it the mountain, white at the top."""

from films.spartans.stage.cheering import whiter
from films.spartans.stage.common import N_, REST, fr, kid, nap, wall
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows

X, Y = 26.0, -230.0
s.mark_f(1, (35.0, -244.5, 4.6), (-17, -154, 40), 23)
s.mark_f(s.n, (34.2, -243.0, 4.8), (-18, -154, 44), 23)
narrows(s, "day", clear=[(-70, 60, -260, -110)], near=(X, Y, 24), look=dict(sunway=(-0.55, 0.50, -0.60)))
whiter(24)
A = N_ + 0.60
n = nap(s, X, Y, A - 0.1)
s.gesture(n, (0, 0, 0, 0), (fr(s, 14), 0, 0, 0), (fr(s, 26), -16, 0, 4), (1, -18, 0, 4))
h = kid(s, "Hero", X + 3.9, Y + 2.0, A + 0.1, mood="neutral", **REST)
s.gesture(h, (0, -22, 0, 0), (fr(s, 18), -24, 0, 6), (fr(s, 30), -4, 0, 60), (1, -2, 0, 66))
s.troops(
    "French",
    176,
    (-34, -168, 0),
    22,
    N_,
    "stand",
    spacing=(4.0, 4.4),
    ground=ground,
    flags=lambda g, q, k: q % 4 == 1 and k % 7 == 3,
)
wall(s, hero=0)
s.spot((X + 2, Y + 1, 6.5), (7, -4, 2), (1, 0.84, 0.66), 520, 4)
