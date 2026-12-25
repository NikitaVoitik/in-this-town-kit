"""Seven o'clock in the camp. Half of them have sat down, the king stands at the end of the table; far down the road the other half keeps the wall closed."""

from math import pi

from engine.mesh import Mesh
from films.spartans.stage.breakfast import feast
from films.spartans.stage.breakfast_guard import guard, loose
from films.spartans.stage.common import fr
from films.spartans.stage.ground import ground
from library.people.greeks.kings import arms, leonidas

s.mark_f(1, (13.5, 150.5, 9.8), (2.0, 122, 6.2), 27)
s.mark_f(s.n, (13.0, 146.5, 8.2), (4.0, 120, 6.4), 31)
b = feast(s, near=(4, 136, 18), look=dict(sunway=(-0.86, 0.10, -0.34)))
X, Y = 9.4, 133.0
Z = ground(X, Y)
guard(s)
loose(s, 40, clear=((-2, 26, 136, 156), (-4, 20, 60, 131)))
a = leonidas(s, (X, Y, Z), pi + 0.30, "fierce", shield=False, spear=False)
g = Mesh()
q = _torn14 = None
for f, z in ((1, 1.2), (8, 2.6), (20, 2.9), (34, 2.5), (44, 3.1), (s.n, 3.0)):
    arms(s, a, right=(-2.05, -0.85, z), f=f)
s.gesture(a, (0, -12, 0, -14), (fr(s, 14), -14, 0, 10), (fr(s, 34), -12, 0, -6), (1, -16, 0, 4))
s.spot((X, Y, Z + 6), (5, 9, 4), (1, 0.84, 0.62), 900, 4)
