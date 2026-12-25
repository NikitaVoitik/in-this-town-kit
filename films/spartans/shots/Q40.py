"""Between the shoulders of the three: he has turned round from his map and looks at them. Behind him the road, still closed."""

from films.spartans.stage.common import N_, REST, fr, kid, nap, wall
from films.spartans.stage.road import narrows
from films.spartans.stage.table import TX, TY, table
from films.spartans.stage.things import block

NX, NY = TX + 1.4, TY - 4.6
s.mark_f(1, (TX + 2.0, -154.6, 7.4), (NX + 0.1, NY, 5.5), 37)
s.mark_f(26, (TX + 2.0, -153.2, 7.2), (NX + 0.1, NY, 5.6), 38)
s.mark_f(s.n, (TX + 1.8, -148.8, 6.4), (NX, NY, 5.5), 40)
narrows(
    s, "day", clear=[(-46, 24, -170, -100)], near=(-14, -140, 16), look=dict(sunway=(-0.45, 0.52, -0.62), exposure=0.05)
)
t = table(s)
block(t, 0, 0, "red", 2)
block(t, -14, -135, "blue", 2)
n = nap(s, NX, NY, -0.10)
s.gesture(
    n,
    (0, 4, 0, 34),
    (fr(s, 6), 4, 0, 30),
    (fr(s, 13), -2, 0, 14),
    (fr(s, 36), -2, 0, -14),
    (fr(s, 52), -3, 0, 2),
    (1, -3, 0, 0),
)
s.face(n, "closed", 1, "neutral")
for i, (who, x, md) in enumerate((("Max", -6.2, "crying"), ("Hero", -1.9, "scared"), ("Leo", 5.6, "sad"))):
    h = kid(s, who, TX + x, -146.2 + (0.8 if i == 1 else 0), N_ - 0.05 * (i - 1), mood=md, **REST)
    s.gesture(h, (0, 6, 0, 0), (fr(s, 44 + 3 * i), 6, 0, 0), (fr(s, 54 + 3 * i), 18, 0, 0), (1, 18, 0, 0))
wall(s, hero=0)
s.spot((NX, NY, 6.4), (5, -9, 3), (1, 0.84, 0.66), 420, 4)
