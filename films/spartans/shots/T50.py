"""The cover picture: Napoleon in front, Leonidas behind him, bigger; the Old Guard on the left, the Spartans on the right, sky above for the title."""

from films.spartans.stage.common import blur, geo_banner
from films.spartans.stage.ground import ground
from films.spartans.stage.road import narrows
from library.armies.herd import ROWS, Herd
from library.people.greeks.kings import arms, leonidas

for f in (1, s.n):
    s.mark_f(f, (0.1, -22.4, 7.0), (0.15, -4, 8.4), 34)
narrows(s, "day", clear=[(-26, 26, -40, 60)], fine=[(-24, 24, -22, 14, 0.35)], near=(0, -12, 14), banners=False)
geo_banner(s, (9.4, 24, 0), -0.1, 21.2, 9.0)
n = s.actor("Napoleon", (-1.75, -9.0, ground(-1.75, -9.0)), 0.30)
s.gesture(n, (0, -2, 0, 4), (1, -2, 0, 4))
s.face(n, "closed", 1, "smug")
a = leonidas(s, (2.15, -6.2, ground(2.15, -6.2)), -0.34, "fierce", wind=0.8)
a.aims["spear"] = (0.12, -0.10, 1)
arms(s, a, right=(-1.95, -0.5, 0.75), left=(1.6, -0.9, 0.5))
s.gesture(a, (0, 6, 0, -6), (1, 6, 0, -6))
X, Y = ROWS(8, 14, (-12.4, -1.5), 0, 2.9, 3.3, 0.1)
G = Herd(s, "Guard", X, Y, 0.10, "stand")
G.put(hero=60, flag=lambda i: i in (76, 94, 99))
X, Y = ROWS(9, 15, (11.4, -0.5), 0, 2.3, 3.0, 0.1)
W = Herd(s, "Spartan", X, Y, -0.08, "up")
W.mode[:, :9] = "wall"
W.put(hero=60)
s.spot((-1.75, -9.0, 5.0), (-4, -9, 3), (1, 0.90, 0.74), 420, 4)
s.spot((2.15, -6.2, 6.4), (4, -9, 3), (1, 0.82, 0.60), 650, 4)
s.spot((2.15, -6.2, 6.8), (6, 5, 5), (1, 0.55, 0.28), 900, 3)
s.motes(60, (-7, 7, -14, 2, 0.5, 12), (0.05, 0, 0.05), 0.07, color=(1, 0.5, 0.16), seed=5, power=2.4)
blur(s, 4.0)
